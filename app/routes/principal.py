"""
Blueprint principal.

Contém as rotas básicas do sistema (home, sobre).
A partir da Etapa 5, a home exibe destaques reais do acervo.
"""

from flask import Blueprint, render_template

from app.database import db
from app.models.livro import Livro

bp_principal = Blueprint('principal', __name__)


@bp_principal.route('/')
def home():
    """
    Página inicial do SIGEOB.
    Exibe livros em destaque: os mais recentes e os mais bem avaliados.
    """
    # Últimos livros adicionados ao acervo (até 6)
    livros_recentes = Livro.query.filter_by(ativo=True)\
        .order_by(Livro.data_cadastro.desc())\
        .limit(6).all()

    # Total de livros no acervo
    total_livros = Livro.query.filter_by(ativo=True).count()

    # Livros mais bem avaliados — busca os ativos e ordena pela média
    # (feito em Python porque a média é um método, não uma coluna do banco)
    todos_livros = Livro.query.filter_by(ativo=True).all()
    livros_avaliados = [l for l in todos_livros if l.total_avaliacoes() > 0]
    livros_destaque = sorted(
        livros_avaliados,
        key=lambda l: l.media_avaliacoes(),
        reverse=True
    )[:4]

    return render_template(
        'home.html',
        livros_recentes=livros_recentes,
        livros_destaque=livros_destaque,
        total_livros=total_livros
    )


@bp_principal.route('/sobre')
def sobre():
    """Página institucional com informações sobre o projeto."""
    return render_template('sobre.html')
