

document.addEventListener('DOMContentLoaded', function () {

    const campoSenha = document.getElementById('senha');
    const caixaRequisitos = document.getElementById('senha-requisitos');

    if (!campoSenha || !caixaRequisitos) return;

    // Mostra a caixa de requisitos quando o usuário foca no campo
    campoSenha.addEventListener('focus', function () {
        caixaRequisitos.classList.add('visivel');
    });

    // A cada tecla digitada, verifica quais regras foram atendidas
    campoSenha.addEventListener('input', function () {
        const senha = campoSenha.value;

        const regras = {
            tamanho:   senha.length >= 8,
            maiuscula: /[A-Z]/.test(senha),
            minuscula: /[a-z]/.test(senha),
            especial:  /[^A-Za-z0-9]/.test(senha)
        };

        // Atualiza cada item da lista visual
        for (const regra in regras) {
            const item = caixaRequisitos.querySelector('[data-regra="' + regra + '"]');
            if (!item) continue;

            const icone = item.querySelector('i');

            if (regras[regra]) {
                item.classList.add('ok');
                icone.classList.remove('ph-circle');
                icone.classList.add('ph-check-circle');
            } else {
                item.classList.remove('ok');
                icone.classList.add('ph-circle');
                icone.classList.remove('ph-check-circle');
            }
        }
    });
});
