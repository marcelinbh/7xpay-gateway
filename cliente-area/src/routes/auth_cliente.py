from flask import Blueprint, request, jsonify, session
from src.models.cliente import db, Cliente
from datetime import datetime
import uuid

auth_cliente_bp = Blueprint('auth_cliente', __name__)

@auth_cliente_bp.route('/login', methods=['POST'])
def login_cliente():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Dados não fornecidos'}), 400
        
        email = data.get('email', '').strip()
        senha = data.get('senha', '')
        
        if not email or not senha:
            return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
        
        # Buscar cliente
        cliente = Cliente.query.filter_by(email=email).first()
        
        if not cliente:
            return jsonify({'success': False, 'message': 'Cliente não encontrado'}), 404
        
        if cliente.status != 'ativo':
            return jsonify({'success': False, 'message': 'Conta inativa ou bloqueada'}), 403
        
        # Verificar senha
        if not cliente.verificar_senha(senha):
            return jsonify({'success': False, 'message': 'Senha incorreta'}), 401
        
        # Login bem-sucedido
        cliente.ultimo_login = datetime.utcnow()
        db.session.commit()
        
        # Criar sessão
        session['cliente_logged_in'] = True
        session['cliente_id'] = cliente.id
        session['cliente_email'] = cliente.email
        session['cliente_nome'] = cliente.nome
        
        return jsonify({
            'success': True,
            'message': 'Login realizado com sucesso!',
            'cliente': {
                'id': cliente.id,
                'nome': cliente.nome,
                'email': cliente.email,
                'saldo': float(cliente.saldo)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro interno: {str(e)}'}), 500

@auth_cliente_bp.route('/register', methods=['POST'])
def register_cliente():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Dados não fornecidos'}), 400
        
        # Validar campos obrigatórios
        required_fields = ['nome', 'email', 'senha']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'Campo {field} é obrigatório'}), 400
        
        email = data['email'].strip()
        
        # Verificar se email já existe
        if Cliente.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email já cadastrado'}), 400
        
        # Verificar se CPF já existe (se fornecido)
        cpf = data.get('cpf')
        if cpf and Cliente.query.filter_by(cpf=cpf).first():
            return jsonify({'success': False, 'message': 'CPF já cadastrado'}), 400
        
        # Criar novo cliente
        cliente = Cliente(
            nome=data['nome'],
            email=email,
            cpf=cpf,
            telefone=data.get('telefone'),
            endereco=data.get('endereco')
        )
        
        cliente.set_senha(data['senha'])
        
        db.session.add(cliente)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Conta criada com sucesso!',
            'cliente': cliente.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Erro ao criar conta: {str(e)}'}), 500

@auth_cliente_bp.route('/logout', methods=['POST'])
def logout_cliente():
    try:
        session.clear()
        return jsonify({'success': True, 'message': 'Logout realizado com sucesso'}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro no logout: {str(e)}'}), 500

@auth_cliente_bp.route('/check-session', methods=['GET'])
def check_session():
    try:
        if session.get('cliente_logged_in'):
            cliente_id = session.get('cliente_id')
            cliente = Cliente.query.get(cliente_id)
            
            if cliente and cliente.status == 'ativo':
                return jsonify({
                    'success': True,
                    'logged_in': True,
                    'cliente': {
                        'id': cliente.id,
                        'nome': cliente.nome,
                        'email': cliente.email,
                        'saldo': float(cliente.saldo)
                    }
                }), 200
        
        return jsonify({'success': True, 'logged_in': False}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@auth_cliente_bp.route('/profile', methods=['GET'])
def get_profile():
    try:
        if not session.get('cliente_logged_in'):
            return jsonify({'success': False, 'message': 'Login necessário'}), 401
        
        cliente_id = session.get('cliente_id')
        cliente = Cliente.query.get(cliente_id)
        
        if not cliente:
            return jsonify({'success': False, 'message': 'Cliente não encontrado'}), 404
        
        return jsonify({
            'success': True,
            'cliente': cliente.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@auth_cliente_bp.route('/profile', methods=['PUT'])
def update_profile():
    try:
        if not session.get('cliente_logged_in'):
            return jsonify({'success': False, 'message': 'Login necessário'}), 401
        
        cliente_id = session.get('cliente_id')
        cliente = Cliente.query.get(cliente_id)
        
        if not cliente:
            return jsonify({'success': False, 'message': 'Cliente não encontrado'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Dados não fornecidos'}), 400
        
        # Atualizar campos permitidos
        if 'nome' in data:
            cliente.nome = data['nome']
        if 'telefone' in data:
            cliente.telefone = data['telefone']
        if 'endereco' in data:
            cliente.endereco = data['endereco']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Perfil atualizado com sucesso',
            'cliente': cliente.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

