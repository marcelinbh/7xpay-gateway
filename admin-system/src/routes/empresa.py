from flask import Blueprint, request, jsonify
from src.models.empresa import db, Empresa
from src.routes.admin import require_admin_login
from datetime import datetime

empresa_bp = Blueprint('empresa', __name__)

@empresa_bp.route('/empresas', methods=['GET'])
@require_admin_login
def get_empresas():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        
        query = Empresa.query
        
        if search:
            query = query.filter(
                db.or_(
                    Empresa.nome.contains(search),
                    Empresa.cnpj.contains(search),
                    Empresa.email.contains(search)
                )
            )
        
        empresas = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'empresas': [empresa.to_dict() for empresa in empresas.items],
            'total': empresas.total,
            'pages': empresas.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar empresas: {str(e)}'
        }), 500

@empresa_bp.route('/empresas', methods=['POST'])
@require_admin_login
def create_empresa():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Dados não fornecidos'
            }), 400
        
        # Validar campos obrigatórios
        required_fields = ['nome', 'cnpj', 'email']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'Campo {field} é obrigatório'
                }), 400
        
        # Verificar se CNPJ já existe
        if Empresa.query.filter_by(cnpj=data['cnpj']).first():
            return jsonify({
                'success': False,
                'message': 'CNPJ já cadastrado'
            }), 400
        
        # Criar nova empresa
        empresa = Empresa(
            nome=data['nome'],
            cnpj=data['cnpj'],
            email=data['email'],
            telefone=data.get('telefone'),
            endereco=data.get('endereco'),
            status=data.get('status', 'ativa')
        )
        
        db.session.add(empresa)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Empresa criada com sucesso',
            'empresa': empresa.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao criar empresa: {str(e)}'
        }), 500

@empresa_bp.route('/empresas/<int:empresa_id>', methods=['GET'])
@require_admin_login
def get_empresa(empresa_id):
    try:
        empresa = Empresa.query.get_or_404(empresa_id)
        
        return jsonify({
            'success': True,
            'empresa': empresa.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar empresa: {str(e)}'
        }), 500

@empresa_bp.route('/empresas/<int:empresa_id>', methods=['PUT'])
@require_admin_login
def update_empresa(empresa_id):
    try:
        empresa = Empresa.query.get_or_404(empresa_id)
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Dados não fornecidos'
            }), 400
        
        # Atualizar campos
        if 'nome' in data:
            empresa.nome = data['nome']
        if 'email' in data:
            empresa.email = data['email']
        if 'telefone' in data:
            empresa.telefone = data['telefone']
        if 'endereco' in data:
            empresa.endereco = data['endereco']
        if 'status' in data:
            empresa.status = data['status']
        
        empresa.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Empresa atualizada com sucesso',
            'empresa': empresa.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar empresa: {str(e)}'
        }), 500

@empresa_bp.route('/empresas/<int:empresa_id>', methods=['DELETE'])
@require_admin_login
def delete_empresa(empresa_id):
    try:
        empresa = Empresa.query.get_or_404(empresa_id)
        
        # Verificar se tem transações
        if empresa.transacoes:
            return jsonify({
                'success': False,
                'message': 'Não é possível excluir empresa com transações'
            }), 400
        
        db.session.delete(empresa)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Empresa excluída com sucesso'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao excluir empresa: {str(e)}'
        }), 500

