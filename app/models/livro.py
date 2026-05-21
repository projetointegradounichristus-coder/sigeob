from datetime import datetime
from app.database import db


class Livro(db.Model):
    """Tabela de livros do acervo."""

    __tablename__ = 'livros'

    # Chave primária
    id = db.Column(db.Integer, primary_key=True)

    # Campos obrigatórios pelo RF002
    titulo = db.Column(db.String(200), nullable=False, index=True)
    autor = db.Column(db.String(150), nullable=False, index=True)
    editora = db.Column(db.String(100), nullable=False)
    ano_publicacao = db.Column(db.Integer, nullable=False)

    # Código interno da biblioteca (tipo um ISBN ou código próprio da escola)
    codigo = db.Column(db.String(50), unique=True, nullable=False)

    # Categoria (literatura, didático, infantil, etc.)
    categoria = db.Column(db.String(60), nullable=False, index=True)

    # Campos extras
    descricao = db.Column(db.Text, nullable=True)
    arquivo_pdf = db.Column(db.String(255), nullable=True)  # nome do arquivo no disco
    capa = db.Column(db.String(255), nullable=True)          # nome da imagem no disco

    # Metadados
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    # Relacionamentos
    acessos = db.relationship('Acesso', backref='livro', lazy=True,
                              cascade='all, delete-orphan')
    avaliacoes = db.relationship('Avaliacao', backref='livro', lazy=True,
                                 cascade='all, delete-orphan')
    progressos = db.relationship('ProgressoLeitura', backref='livro', lazy=True,
                                 cascade='all, delete-orphan')

    # Constraint única para impedir livros duplicados (RN004)
    # Dois livros não podem ter a mesma combinação de título+autor+editora+ano
    __table_args__ = (
        db.UniqueConstraint('titulo', 'autor', 'editora', 'ano_publicacao',
                            name='uq_livro_duplicado'),
    )

    def __repr__(self):
        return f'<Livro {self.codigo} - {self.titulo}>'

    def media_avaliacoes(self):
        if not self.avaliacoes:
            return 0
        soma = sum(a.nota for a in self.avaliacoes)
        return round(soma / len(self.avaliacoes), 1)

    def total_avaliacoes(self):
        """Retorna o total de avaliações que o livro recebeu."""
        return len(self.avaliacoes)
