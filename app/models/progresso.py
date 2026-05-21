
from datetime import datetime
from app.database import db


class ProgressoLeitura(db.Model):
    """Tabela de progresso de leitura dos usuários."""

    __tablename__ = 'progressos_leitura'

    # Chave primária
    id = db.Column(db.Integer, primary_key=True)

    # Chaves estrangeiras
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey('livros.id'), nullable=False)

    # Página atual onde o usuário parou
    pagina_atual = db.Column(db.Integer, nullable=False, default=1)

    # Total de páginas do livro (para calcular % de progresso)
    total_paginas = db.Column(db.Integer, nullable=True)

    # Status da leitura: 'em_andamento' ou 'finalizado'
    status = db.Column(db.String(20), nullable=False, default='em_andamento')

    # Metadados
    atualizado_em = db.Column(db.DateTime, nullable=False,
                              default=datetime.utcnow, onupdate=datetime.utcnow)

    # Unique: um registro por par (usuário, livro)
    __table_args__ = (
        db.UniqueConstraint('usuario_id', 'livro_id', name='uq_usuario_livro_progresso'),
    )

    def __repr__(self):
        return f'<Progresso user={self.usuario_id} livro={self.livro_id} pag={self.pagina_atual}>'

    def percentual(self):
        """Calcula o percentual de leitura (0 a 100)."""
        if not self.total_paginas or self.total_paginas == 0:
            return 0
        return round((self.pagina_atual / self.total_paginas) * 100, 1)
