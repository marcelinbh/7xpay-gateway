from flask import Blueprint, request, jsonify
from src.models.transacao import db, Transacao
from src.models.empresa import Empresa
from src.routes.admin import require_admin_login
from datetime import datetime
import uuid

transacao_bp = Blueprint('transacao', __name__)

@transacao_bp.route('/transacoes', methods=['GET'])
@require_admin_login
def get_transacoes():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        status = request.args.get('status', '')
        tipo = request.args.get('tipo', '')
        
        query = Transacao.query
        
        if search:
            query = query.filter(
                db.or_(
                    Transacao.codigo.contains(search),
                    Transacao.pagador_nome.contains(search),
                    Transacao.pagador_email.contains(search)
                )
            )
        
        if status:
            query = query.filter(Transacao.status == status)
            
        if tipo:
            query = query.filter(Transacao.tipo == tipo)
        
        # Ordenar por data mais recente
        query = query.order_by(Transacao.data_criacao.desc())
        
        transacoes = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'transacoes': [transacao.to_dict() for transacao in transacoes.items],
            'total': transacoes.total,
            'pages': transacoes.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar transações: {str(e)}'
        }), 500

@transacao_bp.route('/transacoes', methods=['POST'])
@require_admin_login
def create_transacao():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Dados não fornecidos'
            }), 400
        
        # Validar campos obrigatórios
        required_fields = ['empresa_id', 'valor', 'tipo']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'Campo {field} é obrigatório'
                }), 400
        
        # Verificar se empresa existe
        empresa = Empresa.query.get(data['empresa_id'])
        if not empresa:
            return jsonify({
                'success': False,
                'message': 'Empresa não encontrada'
            }), 404
        
        # Gerar código único
        codigo = f"TXN{uuid.uuid4().hex[:8].upper()}"
        
        # Criar nova transação
        transacao = Transacao(
            codigo=codigo,
            empresa_id=data['empresa_id'],
            usuario_id=data.get('usuario_id'),
            valor=data['valor'],
            tipo=data['tipo'],
            status=data.get('status', 'pendente'),
            descricao=data.get('descricao'),
            pagador_nome=data.get('pagador_nome'),
            pagador_email=data.get('pagador_email'),
            pagador_documento=data.get('pagador_documento')
        )
        
        db.session.add(transacao)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Transação criada com sucesso',
            'transacao': transacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao criar transação: {str(e)}'
        }), 500

@transacao_bp.route('/transacoes/<int:transacao_id>', methods=['GET'])
@require_admin_login
def get_transacao(transacao_id):
    try:
        transacao = Transacao.query.get_or_404(transacao_id)
        
        return jsonify({
            'success': True,
            'transacao': transacao.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar transação: {str(e)}'
        }), 500

@transacao_bp.route('/transacoes/<int:transacao_id>/status', methods=['PUT'])
@require_admin_login
def update_transacao_status(transacao_id):
    try:
        transacao = Transacao.query.get_or_404(transacao_id)
        data = request.get_json()
        
        if not data or 'status' not in data:
            return jsonify({
                'success': False,
                'message': 'Status é obrigatório'
            }), 400
        
        status_validos = ['pendente', 'aprovada', 'rejeitada', 'cancelada']
        if data['status'] not in status_validos:
            return jsonify({
                'success': False,
                'message': f'Status deve ser um dos: {", ".join(status_validos)}'
            }), 400
        
        transacao.status = data['status']
        
        # Se foi processada, marcar data de processamento
        if data['status'] in ['aprovada', 'rejeitada']:
            transacao.data_processamento = datetime.utcnow()
        
        transacao.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Status da transação atualizado com sucesso',
            'transacao': transacao.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar status: {str(e)}'
        }), 500

@transacao_bp.route('/dashboard/stats', methods=['GET'])
@require_admin_login
def get_dashboard_stats():
    try:
        # Estatísticas gerais
        total_transacoes = Transacao.query.count()
        total_empresas = Empresa.query.count()
        
        # Transações por status
        transacoes_pendentes = Transacao.query.filter_by(status='pendente').count()
        transacoes_aprovadas = Transacao.query.filter_by(status='aprovada').count()
        transacoes_rejeitadas = Transacao.query.filter_by(status='rejeitada').count()
        
        # Valor total das transações aprovadas
        valor_total = db.session.query(db.func.sum(Transacao.valor)).filter_by(status='aprovada').scalar() or 0
        
        # Transações por tipo
        transacoes_pix = Transacao.query.filter_by(tipo='pix').count()
        transacoes_cartao = Transacao.query.filter_by(tipo='cartao').count()
        transacoes_boleto = Transacao.query.filter_by(tipo='boleto').count()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_transacoes': total_transacoes,
                'total_empresas': total_empresas,
                'transacoes_pendentes': transacoes_pendentes,
                'transacoes_aprovadas': transacoes_aprovadas,
                'transacoes_rejeitadas': transacoes_rejeitadas,
                'valor_total': float(valor_total),
                'transacoes_por_tipo': {
                    'pix': transacoes_pix,
                    'cartao': transacoes_cartao,
                    'boleto': transacoes_boleto
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar estatísticas: {str(e)}'
        }), 500

