from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib

db = SQLAlchemy()

class Cliente(db.Model):
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=True)
    telefone = db.Column(db.String(20), nullable=True)
    data_nascimento = db.Column(db.Date, nullable=True)
    endereco = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='ativo')  # ativo, inativo, bloqueado
    saldo = db.Column(db.Numeric(10, 2), default=0.00)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_login = db.Column(db.DateTime, nullable=True)
    
    def set_senha(self, senha):
        """Define a senha do cliente com hash"""
        self.senha_hash = hashlib.sha256(senha.encode()).hexdigest()
    
    def verificar_senha(self, senha):
        """Verifica se a senha está correta"""
        return self.senha_hash == hashlib.sha256(senha.encode()).hexdigest()
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'cpf': self.cpf,
            'telefone': self.telefone,
            'data_nascimento': self.data_nascimento.isoformat() if self.data_nascimento else None,
            'endereco': self.endereco,
            'status': self.status,
            'saldo': float(self.saldo) if self.saldo else 0.00,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None
        }
    
    def __repr__(self):
        return f'<Cliente {self.nome}>'

class TransacaoCliente(db.Model):
    __tablename__ = 'transacoes_cliente'
    
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # pagamento, recebimento, transferencia
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='pendente')  # pendente, aprovada, rejeitada, cancelada
    metodo_pagamento = db.Column(db.String(20), nullable=True)  # pix, cartao, boleto
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_processamento = db.Column(db.DateTime, nullable=True)
    
    # Relacionamento
    cliente = db.relationship('Cliente', backref=db.backref('transacoes', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'cliente_id': self.cliente_id,
            'codigo': self.codigo,
            'tipo': self.tipo,
            'valor': float(self.valor) if self.valor else 0.00,
            'descricao': self.descricao,
            'status': self.status,
            'metodo_pagamento': self.metodo_pagamento,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_processamento': self.data_processamento.isoformat() if self.data_processamento else None
        }
    
    def __repr__(self):
        return f'<TransacaoCliente {self.codigo}>'

