"""
Configurações do SIGEOB.

Este arquivo centraliza todas as configurações do sistema.
Em vez de espalhar valores pelo código, deixamos tudo aqui e
carregamos do arquivo .env (que não vai pro GitHub).
"""

import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para o ambiente
load_dotenv()

# Caminho absoluto da raiz do projeto (útil para montar outros caminhos)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def obter_url_banco():
    """
    Obtém a URL do banco de dados.

    O Render fornece a URL no formato 'postgres://' (mais antigo),
    mas o SQLAlchemy moderno só aceita 'postgresql://'.
    Esta função detecta isso e faz o ajuste automaticamente.
    """
    url = os.getenv('DATABASE_URL', 'postgresql://postgres:senha123@localhost:5432/sigeob')

    # Corrige o formato antigo do Render para o formato moderno
    if url.startswith('postgres://'):
        url = url.replace('postgres://', 'postgresql://', 1)

    return url


class Config:
    """Configuração base usada em todos os ambientes."""

    # Chave secreta do Flask (assinatura de cookies e sessões)
    SECRET_KEY = os.getenv('SECRET_KEY', 'chave-insegura-para-desenvolvimento')

    # URL de conexão do banco (com ajuste automático para o Render)
    SQLALCHEMY_DATABASE_URI = obter_url_banco()

    # Desliga o tracking de modificações do SQLAlchemy (economiza memória)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Configurações de conexão para ambiente de produção
    # Render fecha conexões inativas; estas opções reconectam automaticamente
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,    # testa a conexão antes de usar
        'pool_recycle': 300,      # recicla conexões a cada 5 minutos
    }

    # Pastas de upload
    UPLOAD_FOLDER_LIVROS = os.path.join(BASE_DIR, 'app', 'static', 'uploads', 'livros')
    UPLOAD_FOLDER_CAPAS = os.path.join(BASE_DIR, 'app', 'static', 'uploads', 'capas')

    # Tamanho máximo de upload: 50 MB
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024

    # Extensões permitidas nos uploads
    EXTENSOES_PDF = {'pdf'}
    EXTENSOES_IMAGEM = {'png', 'jpg', 'jpeg', 'webp'}


class DevelopmentConfig(Config):
    """Configuração para desenvolvimento local."""
    DEBUG = True


class ProductionConfig(Config):
    """Configuração para produção (Render)."""
    DEBUG = False


# Dicionário para selecionar a configuração pelo nome
configuracoes = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
