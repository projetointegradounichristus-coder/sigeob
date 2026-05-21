"""
Application Factory do SIGEOB.

Esta função cria a aplicação Flask. O padrão factory facilita testes,
ambientes diferentes e organização modular (blueprints).

Esta versão também faz SETUP AUTOMÁTICO ao iniciar:
- Cria as tabelas do banco se não existirem
- Cria um professor inicial usando dados das variáveis de ambiente

Isso permite o deploy no Render sem precisar acessar o Shell.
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
        return render_template('erros/403.html'), 403

    @app.errorhandler(404)
    def erro_404(e):
        return render_template('erros/404.html'), 404

    @app.errorhandler(500)
    def erro_500(e):
        db.session.rollback()
        return render_template('erros/500.html'), 500

    # ============================================================
    # SETUP AUTOMÁTICO (cria tabelas e professor inicial)
    # ============================================================
    # Só roda em produção ou quando explicitamente solicitado.
    # Em desenvolvimento local, continuamos usando o script criar_banco.py.
    if os.getenv('AUTO_SETUP_DB') == 'true':
        with app.app_context():
            executar_setup_automatico()

    return app


def executar_setup_automatico():
    """
    Setup automático para deploy no Render.

    1. Cria todas as tabelas (se não existirem)
    2. Cria um professor administrador (se não existir nenhum)
       Usa as variáveis ADMIN_NOME, ADMIN_MATRICULA e ADMIN_SENHA
    """
    from app.models.usuario import Usuario

    try:
        # 1. Cria as tabelas
        db.create_all()
        print("[SETUP] Tabelas do banco verificadas/criadas.")

        # 2. Cria professor inicial se não existir nenhum
        tem_professor = Usuario.query.filter_by(tipo='professor').first()
        if tem_professor:
            print("[SETUP] Professor administrador já existe. Setup concluído.")
            return

        nome = os.getenv('ADMIN_NOME')
        matricula = os.getenv('ADMIN_MATRICULA')
        senha = os.getenv('ADMIN_SENHA')

        # Se não tiver as variáveis configuradas, avisa e segue
        if not all([nome, matricula, senha]):
            print("[SETUP] AVISO: variáveis ADMIN_NOME, ADMIN_MATRICULA e ADMIN_SENHA "
                  "não estão definidas. O professor administrador NÃO foi criado.")
            print("[SETUP] Configure essas variáveis no painel do Render para que "
                  "o professor seja criado automaticamente.")
            return

        # Verifica se a matrícula não está em uso (precaução)
        if Usuario.query.filter_by(matricula=matricula).first():
            print(f"[SETUP] AVISO: matrícula {matricula} já existe. "
                  "Pulando criação do administrador.")
            return

        # Cria o professor
        admin = Usuario(
            nome=nome,
            matricula=matricula,
            tipo='professor',
            ativo=True
        )
        admin.definir_senha(senha)
        db.session.add(admin)
        db.session.commit()

        print(f"[SETUP] Professor administrador criado: {nome} (matrícula: {matricula})")

    except Exception as erro:
        print(f"[SETUP] ERRO durante setup automático: {erro}")
        db.session.rollback()
