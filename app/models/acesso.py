
from datetime import datetime
from app.database import db


class Acesso(db.Model):
    """Tabela de registros de acesso a livros."""

    __tablename__ = 'acessos'

    # Chave primária
    id = db.Column(db.Integer, primary_key=True)

    # Chaves estrangeiras
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey('livros.id'), nullable=False)

    # Data e hora do acesso
    data_acesso = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Indica se o livro foi finalizado nesta sessão (dispara fluxo de avaliação)
    finalizado = db.Column(db.Boolean, nullable=False, default=False)

    def __repr__(self):
        return f'<Acesso user={self.usuario_id} livro={self.livro_id}>'
