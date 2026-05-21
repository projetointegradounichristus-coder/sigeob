

import os
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, jsonify, send_from_directory, abort, current_app)
from flask_login import login_required, current_user

from app.database import db
from app.models.livro import Livro
from app.models.acesso import Acesso
from app.models.avaliacao import Avaliacao
from app.models.progresso import ProgressoLeitura

bp_leitura = Blueprint('leitura', __name__)


# ============================================================
# LEITOR DE PDF
# ============================================================

@bp_leitura.route('/<int:livro_id>')
@login_required
def ler(livro_id):
    """
    Tela do leitor de PDF.
    Só usuário autenticado pode acessar (RF003).
    Registra o acesso e carrega o progresso salvo, se houver.
    """
    livro = Livro.query.get_or_404(livro_id)

    if not livro.ativo:
        flash('Este livro não está disponível.', 'erro')
        return redirect(url_for('livros.listar'))

    if not livro.arquivo_pdf:
        flash('O PDF deste livro não foi enviado ainda.', 'erro')
        return redirect(url_for('livros.detalhes', livro_id=livro_id))

    # Registra o acesso (histórico)
    novo_acesso = Acesso(
        usuario_id=current_user.id,
        livro_id=livro.id
    )
    db.session.add(novo_acesso)

    # Busca o progresso existente (se houver)
    progresso = ProgressoLeitura.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first()

    # Se não existe progresso, cria um novo
    if not progresso:
        progresso = ProgressoLeitura(
            usuario_id=current_user.id,
            livro_id=livro.id,
            pagina_atual=1
        )
        db.session.add(progresso)

    db.session.commit()

    # Verifica se o usuário já avaliou este livro
    ja_avaliou = Avaliacao.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first() is not None

    return render_template(
        'leitura/leitor.html',
        livro=livro,
        progresso=progresso,
        ja_avaliou=ja_avaliou
    )


# ============================================================
# ENTREGA DO ARQUIVO PDF (protegida)
# ============================================================

@bp_leitura.route('/<int:livro_id>/pdf')
@login_required
def servir_pdf(livro_id):
    """
    Serve o arquivo PDF de forma protegida.
    Em vez de expor o PDF na URL pública, servimos via rota autenticada.
    Sem login, ninguém consegue baixar o PDF.
    """
    livro = Livro.query.get_or_404(livro_id)

    if not livro.ativo or not livro.arquivo_pdf:
        abort(404)

    pasta = current_app.config['UPLOAD_FOLDER_LIVROS']
    return send_from_directory(pasta, livro.arquivo_pdf)


# ============================================================
# SALVAR PROGRESSO (AJAX)
# ============================================================

@bp_leitura.route('/<int:livro_id>/progresso', methods=['POST'])
@login_required
def salvar_progresso(livro_id):
    """
    Salva o progresso de leitura automaticamente (RN002).
    Chamado via JavaScript (fetch) enquanto o usuário lê.
    Retorna JSON.
    """
    livro = Livro.query.get_or_404(livro_id)

    # Pega dados do JSON enviado pelo JS
    dados = request.get_json() or {}
    pagina = dados.get('pagina', 1)
    total = dados.get('total', None)

    # Validação básica
    try:
        pagina = int(pagina)
        if pagina < 1:
            pagina = 1
    except (ValueError, TypeError):
        return jsonify({'sucesso': False, 'erro': 'Página inválida'}), 400

    # Busca ou cria o progresso
    progresso = ProgressoLeitura.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first()

    if not progresso:
        progresso = ProgressoLeitura(
            usuario_id=current_user.id,
            livro_id=livro.id,
            pagina_atual=pagina
        )
        db.session.add(progresso)
    else:
        # Só atualiza se avançou (evita voltar página por acidente)
        if pagina > progresso.pagina_atual:
            progresso.pagina_atual = pagina

    # Atualiza total de páginas (primeira vez que o PDF é aberto)
    if total and (not progresso.total_paginas or progresso.total_paginas != total):
        progresso.total_paginas = total

    db.session.commit()

    return jsonify({
        'sucesso': True,
        'pagina_atual': progresso.pagina_atual,
        'percentual': progresso.percentual()
    })


# ============================================================
# FINALIZAR LIVRO
# ============================================================

@bp_leitura.route('/<int:livro_id>/finalizar', methods=['POST'])
@login_required
def finalizar(livro_id):
    """
    Marca o livro como finalizado e abre o fluxo de avaliação.
    """
    livro = Livro.query.get_or_404(livro_id)

    progresso = ProgressoLeitura.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first()

    if progresso:
        progresso.status = 'finalizado'
        if progresso.total_paginas:
            progresso.pagina_atual = progresso.total_paginas

    # Marca o último acesso como finalizado
    ultimo_acesso = Acesso.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).order_by(Acesso.data_acesso.desc()).first()

    if ultimo_acesso:
        ultimo_acesso.finalizado = True

    db.session.commit()

    # Se já avaliou, só avisa; senão, leva para tela de avaliação
    ja_avaliou = Avaliacao.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first() is not None

    if ja_avaliou:
        flash('Parabéns por concluir a leitura!', 'sucesso')
        return redirect(url_for('livros.detalhes', livro_id=livro.id))
    else:
        flash('Você concluiu o livro! Que tal deixar uma avaliação?', 'sucesso')
        return redirect(url_for('leitura.avaliar', livro_id=livro.id))


# ============================================================
# AVALIAR LIVRO
# ============================================================

@bp_leitura.route('/<int:livro_id>/avaliar', methods=['GET', 'POST'])
@login_required
def avaliar(livro_id):
    """
    Tela/ação de avaliação com estrelas (RN005).
    Um usuário só pode avaliar um livro uma vez.
    """
    livro = Livro.query.get_or_404(livro_id)

    # Verifica se já avaliou
    avaliacao_existente = Avaliacao.query.filter_by(
        usuario_id=current_user.id,
        livro_id=livro.id
    ).first()

    if request.method == 'POST':
        if avaliacao_existente:
            flash('Você já avaliou este livro.', 'aviso')
            return redirect(url_for('livros.detalhes', livro_id=livro.id))

        # Validações
        try:
            nota = int(request.form.get('nota', 0))
        except (ValueError, TypeError):
            nota = 0

        if nota < 1 or nota > 5:
            flash('Selecione uma nota de 1 a 5 estrelas.', 'erro')
            return redirect(url_for('leitura.avaliar', livro_id=livro.id))

        comentario = request.form.get('comentario', '').strip() or None

        nova_avaliacao = Avaliacao(
            usuario_id=current_user.id,
            livro_id=livro.id,
            nota=nota,
            comentario=comentario
        )

        try:
            db.session.add(nova_avaliacao)
            db.session.commit()
            flash('Obrigado pela sua avaliação!', 'sucesso')
            return redirect(url_for('livros.detalhes', livro_id=livro.id))
        except Exception:
            db.session.rollback()
            flash('Erro ao salvar avaliação.', 'erro')

    return render_template('leitura/avaliar.html',
                           livro=livro,
                           ja_avaliou=avaliacao_existente is not None)


# ============================================================
# MEUS LIVROS
# ============================================================

@bp_leitura.route('/meus-livros')
@login_required
def meus_livros():
    """
    Tela que mostra os livros que o usuário está lendo ou já finalizou.
    """
    # Busca todos os progressos do usuário
    progressos = ProgressoLeitura.query.filter_by(
        usuario_id=current_user.id
    ).order_by(ProgressoLeitura.atualizado_em.desc()).all()

    # Separa em duas listas
    em_leitura = [p for p in progressos if p.status == 'em_andamento']
    finalizados = [p for p in progressos if p.status == 'finalizado']

    return render_template(
        'leitura/meus_livros.html',
        em_leitura=em_leitura,
        finalizados=finalizados
    )
