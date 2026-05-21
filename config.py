import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para o ambiente
load_dotenv()

# Caminho absoluto da raiz do projeto (útil para montar outros caminhos)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuração base usada em todos os ambientes."""

    # Chave secreta do Flask (assinatura de cookies e sessões)
    SECRET_KEY = os.getenv('SECRET_KEY', 'chave-insegura-para-desenvolvimento')

    # URL de conexão do banco (vem do .env)
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://postgres:senha123@localhost:5432/sigeob'
    )

    # Desliga o tracking de modificações do SQLAlchemy (economiza memória)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Pastas de upload
    UPLOAD_FOLDER_LIVROS = os.path.join(BASE_DIR, 'app', 'static', 'uploads', 'livros')
    UPLOAD_FOLDER_CAPAS = os.path.join(BASE_DIR, 'app', 'static', 'uploads', 'capas')

    # Tamanho máximo de upload: 50 MB (suficiente para um PDF de livro)
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024

    # Extensões permitidas nos uploads
    EXTENSOES_PDF = {'pdf'}
    EXTENSOES_IMAGEM = {'png', 'jpg', 'jpeg', 'webp'}


class DevelopmentConfig(Config):
    """Configuração para desenvolvimento local."""
    DEBUG = True


class ProductionConfig(Config):
    """Configuração para produção (quando o sistema estiver no ar)."""
    DEBUG = False


# Dicionário para selecionar a configuração pelo nome
configuracoes = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
