
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required

from app.database import db
from app.models.usuario import Usuario
from app.utils.decoradores import somente_professor
from app.utils.validadores import (
    validar_senha, validar_matricula, validar_email, validar_nome
)

bp_usuarios = Blueprint('usuarios', __name__)


# ============================================================
# LISTAR
# ============================================================

@bp_usuarios.route('/')
@login_required
@somente_professor
def listar():
    """Lista todos os usuários do sistema, com busca opcional."""

    # Filtros da query string
    busca = request.args.get('busca', '').strip()
    tipo = request.args.get('tipo', '').strip()

    # Começa com todos
    query = Usuario.query

    # Aplica filtros
    if busca:
        # Busca em nome OU matrícula
        query = query.filter(
            db.or_(
                Usuario.nome.ilike(f'%{busca}%'),
                Usuario.matricula.ilike(f'%{busca}%')
            )
        )

    if tipo in ('aluno', 'professor'):
        query = query.filter_by(tipo=tipo)

    usuarios = query.order_by(Usuario.nome.asc()).all()

    # Contagens para mostrar nos cards de estatística
    total_alunos = Usuario.query.filter_by(tipo='aluno').count()
    total_professores = Usuario.query.filter_by(tipo='professor').count()

    return render_template(
        'usuarios/listar.html',
        usuarios=usuarios,
        busca=busca,
        tipo=tipo,
        total_alunos=total_alunos,
        total_professores=total_professores
    )


# ============================================================
# NOVO / CRIAR
# ============================================================

@bp_usuarios.route('/novo', methods=['GET', 'POST'])
@login_required
@somente_professor
def novo():
    """Criar novo usuário (aluno ou professor)."""

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        matricula = request.form.get('matricula', '').strip()
        email = request.form.get('email', '').strip() or None
        tipo = request.form.get('tipo', 'aluno')
        senha = request.form.get('senha', '')

        dados = {'nome': nome, 'matricula': matricula, 'email': email or '', 'tipo': tipo}

        # Validações
        for validador, valor in [
            (validar_nome, nome),
            (validar_matricula, matricula),
            (validar_email, email),
            (validar_senha, senha)
        ]:
            valido, mensagem = validador(valor)
            if not valido:
                flash(mensagem, 'erro')
                return render_template('usuarios/formulario.html', dados=dados, modo='novo')

        if tipo not in ('aluno', 'professor'):
            flash('Tipo de usuário inválido.', 'erro')
            return render_template('usuarios/formulario.html', dados=dados, modo='novo')

        # Duplicidade
        if Usuario.query.filter_by(matricula=matricula).first():
            flash('Já existe um usuário com esta matrícula.', 'erro')
            return render_template('usuarios/formulario.html', dados=dados, modo='novo')

        if email and Usuario.query.filter_by(email=email).first():
            flash('Este e-mail já está em uso.', 'erro')
            return render_template('usuarios/formulario.html', dados=dados, modo='novo')

        # Cria
        novo_usuario = Usuario(
            nome=nome,
            matricula=matricula,
            email=email,
            tipo=tipo,
            ativo=True
        )
        novo_usuario.definir_senha(senha)

        try:
            db.session.add(novo_usuario)
            db.session.commit()
            flash(f'Usuário "{nome}" cadastrado com sucesso!', 'sucesso')
            return redirect(url_for('usuarios.listar'))
        except Exception:
            db.session.rollback()
            flash('Erro ao salvar usuário.', 'erro')

    return render_template('usuarios/formulario.html', dados={}, modo='novo')


# ============================================================
# EDITAR
# ============================================================

@bp_usuarios.route('/<int:usuario_id>/editar', methods=['GET', 'POST'])
@login_required
@somente_professor
def editar(usuario_id):
    """Edita um usuário existente."""

    usuario = Usuario.query.get_or_404(usuario_id)

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        matricula = request.form.get('matricula', '').strip()
        email = request.form.get('email', '').strip() or None
        tipo = request.form.get('tipo', 'aluno')
        senha = request.form.get('senha', '')  # opcional na edição

        # Validações
        valido, mensagem = validar_nome(nome)
        if not valido:
            flash(mensagem, 'erro')
            return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        valido, mensagem = validar_matricula(matricula)
        if not valido:
            flash(mensagem, 'erro')
            return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        valido, mensagem = validar_email(email)
        if not valido:
            flash(mensagem, 'erro')
            return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        # Se preencheu nova senha, valida
        if senha:
            valido, mensagem = validar_senha(senha)
            if not valido:
                flash(mensagem, 'erro')
                return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        # Duplicidade (ignora o próprio usuário)
        existe_matricula = Usuario.query.filter_by(matricula=matricula).first()
        if existe_matricula and existe_matricula.id != usuario.id:
            flash('Já existe outro usuário com esta matrícula.', 'erro')
            return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        if email:
            existe_email = Usuario.query.filter_by(email=email).first()
            if existe_email and existe_email.id != usuario.id:
                flash('Este e-mail já está em uso.', 'erro')
                return redirect(url_for('usuarios.editar', usuario_id=usuario_id))

        # Atualiza
        usuario.nome = nome
        usuario.matricula = matricula
        usuario.email = email
        usuario.tipo = tipo
        if senha:
            usuario.definir_senha(senha)

        try:
            db.session.commit()
            flash(f'Usuário "{nome}" atualizado com sucesso!', 'sucesso')
            return redirect(url_for('usuarios.listar'))
        except Exception:
            db.session.rollback()
            flash('Erro ao atualizar usuário.', 'erro')

    dados = {
        'nome': usuario.nome,
        'matricula': usuario.matricula,
        'email': usuario.email or '',
        'tipo': usuario.tipo
    }
    return render_template('usuarios/formulario.html',
                           dados=dados, modo='editar', usuario=usuario)


# ============================================================
# EXCLUIR
# ============================================================

@bp_usuarios.route('/<int:usuario_id>/excluir', methods=['POST'])
@login_required
@somente_professor
def excluir(usuario_id):
    """Exclui um usuário do sistema."""

    usuario = Usuario.query.get_or_404(usuario_id)

    # Não permite excluir a si mesmo
    if usuario.id == current_user.id:
        flash('Você não pode excluir sua própria conta.', 'erro')
        return redirect(url_for('usuarios.listar'))

    try:
        nome = usuario.nome
        db.session.delete(usuario)
        db.session.commit()
        flash(f'Usuário "{nome}" excluído com sucesso.', 'sucesso')
    except Exception:
        db.session.rollback()
        flash('Erro ao excluir usuário.', 'erro')

    return redirect(url_for('usuarios.listar'))


# ============================================================
# ATIVAR / DESATIVAR
# ============================================================

@bp_usuarios.route('/<int:usuario_id>/alternar-ativo', methods=['POST'])
@login_required
@somente_professor
def alternar_ativo(usuario_id):
    """Ativa ou desativa um usuário (alternativa mais segura que excluir)."""

    usuario = Usuario.query.get_or_404(usuario_id)

    if usuario.id == current_user.id:
        flash('Você não pode desativar sua própria conta.', 'erro')
        return redirect(url_for('usuarios.listar'))

    usuario.ativo = not usuario.ativo
    db.session.commit()

    status = 'ativado' if usuario.ativo else 'desativado'
    flash(f'Usuário "{usuario.nome}" {status}.', 'sucesso')

    return redirect(url_for('usuarios.listar'))
