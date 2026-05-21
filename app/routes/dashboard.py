"""
Blueprint do dashboard de relatórios.

Área administrativa com relatórios gerenciais, acessível apenas a professores.

Rotas:
- GET /dashboard -> painel com totais, alunos mais ativos e gráfico de acessos

Os relatórios ajudam a escola a entender o uso da biblioteca:
quais alunos leem mais, quantos acessos por período, etc.
"""

from datetime import datetime, timedelta
from flask import Blueprint, render_template
from flask_login import login_required

from app.database import db
from app.models.usuario import Usuario
from app.models.livro import Livro
from app.models.acesso import Acesso
from app.models.avaliacao import Avaliacao
from app.models.progresso import ProgressoLeitura
from app.utils.decoradores import somente_professor

bp_dashboard = Blueprint('dashboard', __name__)


@bp_dashboard.route('/')
@login_required
@somente_professor
def painel():
    """Painel principal de relatórios."""

    # ===== 1. TOTAIS GERAIS =====
    total_livros = Livro.query.filter_by(ativo=True).count()
    total_alunos = Usuario.query.filter_by(tipo='aluno').count()
    total_professores = Usuario.query.filter_by(tipo='professor').count()
    total_acessos = Acesso.query.count()
    total_avaliacoes = Avaliacao.query.count()
    total_finalizados = ProgressoLeitura.query.filter_by(status='finalizado').count()

    totais = {
        'livros': total_livros,
        'alunos': total_alunos,
        'professores': total_professores,
        'acessos': total_acessos,
        'avaliacoes': total_avaliacoes,
        'finalizados': total_finalizados,
    }

    # ===== 2. ALUNOS MAIS ATIVOS =====
    # Conta quantos acessos cada aluno fez, ordena do maior para o menor.
    # Usa um JOIN entre acessos e usuários, agrupando por usuário.
    alunos_ativos_query = db.session.query(
        Usuario,
        db.func.count(Acesso.id).label('total_acessos')
    ).join(
        Acesso, Acesso.usuario_id == Usuario.id
    ).filter(
        Usuario.tipo == 'aluno'
    ).group_by(
        Usuario.id
    ).order_by(
        db.desc('total_acessos')
    ).limit(10).all()

    # Monta lista com aluno + número de acessos + livros finalizados
    alunos_ativos = []
    for usuario, qtd_acessos in alunos_ativos_query:
        finalizados = ProgressoLeitura.query.filter_by(
            usuario_id=usuario.id, status='finalizado'
        ).count()
        alunos_ativos.append({
            'usuario': usuario,
            'acessos': qtd_acessos,
            'finalizados': finalizados
        })

    # ===== 3. GRÁFICO DE ACESSOS (últimos 7 dias) =====
    # Para cada um dos últimos 7 dias, conta quantos acessos houve.
    hoje = datetime.utcnow().date()
    grafico_labels = []
    grafico_valores = []

    nomes_dias = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']

    for i in range(6, -1, -1):  # de 6 dias atrás até hoje
        dia = hoje - timedelta(days=i)
        inicio = datetime.combine(dia, datetime.min.time())
        fim = datetime.combine(dia, datetime.max.time())

        qtd = Acesso.query.filter(
            Acesso.data_acesso >= inicio,
            Acesso.data_acesso <= fim
        ).count()

        # Label: "Seg 12" (dia da semana + número)
        label = f"{nomes_dias[dia.weekday()]} {dia.day:02d}"
        grafico_labels.append(label)
        grafico_valores.append(qtd)

    # Valor máximo do gráfico (para calcular a altura das barras)
    grafico_max = max(grafico_valores) if grafico_valores and max(grafico_valores) > 0 else 1

    grafico = {
        'labels': grafico_labels,
        'valores': grafico_valores,
        'maximo': grafico_max,
    }

    return render_template(
        'dashboard/painel.html',
        totais=totais,
        alunos_ativos=alunos_ativos,
        grafico=grafico
    )
