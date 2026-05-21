

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.database import db
from app.models.usuario import Usuario
from app.utils.validadores import (
    validar_senha, validar_matricula, validar_email, validar_nome
)

bp_auth = Blueprint('auth', __name__)


# ============================================================
# LOGIN
# ============================================================

@bp_auth.route('/login', methods=['GET', 'POST'])
def login():
    """Tela de login do sistema."""

    # Se o usuário já está logado, manda para a home
    if current_user.is_authenticated:
        return redirect(url_for('principal.home'))

    if request.method == 'POST':
        matricula = request.form.get('matricula', '').strip()
        senha = request.form.get('senha', '')
        lembrar = request.form.get('lembrar') == 'on'

        # Validação básica
        if not matricula or not senha:
            flash('Preencha matrícula e senha.', 'erro')
            return render_template('auth/login.html', matricula=matricula)

        # Busca o usuário no banco
        usuario = Usuario.query.filter_by(matricula=matricula).first()

        # Verifica credenciais
        if usuario is None or not usuario.verificar_senha(senha):
            flash('Matrícula ou senha incorreta.', 'erro')
            return render_template('auth/login.html', matricula=matricula)

        # Verifica se o usuário está ativo
        if not usuario.ativo:
            flash('Esta conta está desativada. Procure um professor.', 'erro')
            return render_template('auth/login.html', matricula=matricula)

        # Faz o login e salva na sessão
        login_user(usuario, remember=lembrar)

        flash(f'Bem-vindo(a), {usuario.nome.split()[0]}!', 'sucesso')

        # Se veio de uma página protegida, volta para ela; senão, home
        proxima = request.args.get('next')
        return redirect(proxima or url_for('principal.home'))

    return render_template('auth/login.html')


# ============================================================
# CADASTRO
# ============================================================

@bp_auth.route('/cadastro', methods=['GET', 'POST'])
def cadastro():


    if current_user.is_authenticated:
        return redirect(url_for('principal.home'))

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        matricula = request.form.get('matricula', '').strip()
        email = request.form.get('email', '').strip() or None
        senha = request.form.get('senha', '')
        confirmar_senha = request.form.get('confirmar_senha', '')

        # Valores para devolver em caso de erro (para não perder o que digitou)
        dados_form = {'nome': nome, 'matricula': matricula, 'email': email or ''}

        # ===== Validações =====

        valido, mensagem = validar_nome(nome)
        if not valido:
            flash(mensagem, 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        valido, mensagem = validar_matricula(matricula)
        if not valido:
            flash(mensagem, 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        valido, mensagem = validar_email(email)
        if not valido:
            flash(mensagem, 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        # Valida a senha (RN001)
        valido, mensagem = validar_senha(senha)
        if not valido:
            flash(mensagem, 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        # Confirma que as duas senhas são iguais
        if senha != confirmar_senha:
            flash('As senhas não coincidem.', 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        # ===== Verifica duplicidade =====

        if Usuario.query.filter_by(matricula=matricula).first():
            flash('Já existe uma conta com esta matrícula.', 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        if email and Usuario.query.filter_by(email=email).first():
            flash('Este e-mail já está em uso.', 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        # ===== Cria o usuário =====

        novo_usuario = Usuario(
            nome=nome,
            matricula=matricula,
            email=email,
            tipo='aluno',  # cadastro público é sempre aluno
            ativo=True
        )
        novo_usuario.definir_senha(senha)

        try:
            db.session.add(novo_usuario)
            db.session.commit()
        except Exception as erro:
            db.session.rollback()
            flash('Ocorreu um erro ao criar a conta. Tente novamente.', 'erro')
            return render_template('auth/cadastro.html', **dados_form)

        flash('Conta criada com sucesso! Faça login para continuar.', 'sucesso')
        return redirect(url_for('auth.login'))

    return render_template('auth/cadastro.html')


# ============================================================
# LOGOUT
# ============================================================

@bp_auth.route('/logout')
@login_required
def logout():
    """Encerra a sessão do usuário."""
    logout_user()
    flash('Você saiu do sistema.', 'sucesso')
    return redirect(url_for('principal.home'))


# ============================================================
# PERFIL (do próprio usuário logado)
# ============================================================

@bp_auth.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    """Tela onde o usuário vê e edita os próprios dados."""

    if request.method == 'POST':
        acao = request.form.get('acao')

        # ===== Atualizar dados pessoais =====
        if acao == 'atualizar_dados':
            nome = request.form.get('nome', '').strip()
            email = request.form.get('email', '').strip() or None

            valido, mensagem = validar_nome(nome)
            if not valido:
                flash(mensagem, 'erro')
                return redirect(url_for('auth.perfil'))

            valido, mensagem = validar_email(email)
            if not valido:
                flash(mensagem, 'erro')
                return redirect(url_for('auth.perfil'))

            # Verifica se o e-mail não está em uso por outro
            if email and email != current_user.email:
                existe = Usuario.query.filter_by(email=email).first()
                if existe and existe.id != current_user.id:
                    flash('Este e-mail já está em uso.', 'erro')
                    return redirect(url_for('auth.perfil'))

            current_user.nome = nome
            current_user.email = email
            db.session.commit()

            flash('Dados atualizados com sucesso!', 'sucesso')
            return redirect(url_for('auth.perfil'))

        # ===== Trocar senha =====
        elif acao == 'trocar_senha':
            senha_atual = request.form.get('senha_atual', '')
            senha_nova = request.form.get('senha_nova', '')
            confirmar = request.form.get('confirmar', '')

            if not current_user.verificar_senha(senha_atual):
                flash('Senha atual incorreta.', 'erro')
                return redirect(url_for('auth.perfil'))

            valido, mensagem = validar_senha(senha_nova)
            if not valido:
                flash(mensagem, 'erro')
                return redirect(url_for('auth.perfil'))

            if senha_nova != confirmar:
                flash('As senhas novas não coincidem.', 'erro')
                return redirect(url_for('auth.perfil'))

            current_user.definir_senha(senha_nova)
            db.session.commit()

            flash('Senha alterada com sucesso!', 'sucesso')
            return redirect(url_for('auth.perfil'))

    return render_template('auth/perfil.html')
