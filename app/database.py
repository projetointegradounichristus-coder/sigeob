from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

# ORM do banco de dados
db = SQLAlchemy()

# Gerenciador de migrações
migrate = Migrate()

# Gerenciador de login/sessão
login_manager = LoginManager()

# Rota para onde o usuário é redirecionado quando tenta acessar
# uma página protegida sem estar logado
login_manager.login_view = 'auth.login'

# Mensagem exibida quando o login é obrigatório
login_manager.login_message = 'Você precisa estar logado para acessar esta página.'
login_manager.login_message_category = 'aviso'
