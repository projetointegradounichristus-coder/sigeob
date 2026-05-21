"""
Decoradores de permissão.

Decoradores são "etiquetas" que colocamos em cima de funções para
modificar o comportamento delas. Aqui criamos dois:

- @somente_professor: só deixa professor acessar a rota
- (login_required vem pronto do Flask-Login)

Uso:
    @bp.route('/admin')
    @somente_professor
    def painel_admin():
        ...
"""

from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def somente_professor(f):
    """
    Decorator que restringe acesso apenas a usuários com tipo 'professor'.

    Se o usuário não estiver logado, manda para o login.
    Se estiver logado mas não for professor, avisa e manda para a home.
    """
    @wraps(f)
    def funcao_envelopada(*args, **kwargs):
        # Usuário precisa estar logado
        if not current_user.is_authenticated:
            flash('Você precisa estar logado para acessar esta página.', 'erro')
            return redirect(url_for('auth.login'))

        # E precisa ser professor
        if not current_user.is_professor():
            flash('Acesso restrito. Apenas professores podem acessar esta área.', 'erro')
            return redirect(url_for('principal.home'))

        return f(*args, **kwargs)

    return funcao_envelopada
