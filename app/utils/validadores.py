"""
Validadores do SIGEOB.

Funções auxiliares para validar dados de formulários:
- Senha forte (RN001)
- Matrícula
- E-mail
"""

import re


def validar_senha(senha):
    """
    Valida a força da senha conforme RN001.

    Regras:
    - No mínimo 8 caracteres
    - Pelo menos uma letra maiúscula
    - Pelo menos uma letra minúscula
    - Pelo menos um caractere especial

    Retorna:
        (bool, str): (True, '') se válida, (False, 'mensagem') caso contrário
    """
    if not senha or len(senha) < 8:
        return False, 'A senha deve ter no mínimo 8 caracteres.'

    if not re.search(r'[A-Z]', senha):
        return False, 'A senha deve conter pelo menos uma letra maiúscula.'

    if not re.search(r'[a-z]', senha):
        return False, 'A senha deve conter pelo menos uma letra minúscula.'

    # Caractere especial: qualquer coisa que não seja letra ou número
    if not re.search(r'[^A-Za-z0-9]', senha):
        return False, 'A senha deve conter pelo menos um caractere especial.'

    return True, ''


def validar_matricula(matricula):
    """Valida o formato da matrícula (apenas números, 4-20 dígitos)."""
    if not matricula:
        return False, 'A matrícula é obrigatória.'

    matricula = matricula.strip()

    if not matricula.isdigit():
        return False, 'A matrícula deve conter apenas números.'

    if len(matricula) < 4 or len(matricula) > 20:
        return False, 'A matrícula deve ter entre 4 e 20 dígitos.'

    return True, ''


def validar_email(email):
    """Valida o formato de e-mail (opcional)."""
    if not email:
        return True, ''  # e-mail é opcional

    padrao = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(padrao, email):
        return False, 'E-mail inválido.'

    return True, ''


def validar_nome(nome):
    """Valida o nome do usuário."""
    if not nome or not nome.strip():
        return False, 'O nome é obrigatório.'

    nome = nome.strip()
    if len(nome) < 3:
        return False, 'O nome deve ter no mínimo 3 caracteres.'

    if len(nome) > 120:
        return False, 'O nome pode ter no máximo 120 caracteres.'

    return True, ''
