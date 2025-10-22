import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, session, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar SQLAlchemy
db = SQLAlchemy(app)

# Modelos
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Empresa(db.Model):
    __tablename__ = 'empresas'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    cnpj = db.Column(db.String(18), unique=True, nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20), nullable=True)
    endereco = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='ativa')
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'cnpj': self.cnpj,
            'email': self.email,
            'telefone': self.telefone,
            'endereco': self.endereco,
            'status': self.status,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }

class Transacao(db.Model):
    __tablename__ = 'transacoes'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pendente')
    descricao = db.Column(db.Text, nullable=True)
    pagador_nome = db.Column(db.String(200), nullable=True)
    pagador_email = db.Column(db.String(120), nullable=True)
    pagador_documento = db.Column(db.String(20), nullable=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_processamento = db.Column(db.DateTime, nullable=True)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        empresa = Empresa.query.get(self.empresa_id)
        return {
            'id': self.id,
            'codigo': self.codigo,
            'empresa_id': self.empresa_id,
            'usuario_id': self.usuario_id,
            'valor': float(self.valor) if self.valor else 0,
            'tipo': self.tipo,
            'status': self.status,
            'descricao': self.descricao,
            'pagador_nome': self.pagador_nome,
            'pagador_email': self.pagador_email,
            'pagador_documento': self.pagador_documento,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_processamento': self.data_processamento.isoformat() if self.data_processamento else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'empresa_nome': empresa.nome if empresa else None
        }

# Credenciais administrativas
ADMIN_CREDENTIALS = {
    'email': 'contato.empresas.negocios@gmail.com',
    'password_hash': hashlib.sha256('97556511'.encode()).hexdigest()
}

# Rotas da API
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    from flask import request
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Dados não fornecidos'}), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        if email == ADMIN_CREDENTIALS['email'] and password_hash == ADMIN_CREDENTIALS['password_hash']:
            session['admin_logged_in'] = True
            session['admin_email'] = email
            return jsonify({'success': True, 'message': 'Login realizado com sucesso!'}), 200
        else:
            return jsonify({'success': False, 'message': 'Email ou senha incorretos'}), 401
            
    except Exception as e:
        return jsonify({'success': False, 'message': 'Erro interno do servidor'}), 500

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Acesso negado'}), 401
    
    try:
        total_transacoes = Transacao.query.count()
        total_empresas = Empresa.query.count()
        transacoes_pendentes = Transacao.query.filter_by(status='pendente').count()
        transacoes_aprovadas = Transacao.query.filter_by(status='aprovada').count()
        transacoes_rejeitadas = Transacao.query.filter_by(status='rejeitada').count()
        
        valor_total = db.session.query(db.func.sum(Transacao.valor)).filter_by(status='aprovada').scalar() or 0
        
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
        return jsonify({'success': False, 'message': f'Erro ao buscar estatísticas: {str(e)}'}), 500

@app.route('/api/empresas', methods=['GET'])
def get_empresas():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Acesso negado'}), 401
    
    try:
        empresas = Empresa.query.all()
        return jsonify({
            'success': True,
            'empresas': [empresa.to_dict() for empresa in empresas]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

@app.route('/api/transacoes', methods=['GET'])
def get_transacoes():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Acesso negado'}), 401
    
    try:
        transacoes = Transacao.query.order_by(Transacao.data_criacao.desc()).limit(50).all()
        return jsonify({
            'success': True,
            'transacoes': [transacao.to_dict() for transacao in transacoes]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro: {str(e)}'}), 500

# Criar tabelas e dados de exemplo
with app.app_context():
    db.create_all()
    
    if Empresa.query.count() == 0:
        # Empresas de exemplo
        empresas_exemplo = [
            Empresa(nome="Tech Solutions LTDA", cnpj="12.345.678/0001-90", email="contato@techsolutions.com", telefone="(11) 99999-9999", endereco="Rua das Flores, 123 - São Paulo/SP", status="ativa"),
            Empresa(nome="Digital Commerce S.A.", cnpj="98.765.432/0001-10", email="admin@digitalcommerce.com", telefone="(21) 88888-8888", endereco="Av. Copacabana, 456 - Rio de Janeiro/RJ", status="ativa"),
            Empresa(nome="StartUp Inovadora", cnpj="11.222.333/0001-44", email="hello@startup.com", telefone="(31) 77777-7777", endereco="Rua da Inovação, 789 - Belo Horizonte/MG", status="inativa")
        ]
        
        for empresa in empresas_exemplo:
            db.session.add(empresa)
        db.session.commit()
        
        # Transações de exemplo
        import uuid
        from datetime import timedelta
        import random
        
        tipos = ['pix', 'cartao', 'boleto']
        status_list = ['pendente', 'aprovada', 'rejeitada']
        
        for i in range(20):
            empresa_id = random.choice([1, 2, 3])
            transacao = Transacao(
                codigo=f"TXN{uuid.uuid4().hex[:8].upper()}",
                empresa_id=empresa_id,
                valor=random.uniform(10.0, 1000.0),
                tipo=random.choice(tipos),
                status=random.choice(status_list),
                descricao=f"Transação de exemplo #{i+1}",
                pagador_nome=f"Cliente {i+1}",
                pagador_email=f"cliente{i+1}@email.com",
                pagador_documento=f"123.456.789-{i:02d}",
                data_criacao=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            db.session.add(transacao)
        db.session.commit()

@app.route('/dashboard')
def dashboard():
    if not session.get('admin_logged_in'):
        return redirect('/')
    return send_from_directory(app.static_folder, 'dashboard.html')

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

