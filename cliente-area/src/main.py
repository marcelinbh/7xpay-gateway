import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from src.models.cliente import db, Cliente, TransacaoCliente
from src.routes.auth_cliente import auth_cliente_bp
from src.routes.transacao_cliente import transacao_cliente_bp
from datetime import datetime, date, timedelta
import uuid
import random

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'cliente_secret_key_7xpay_2024'

# Registrar blueprints
app.register_blueprint(auth_cliente_bp, url_prefix='/api/cliente')
app.register_blueprint(transacao_cliente_bp, url_prefix='/api/cliente')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Criar tabelas e dados de exemplo
with app.app_context():
    db.create_all()
    
    # Criar clientes de exemplo se não existirem
    if Cliente.query.count() == 0:
        clientes_exemplo = [
            {
                'nome': 'João Silva',
                'email': 'joao.silva@email.com',
                'senha': '123456',
                'cpf': '123.456.789-01',
                'telefone': '(11) 99999-1111',
                'endereco': 'Rua das Flores, 123 - São Paulo/SP',
                'saldo': 1500.50
            },
            {
                'nome': 'Maria Santos',
                'email': 'maria.santos@email.com',
                'senha': '123456',
                'cpf': '987.654.321-02',
                'telefone': '(21) 88888-2222',
                'endereco': 'Av. Copacabana, 456 - Rio de Janeiro/RJ',
                'saldo': 2300.75
            },
            {
                'nome': 'Pedro Oliveira',
                'email': 'pedro.oliveira@email.com',
                'senha': '123456',
                'cpf': '456.789.123-03',
                'telefone': '(31) 77777-3333',
                'endereco': 'Rua da Liberdade, 789 - Belo Horizonte/MG',
                'saldo': 850.25
            }
        ]
        
        for cliente_data in clientes_exemplo:
            cliente = Cliente(
                nome=cliente_data['nome'],
                email=cliente_data['email'],
                cpf=cliente_data['cpf'],
                telefone=cliente_data['telefone'],
                endereco=cliente_data['endereco'],
                saldo=cliente_data['saldo']
            )
            cliente.set_senha(cliente_data['senha'])
            db.session.add(cliente)
        
        db.session.commit()
        
        # Criar transações de exemplo
        tipos = ['pagamento', 'recebimento', 'transferencia']
        status_list = ['pendente', 'aprovada', 'rejeitada']
        metodos = ['pix', 'cartao', 'boleto']
        
        for cliente_id in range(1, 4):  # Para cada cliente
            for i in range(10):  # 10 transações por cliente
                tipo = random.choice(tipos)
                codigo_prefix = {'pagamento': 'PAG', 'recebimento': 'REC', 'transferencia': 'TRF'}[tipo]
                
                transacao = TransacaoCliente(
                    cliente_id=cliente_id,
                    codigo=f"{codigo_prefix}{uuid.uuid4().hex[:8].upper()}",
                    tipo=tipo,
                    valor=random.uniform(10.0, 500.0),
                    descricao=f"Transação de {tipo} #{i+1}",
                    status=random.choice(status_list),
                    metodo_pagamento=random.choice(metodos),
                    data_criacao=datetime.utcnow() - timedelta(days=random.randint(0, 30))
                )
                db.session.add(transacao)
        
        db.session.commit()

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
