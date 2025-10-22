from flask import Blueprint, request, jsonify, session
from werkzeug.security import check_password_hash
import hashlib

admin_bp = Blueprint('admin', __name__)

# Credenciais administrativas (em produção, isso deveria estar no banco de dados)
ADMIN_CREDENTIALS = {
    'email': 'contato.empresas.negocios@gmail.com',
    'password_hash': hashlib.sha256('97556511'.encode()).hexdigest()
}

@admin_bp.route('/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Dados não fornecidos'
            }), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email e senha são obrigatórios'
            }), 400
        
        # Verificar credenciais
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        if email == ADMIN_CREDENTIALS['email'] and password_hash == ADMIN_CREDENTIALS['password_hash']:
            # Login bem-sucedido
            session['admin_logged_in'] = True
            session['admin_email'] = email
            
            return jsonify({
                'success': True,
                'message': 'Login realizado com sucesso!'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Email ou senha incorretos'
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Erro interno do servidor'
        }), 500

@admin_bp.route('/admin/logout', methods=['POST'])
def admin_logout():
    try:
        session.pop('admin_logged_in', None)
        session.pop('admin_email', None)
        
        return jsonify({
            'success': True,
            'message': 'Logout realizado com sucesso'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Erro interno do servidor'
        }), 500

@admin_bp.route('/admin/check-session', methods=['GET'])
def check_admin_session():
    try:
        if session.get('admin_logged_in'):
            return jsonify({
                'success': True,
                'logged_in': True,
                'email': session.get('admin_email')
            }), 200
        else:
            return jsonify({
                'success': True,
                'logged_in': False
            }), 200
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Erro interno do servidor'
        }), 500

def require_admin_login(f):
    """Decorator para verificar se o admin está logado"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return jsonify({
                'success': False,
                'message': 'Acesso negado. Login administrativo necessário.'
            }), 401
        return f(*args, **kwargs)
    return decorated_function

