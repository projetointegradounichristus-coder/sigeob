"""
Script para criar as tabelas do banco de dados e o professor inicial.

Uso:
    python scripts/criar_banco.py

O que ele faz:
1. Conecta no PostgreSQL
2. Cria todas as tabelas
3. Pergunta se quer criar um professor administrador inicial
   (necessário para acessar a área de gestão de usuários)
"""

import sys
import os
import getpass

# Adiciona a raiz do projeto ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.database import db
from app.models.usuario import Usuario
from app.utils.validadores import validar_senha


def criar_tabelas(app):
    """Cria todas as tabelas no banco de dados."""
    with app.app_context():
        try:
            db.create_all()

            inspetor = db.inspect(db.engine)
            tabelas = inspetor.get_table_names()

            print("✓ Tabelas criadas com sucesso!")
            print()
            print("Tabelas no banco:")
            for tabela in sorted(tabelas):
                colunas = inspetor.get_columns(tabela)
                print(f"  • {tabela} ({len(colunas)} colunas)")
            print()
            return True

        except Exception as erro:
            print(f"✗ Erro ao criar tabelas: {erro}")
            print()
            print("Verifique se:")
            print("  1. O PostgreSQL está rodando")
            print("  2. O banco 'sigeob' já foi criado")
            print("  3. As credenciais no arquivo .env estão corretas")
            return False


def criar_professor_inicial(app):
    """Cria um professor administrador para o primeiro acesso."""

    with app.app_context():
        # Se já existe algum professor, pula
        tem_professor = Usuario.query.filter_by(tipo='professor').first()
        if tem_professor:
            print("✓ Já existe um professor cadastrado. Pulando criação inicial.")
            return

        print("=" * 60)
        print("Criar professor administrador")
        print("=" * 60)
        print()
        print("Nenhum professor encontrado no sistema.")
        print("Vamos criar o primeiro professor (conta administradora).")
        print()

        resposta = input("Deseja criar agora? [S/n]: ").strip().lower()
        if resposta and resposta not in ('s', 'sim', 'y', 'yes'):
            print("✗ Criação pulada. Você pode rodar este script novamente depois.")
            return

        # Coleta os dados
        while True:
            nome = input("Nome completo: ").strip()
            if len(nome) >= 3:
                break
            print("  Nome deve ter no mínimo 3 caracteres.")

        while True:
            matricula = input("Matrícula (apenas números): ").strip()
            if matricula.isdigit() and 4 <= len(matricula) <= 20:
                # Verifica se já existe
                if Usuario.query.filter_by(matricula=matricula).first():
                    print("  Esta matrícula já está em uso.")
                    continue
                break
            print("  Matrícula inválida (4 a 20 dígitos numéricos).")

        email = input("E-mail (opcional, tecle Enter para pular): ").strip() or None

        while True:
            senha = getpass.getpass("Senha (mín. 8 chars, com maiúscula/minúscula/especial): ")
            valido, msg = validar_senha(senha)
            if not valido:
                print(f"  {msg}")
                continue

            confirmacao = getpass.getpass("Confirme a senha: ")
            if senha != confirmacao:
                print("  As senhas não coincidem.")
                continue
            break

        # Cria o professor
        professor = Usuario(
            nome=nome,
            matricula=matricula,
            email=email,
            tipo='professor',
            ativo=True
        )
        professor.definir_senha(senha)

        db.session.add(professor)
        db.session.commit()

        print()
        print("✓ Professor administrador criado com sucesso!")
        print(f"  Nome: {nome}")
        print(f"  Matrícula: {matricula}")
        print("  Agora você pode fazer login e gerenciar o sistema.")


def main():
    print("=" * 60)
    print("SIGEOB - Setup do banco de dados")
    print("=" * 60)
    print()

    app = create_app()
    print(f"Banco de dados: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print()

    # 1. Cria as tabelas
    if not criar_tabelas(app):
        sys.exit(1)

    # 2. Oferece criar professor inicial
    try:
        criar_professor_inicial(app)
    except KeyboardInterrupt:
        print("\n\nInterrompido pelo usuário.")

    print()
    print("Setup concluído! Execute 'python run.py' para iniciar o sistema.")


if __name__ == '__main__':
    main()
