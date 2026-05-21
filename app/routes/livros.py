

from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, current_app)
from flask_login import login_required

from app.database import db
from app.models.livro import Livro
from app.utils.decoradores import somente_professor
from app.utils.uploads import salvar_arquivo, apagar_arquivo

bp_livros = Blueprint('livros', __name__)


# ============================================================
# CATÁLOGO PÚBLICO (LISTAR + PESQUISAR)
# ============================================================

@bp_livros.route('/')
def listar():

    # Filtros da URL
    busca = request.args.get('busca', '').strip()
    categoria = request.args.get('categoria', '').strip()
    pagina = request.args.get('pagina', 1, type=int)
    por_pagina = 12  # livros por página

    # Query base — só livros ativos
    query = Livro.query.filter_by(ativo=True)

    # Pesquisa por título, autor ou categoria (RF005)
    if busca:
        termo = f'%{busca}%'
        query = query.filter(
            db.or_(
                Livro.titulo.ilike(termo),
                Livro.autor.ilike(termo),
                Livro.categoria.ilike(termo)
            )
        )

    # Filtro adicional de categoria exata
    if categoria:
        query = query.filter_by(categoria=categoria)

    # Ordena alfabeticamente por título
    query = query.order_by(Livro.titulo.asc())

    # Aplica paginação (Flask-SQLAlchemy já tem método pronto)
    paginacao = query.paginate(page=pagina, per_page=por_pagina, error_out=False)
    livros = paginacao.items

    # Lista de categorias distintas (para o filtro)
    # Pega apenas categorias que existem em livros ativos
    categorias_db = db.session.query(Livro.categoria).filter_by(ativo=True).distinct().all()
    categorias = sorted([c[0] for c in categorias_db if c[0]])

    # Total geral (antes dos filtros) — para mostrar no banner
    total_acervo = Livro.query.filter_by(ativo=True).count()

    return render_template(
        'livros/listar.html',
        livros=livros,
        paginacao=paginacao,
        busca=busca,
        categoria=categoria,
        categorias=categorias,
        total_acervo=total_acervo
    )


# ============================================================
# DETALHES DO LIVRO
# ============================================================

@bp_livros.route('/<int:livro_id>')
def detalhes(livro_id):
    """Página de detalhes de um livro específico."""
    livro = Livro.query.get_or_404(livro_id)

    # Se o livro está inativo, só professor pode ver
    from flask_login import current_user
    if not livro.ativo:
        if not current_user.is_authenticated or not current_user.is_professor():
            flash('Livro não disponível.', 'erro')
            return redirect(url_for('livros.listar'))

    return render_template('livros/detalhes.html', livro=livro)


# ============================================================
# NOVO LIVRO
# ============================================================

@bp_livros.route('/novo', methods=['GET', 'POST'])
@login_required
@somente_professor
def novo():
    """Cadastrar novo livro no acervo (RF002)."""

    if request.method == 'POST':
        # Coleta dados
        titulo = request.form.get('titulo', '').strip()
        autor = request.form.get('autor', '').strip()
        editora = request.form.get('editora', '').strip()
        ano_str = request.form.get('ano_publicacao', '').strip()
        codigo = request.form.get('codigo', '').strip()
        categoria = request.form.get('categoria', '').strip()
        descricao = request.form.get('descricao', '').strip() or None

        # Valores para devolver em caso de erro
        dados = {
            'titulo': titulo, 'autor': autor, 'editora': editora,
            'ano_publicacao': ano_str, 'codigo': codigo,
            'categoria': categoria, 'descricao': descricao or ''
        }

        # ===== Validações =====
        if not titulo or len(titulo) < 2:
            flash('O título é obrigatório (mínimo 2 caracteres).', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        if not autor or len(autor) < 2:
            flash('O autor é obrigatório.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        if not editora:
            flash('A editora é obrigatória.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        # Ano precisa ser número válido
        try:
            ano_publicacao = int(ano_str)
            if ano_publicacao < 1000 or ano_publicacao > 2100:
                raise ValueError()
        except (ValueError, TypeError):
            flash('Ano de publicação inválido.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        if not codigo:
            flash('O código do livro é obrigatório.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        if not categoria:
            flash('A categoria é obrigatória.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        # ===== Duplicidade (RN004) =====
        # Código deve ser único
        if Livro.query.filter_by(codigo=codigo).first():
            flash('Já existe um livro cadastrado com este código.', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        # Combinação título + autor + editora + ano deve ser única (RN004)
        livro_duplicado = Livro.query.filter_by(
            titulo=titulo, autor=autor, editora=editora,
            ano_publicacao=ano_publicacao
        ).first()
        if livro_duplicado:
            flash('Este livro já existe no acervo (mesmo título, autor, editora e ano).', 'erro')
            return render_template('livros/formulario.html', dados=dados, modo='novo')

        # ===== Upload de arquivos =====
        nome_pdf = None
        nome_capa = None

        # PDF (opcional)
        arquivo_pdf = request.files.get('arquivo_pdf')
        if arquivo_pdf and arquivo_pdf.filename:
            sucesso, resultado = salvar_arquivo(
                arquivo_pdf,
                current_app.config['UPLOAD_FOLDER_LIVROS'],
                current_app.config['EXTENSOES_PDF']
            )
            if not sucesso:
                flash(f'Erro no PDF: {resultado}', 'erro')
                return render_template('livros/formulario.html', dados=dados, modo='novo')
            nome_pdf = resultado

        # Capa (opcional)
        arquivo_capa = request.files.get('capa')
        if arquivo_capa and arquivo_capa.filename:
            sucesso, resultado = salvar_arquivo(
                arquivo_capa,
                current_app.config['UPLOAD_FOLDER_CAPAS'],
                current_app.config['EXTENSOES_IMAGEM']
            )
            if not sucesso:
                # Se deu erro na capa, apaga o PDF que já foi salvo
                if nome_pdf:
                    apagar_arquivo(nome_pdf, current_app.config['UPLOAD_FOLDER_LIVROS'])
                flash(f'Erro na capa: {resultado}', 'erro')
                return render_template('livros/formulario.html', dados=dados, modo='novo')
            nome_capa = resultado

        # ===== Cria o livro =====
        novo_livro = Livro(
            titulo=titulo,
            autor=autor,
            editora=editora,
            ano_publicacao=ano_publicacao,
            codigo=codigo,
            categoria=categoria,
            descricao=descricao,
            arquivo_pdf=nome_pdf,
            capa=nome_capa,
            ativo=True
        )

        try:
            db.session.add(novo_livro)
            db.session.commit()
            flash(f'Livro "{titulo}" cadastrado com sucesso!', 'sucesso')
            return redirect(url_for('livros.detalhes', livro_id=novo_livro.id))
        except Exception:
            db.session.rollback()
            # Limpa arquivos que já foram salvos
            if nome_pdf:
                apagar_arquivo(nome_pdf, current_app.config['UPLOAD_FOLDER_LIVROS'])
            if nome_capa:
                apagar_arquivo(nome_capa, current_app.config['UPLOAD_FOLDER_CAPAS'])
            flash('Erro ao cadastrar livro.', 'erro')

    return render_template('livros/formulario.html', dados={}, modo='novo')


# ============================================================
# EDITAR LIVRO
# ============================================================

@bp_livros.route('/<int:livro_id>/editar', methods=['GET', 'POST'])
@login_required
@somente_professor
def editar(livro_id):
    """Edita um livro existente."""
    livro = Livro.query.get_or_404(livro_id)

    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        autor = request.form.get('autor', '').strip()
        editora = request.form.get('editora', '').strip()
        ano_str = request.form.get('ano_publicacao', '').strip()
        codigo = request.form.get('codigo', '').strip()
        categoria = request.form.get('categoria', '').strip()
        descricao = request.form.get('descricao', '').strip() or None

        # Validações
        if not all([titulo, autor, editora, codigo, categoria]):
            flash('Preencha todos os campos obrigatórios.', 'erro')
            return redirect(url_for('livros.editar', livro_id=livro_id))

        try:
            ano_publicacao = int(ano_str)
            if ano_publicacao < 1000 or ano_publicacao > 2100:
                raise ValueError()
        except (ValueError, TypeError):
            flash('Ano inválido.', 'erro')
            return redirect(url_for('livros.editar', livro_id=livro_id))

        # Duplicidade (ignora o próprio livro)
        existe_codigo = Livro.query.filter_by(codigo=codigo).first()
        if existe_codigo and existe_codigo.id != livro.id:
            flash('Já existe outro livro com este código.', 'erro')
            return redirect(url_for('livros.editar', livro_id=livro_id))

        duplicado = Livro.query.filter_by(
            titulo=titulo, autor=autor, editora=editora,
            ano_publicacao=ano_publicacao
        ).first()
        if duplicado and duplicado.id != livro.id:
            flash('Já existe outro livro com estes mesmos dados.', 'erro')
            return redirect(url_for('livros.editar', livro_id=livro_id))

        # Atualiza campos
        livro.titulo = titulo
        livro.autor = autor
        livro.editora = editora
        livro.ano_publicacao = ano_publicacao
        livro.codigo = codigo
        livro.categoria = categoria
        livro.descricao = descricao

        # Upload de novo PDF (substitui o atual)
        arquivo_pdf = request.files.get('arquivo_pdf')
        if arquivo_pdf and arquivo_pdf.filename:
            sucesso, resultado = salvar_arquivo(
                arquivo_pdf,
                current_app.config['UPLOAD_FOLDER_LIVROS'],
                current_app.config['EXTENSOES_PDF']
            )
            if sucesso:
                # Apaga o antigo
                if livro.arquivo_pdf:
                    apagar_arquivo(livro.arquivo_pdf, current_app.config['UPLOAD_FOLDER_LIVROS'])
                livro.arquivo_pdf = resultado
            else:
                flash(f'Erro no PDF: {resultado}', 'erro')
                return redirect(url_for('livros.editar', livro_id=livro_id))

        # Upload de nova capa (substitui a atual)
        arquivo_capa = request.files.get('capa')
        if arquivo_capa and arquivo_capa.filename:
            sucesso, resultado = salvar_arquivo(
                arquivo_capa,
                current_app.config['UPLOAD_FOLDER_CAPAS'],
                current_app.config['EXTENSOES_IMAGEM']
            )
            if sucesso:
                if livro.capa:
                    apagar_arquivo(livro.capa, current_app.config['UPLOAD_FOLDER_CAPAS'])
                livro.capa = resultado
            else:
                flash(f'Erro na capa: {resultado}', 'erro')
                return redirect(url_for('livros.editar', livro_id=livro_id))

        try:
            db.session.commit()
            flash(f'Livro "{titulo}" atualizado com sucesso!', 'sucesso')
            return redirect(url_for('livros.detalhes', livro_id=livro.id))
        except Exception:
            db.session.rollback()
            flash('Erro ao atualizar livro.', 'erro')

    # GET — monta dados para o formulário
    dados = {
        'titulo': livro.titulo,
        'autor': livro.autor,
        'editora': livro.editora,
        'ano_publicacao': livro.ano_publicacao,
        'codigo': livro.codigo,
        'categoria': livro.categoria,
        'descricao': livro.descricao or ''
    }
    return render_template('livros/formulario.html',
                           dados=dados, modo='editar', livro=livro)


# ============================================================
# EXCLUIR LIVRO
# ============================================================

@bp_livros.route('/<int:livro_id>/excluir', methods=['POST'])
@login_required
@somente_professor
def excluir(livro_id):
    """Exclui um livro do acervo (apaga também arquivos físicos)."""
    livro = Livro.query.get_or_404(livro_id)

    try:
        titulo = livro.titulo

        # Apaga arquivos físicos antes de apagar o registro
        if livro.arquivo_pdf:
            apagar_arquivo(livro.arquivo_pdf, current_app.config['UPLOAD_FOLDER_LIVROS'])
        if livro.capa:
            apagar_arquivo(livro.capa, current_app.config['UPLOAD_FOLDER_CAPAS'])

        db.session.delete(livro)
        db.session.commit()

        flash(f'Livro "{titulo}" excluído com sucesso.', 'sucesso')
    except Exception:
        db.session.rollback()
        flash('Erro ao excluir livro.', 'erro')

    return redirect(url_for('livros.listar'))
