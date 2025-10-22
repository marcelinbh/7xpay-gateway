from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Transacao(db.Model):
    __tablename__ = 'transacoes'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    empresa_id = db.Column(db.Integer, db.ForeignKey('empresas.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Dados da transação
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # pix, cartao, boleto
    status = db.Column(db.String(20), default='pendente')  # pendente, aprovada, rejeitada, cancelada
    descricao = db.Column(db.Text, nullable=True)
    
    # Dados do pagador
    pagador_nome = db.Column(db.String(200), nullable=True)
    pagador_email = db.Column(db.String(120), nullable=True)
    pagador_documento = db.Column(db.String(20), nullable=True)
    
    # Timestamps
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_processamento = db.Column(db.DateTime, nullable=True)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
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
            'empresa_nome': self.empresa.nome if self.empresa else None
        }
    
    def __repr__(self):
        return f'<Transacao {self.codigo}>'

