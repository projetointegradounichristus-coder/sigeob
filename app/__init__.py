"""
Application Factory do SIGEOB.

Esta função cria a aplicação Flask. O padrão factory facilita testes,
ambientes diferentes e organização modular (blueprints).
"""

import os
from flask import Flask, render_template
from config import configuracoes

from app.database import db, migrate, login_manager


def create_app(config_name=None):
    """
    Cria e configura a aplicação Flask.

    Parâmetros:
        config_name (str): 'development', 'production' ou None para default
    Retorna:
        Flask: a aplicação configurada
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')

    app = Flask(__name__)
    app.config.from_object(configuracoes[config_name])

    # Inicializa as extensões com a app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Garante que as pastas de upload existam
    os.makedirs(app.config['UPLOAD_FOLDER_LIVROS'], exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER_CAPAS'], exist_ok=True)

    # Importa os models para o SQLAlchemy conhecê-los
    from app.models import usuario, livro, acesso, avaliacao, progresso  # noqa: F401
    from app.models.usuario import Usuario

    # Função que o Flask-Login usa para carregar o usuário logado
    @login_manager.user_loader
    def carregar_usuario(usuario_id):
        return Usuario.query.get(int(usuario_id))

    # Registra os blueprints
    from app.routes.principal import bp_principal
    from app.routes.auth import bp_auth
    from app.routes.usuarios import bp_usuarios
    from app.routes.livros import bp_livros
    from app.routes.leitura import bp_leitura
    from app.routes.dashboard import bp_dashboard

    app.register_blueprint(bp_principal)
    app.register_blueprint(bp_auth, url_prefix='/auth')
    app.register_blueprint(bp_usuarios, url_prefix='/usuarios')
    app.register_blueprint(bp_livros, url_prefix='/livros')
    app.register_blueprint(bp_leitura, url_prefix='/leitura')
    app.register_blueprint(bp_dashboard, url_prefix='/dashboard')

    # ============================================================
    # Tratamento de erros (páginas amigáveis)
    # ============================================================

    @app.errorhandler(403)
    def erro_403(e):
        """Acesso negado."""
        return render_template('erros/403.html'), 403

    @app.errorhandler(404)
    def erro_404(e):
        """Página não encontrada."""
        return render_template('erros/404.html'), 404

    @app.errorhandler(500)
    def erro_500(e):
        """Erro interno do servidor."""
        # Desfaz qualquer transação pendente no banco para evitar
        # que o erro "contamine" as próximas requisições
        db.session.rollback()
        return render_template('erros/500.html'), 500

    return app
