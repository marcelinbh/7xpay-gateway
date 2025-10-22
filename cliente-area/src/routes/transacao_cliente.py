from flask import Blueprint, request, jsonify, session
from src.models.cliente import db, Cliente, TransacaoCliente
from datetime import datetime
import uuid

transacao_cliente_bp = Blueprint('transacao_cliente', __name__)

def require_cliente_login(f):
    """Decorator para verificar se o cliente está logado"""
    def decorated_function(*args, **kwargs):
        if not session.get('cliente_logged_in'):
            return jsonify({'success': False, 'message': 'Login necessário'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@transacao_cliente_bp.route('/transacoes', methods=['GET'])
@require_cliente_login
def get_transacoes():
    try:
        cliente_id = session.get('cliente_id')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        transacoes = TransacaoCliente.query.filter_by(cliente_id=cliente_id)\
            .order_by(TransacaoCliente.data_criacao.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'transacoes': [transacao.to_dict() for transacao in transacoes.items],
            'total': transacoes.total,
            'pages': transacoes.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@transacao_cliente_bp.route('/transacoes/<int:transacao_id>', methods=['GET'])
@require_cliente_login
def get_transacao(transacao_id):
    try:
        cliente_id = session.get('cliente_id')
        
        transacao = TransacaoCliente.query.filter_by(
            id=transacao_id, 
            cliente_id=cliente_id
        ).first()
        
        if not transacao:
            return jsonify({'success': False, 'message': 'Transação não encontrada'}), 404
        
        return jsonify({
            'success': True,
            'transacao': transacao.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@transacao_cliente_bp.route('/dashboard/stats', methods=['GET'])
@require_cliente_login
def get_dashboard_stats():
    try:
        cliente_id = session.get('cliente_id')
        cliente = Cliente.query.get(cliente_id)
        
        if not cliente:
            return jsonify({'success': False, 'message': 'Cliente não encontrado'}), 404
        
        # Estatísticas das transações
        total_transacoes = TransacaoCliente.query.filter_by(cliente_id=cliente_id).count()
        
        transacoes_pendentes = TransacaoCliente.query.filter_by(
            cliente_id=cliente_id, 
            status='pendente'
        ).count()
        
        transacoes_aprovadas = TransacaoCliente.query.filter_by(
            cliente_id=cliente_id, 
            status='aprovada'
        ).count()
        
        # Valor total recebido (transações aprovadas de recebimento)
        valor_recebido = db.session.query(db.func.sum(TransacaoCliente.valor))\
            .filter_by(cliente_id=cliente_id, tipo='recebimento', status='aprovada')\
            .scalar() or 0
        
        # Valor total pago (transações aprovadas de pagamento)
        valor_pago = db.session.query(db.func.sum(TransacaoCliente.valor))\
            .filter_by(cliente_id=cliente_id, tipo='pagamento', status='aprovada')\
            .scalar() or 0
        
        # Transações recentes (últimas 5)
        transacoes_recentes = TransacaoCliente.query.filter_by(cliente_id=cliente_id)\
            .order_by(TransacaoCliente.data_criacao.desc())\
            .limit(5).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'saldo_atual': float(cliente.saldo),
                'total_transacoes': total_transacoes,
                'transacoes_pendentes': transacoes_pendentes,
                'transacoes_aprovadas': transacoes_aprovadas,
                'valor_recebido': float(valor_recebido),
                'valor_pago': float(valor_pago),
                'transacoes_recentes': [t.to_dict() for t in transacoes_recentes]
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@transacao_cliente_bp.route('/pagamento', methods=['POST'])
@require_cliente_login
def criar_pagamento():
    try:
        cliente_id = session.get('cliente_id')
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'Dados não fornecidos'}), 400
        
        # Validar campos obrigatórios
        required_fields = ['valor', 'metodo_pagamento', 'descricao']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'Campo {field} é obrigatório'}), 400
        
        valor = float(data['valor'])
        if valor <= 0:
            return jsonify({'success': False, 'message': 'Valor deve ser maior que zero'}), 400
        
        # Gerar código único
        codigo = f"PAG{uuid.uuid4().hex[:8].upper()}"
        
        # Criar transação
        transacao = TransacaoCliente(
            cliente_id=cliente_id,
            codigo=codigo,
            tipo='pagamento',
            valor=valor,
            descricao=data['descricao'],
            metodo_pagamento=data['metodo_pagamento'],
            status='pendente'
        )
        
        db.session.add(transacao)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Pagamento criado com sucesso',
            'transacao': transacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@transacao_cliente_bp.route('/extrato', methods=['GET'])
@require_cliente_login
def get_extrato():
    try:
        cliente_id = session.get('cliente_id')
        
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        tipo = request.args.get('tipo')  # pagamento, recebimento, transferencia
        status = request.args.get('status')
        
        query = TransacaoCliente.query.filter_by(cliente_id=cliente_id)
        
        # Aplicar filtros
        if data_inicio:
            query = query.filter(TransacaoCliente.data_criacao >= data_inicio)
        if data_fim:
            query = query.filter(TransacaoCliente.data_criacao <= data_fim)
        if tipo:
            query = query.filter(TransacaoCliente.tipo == tipo)
        if status:
            query = query.filter(TransacaoCliente.status == status)
        
        transacoes = query.order_by(TransacaoCliente.data_criacao.desc()).all()
        
        # Calcular totais
        total_recebido = sum(t.valor for t in transacoes if t.tipo == 'recebimento' and t.status == 'aprovada')
        total_pago = sum(t.valor for t in transacoes if t.tipo == 'pagamento' and t.status == 'aprovada')
        
        return jsonify({
            'success': True,
            'extrato': {
                'transacoes': [t.to_dict() for t in transacoes],
                'resumo': {
                    'total_transacoes': len(transacoes),
                    'total_recebido': float(total_recebido),
                    'total_pago': float(total_pago),
                    'saldo_periodo': float(total_recebido - total_pago)
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

