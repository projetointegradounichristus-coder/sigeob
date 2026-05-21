
from datetime import datetime
from app.database import db


class Avaliacao(db.Model):
    """Tabela de avaliações de livros."""

    __tablename__ = 'avaliacoes'

    # Chave primária
    id = db.Column(db.Integer, primary_key=True)

    # Chaves estrangeiras
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey('livros.id'), nullable=False)

    # Nota de 1 a 5 (RN005)
    nota = db.Column(db.Integer, nullable=False)

    # Comentário opcional
    comentario = db.Column(db.Text, nullable=True)

    # Data da avaliação
    data_avaliacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Regras adicionais:
    # - Cada usuário só pode avaliar um livro uma vez
    # - Nota deve estar entre 1 e 5
    __table_args__ = (
        db.UniqueConstraint('usuario_id', 'livro_id', name='uq_usuario_livro_avaliacao'),
        db.CheckConstraint('nota >= 1 AND nota <= 5', name='ck_nota_valida'),
    )

    def __repr__(self):
        return f'<Avaliacao {self.nota}★ user={self.usuario_id} livro={self.livro_id}>'
