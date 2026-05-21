

document.addEventListener('DOMContentLoaded', function () {

    const container = document.getElementById('estrelas-input');
    if (!container) return;

    const estrelas = container.querySelectorAll('.estrela-btn');
    const inputNota = document.getElementById('nota-valor');
    const feedback = document.getElementById('estrelas-feedback');
    const btnEnviar = document.getElementById('btn-enviar-avaliacao');

    let notaSelecionada = 0;

    const mensagens = {
        1: 'Ruim — não gostei',
        2: 'Regular — tem seus problemas',
        3: 'Bom — vale a pena',
        4: 'Muito bom — recomendo',
        5: 'Excelente — obra-prima!'
    };

    // Hover: pinta as estrelas enquanto o mouse passa
    estrelas.forEach(function (estrela) {
        estrela.addEventListener('mouseenter', function () {
            const valor = parseInt(estrela.dataset.valor);
            pintarEstrelas(valor, true);
            feedback.textContent = mensagens[valor];
        });

        estrela.addEventListener('click', function () {
            notaSelecionada = parseInt(estrela.dataset.valor);
            inputNota.value = notaSelecionada;
            pintarEstrelas(notaSelecionada, false);
            feedback.textContent = mensagens[notaSelecionada];
            feedback.classList.add('selecionado');

            // Habilita o botão enviar
            if (btnEnviar) {
                btnEnviar.disabled = false;
            }
        });
    });

    // Ao sair do container, volta para a nota selecionada
    container.addEventListener('mouseleave', function () {
        pintarEstrelas(notaSelecionada, false);
        if (notaSelecionada > 0) {
            feedback.textContent = mensagens[notaSelecionada];
        } else {
            feedback.textContent = 'Selecione uma nota';
        }
    });


    function pintarEstrelas(valor, hover) {
        estrelas.forEach(function (e) {
            const v = parseInt(e.dataset.valor);
            const icone = e.querySelector('i');

            if (v <= valor) {
                // Preenchida
                icone.classList.remove('ph-star');
                icone.classList.add('ph-fill', 'ph-star');
                e.classList.add('ativa');
                if (hover) e.classList.add('hover');
            } else {
                // Vazia
                icone.classList.remove('ph-fill');
                icone.classList.add('ph');
                e.classList.remove('ativa', 'hover');
            }
        });
    }
});
