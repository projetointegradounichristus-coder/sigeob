"""
Funções auxiliares para upload de arquivos.

Responsável por:
- Validar extensão e tamanho dos arquivos
- Gerar nomes únicos (evita conflitos e nomes inseguros)
- Salvar no diretório correto
- Apagar arquivos antigos (quando se troca capa ou PDF)
"""

import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app


def extensao_permitida(nome_arquivo, extensoes_permitidas):
    """
    Verifica se a extensão do arquivo está na lista permitida.
    Retorna True se estiver permitido.
    """
    if not nome_arquivo or '.' not in nome_arquivo:
        return False

    extensao = nome_arquivo.rsplit('.', 1)[1].lower()
    return extensao in extensoes_permitidas


def gerar_nome_unico(nome_original):
    """
    Gera um nome único para o arquivo, mantendo a extensão original.
    Ex: "meu livro.pdf" -> "a1b2c3d4-e5f6-7890.pdf"

    Isso evita dois problemas:
    1. Conflito de nomes (dois livros com mesmo nome sobrescreveriam)
    2. Nomes com caracteres problemáticos (acentos, espaços, etc)
    """
    # Pega só a extensão
    extensao = nome_original.rsplit('.', 1)[1].lower()

    # Gera um nome aleatório único (UUID) + extensão
    nome_unico = f"{uuid.uuid4().hex}.{extensao}"

    return nome_unico


def salvar_arquivo(arquivo, pasta_destino, extensoes_permitidas):
    """
    Salva um arquivo enviado pelo usuário na pasta de uploads.

    Parâmetros:
        arquivo: objeto FileStorage do formulário (request.files['campo'])
        pasta_destino: caminho absoluto da pasta onde salvar
        extensoes_permitidas: conjunto de extensões aceitas, ex: {'pdf'}

    Retorna:
        (True, 'nome_salvo.pdf') se deu certo
        (False, 'mensagem de erro') se falhou
    """
    # Verifica se foi enviado algum arquivo
    if not arquivo or arquivo.filename == '':
        return False, 'Nenhum arquivo selecionado.'

    # Valida extensão
    if not extensao_permitida(arquivo.filename, extensoes_permitidas):
        extensoes_str = ', '.join(sorted(extensoes_permitidas))
        return False, f'Extensão não permitida. Use: {extensoes_str}.'

    # Gera nome único e caminho completo
    nome_seguro = secure_filename(arquivo.filename)  # remove caracteres suspeitos
    nome_final = gerar_nome_unico(nome_seguro)
    caminho_completo = os.path.join(pasta_destino, nome_final)

    # Salva no disco
    try:
        arquivo.save(caminho_completo)
        return True, nome_final
    except Exception as erro:
        return False, f'Erro ao salvar arquivo: {str(erro)}'


def apagar_arquivo(nome_arquivo, pasta):
    """
    Apaga um arquivo do disco.
    Usado quando se substitui a capa ou PDF de um livro.
    Não dá erro se o arquivo não existir (apenas ignora).
    """
    if not nome_arquivo:
        return

    caminho = os.path.join(pasta, nome_arquivo)
    try:
        if os.path.exists(caminho):
            os.remove(caminho)
    except Exception:
        # Falha silenciosa — não queremos travar o sistema por causa
        # de um arquivo órfão. O admin pode limpar depois.
        pass
