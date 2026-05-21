from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.database import db


class Usuario(UserMixin, db.Model):

    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)

    # Campos obrigatórios pelo RF001
    nome = db.Column(db.String(120), nullable=False)
    matricula = db.Column(db.String(20), unique=True, nullable=False, index=True)

    # Autenticação (RF004) — senha salva como HASH, nunca em texto puro (RNF03)
    senha_hash = db.Column(db.String(255), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=True)

    # Tipo de usuário: 'aluno' ou 'professor' (RF004)
    tipo = db.Column(db.String(20), nullable=False, default='aluno')

    ativo = db.Column(db.Boolean, nullable=False, default=True)
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relacionamentos
    acessos = db.relationship('Acesso', backref='usuario', lazy=True,
                              cascade='all, delete-orphan')
    avaliacoes = db.relationship('Avaliacao', backref='usuario', lazy=True,
                                 cascade='all, delete-orphan')
    progressos = db.relationship('ProgressoLeitura', backref='usuario', lazy=True,
                                 cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Usuario {self.matricula} - {self.nome}>'

    # ============================================================
    # Métodos de senha (hash seguro com werkzeug)
    # ============================================================

    def definir_senha(self, senha_pura):
        self.senha_hash = generate_password_hash(senha_pura)

    def verificar_senha(self, senha_pura):
        """Verifica se a senha informada bate com o hash salvo."""
        return check_password_hash(self.senha_hash, senha_pura)

    # ============================================================
    # Métodos de perfil
    # ============================================================

    def is_professor(self):
        """Retorna True se o usuário for professor."""
        return self.tipo == 'professor'

    def is_aluno(self):
        """Retorna True se o usuário for aluno."""
        return self.tipo == 'aluno'

    # ============================================================
    # Integração com Flask-Login
    # ============================================================

    @property
    def is_active(self):
        return self.ativo
