

document.addEventListener('DOMContentLoaded', function () {

    const app = document.querySelector('.leitor-app');
    if (!app) return;

    // ===== Configurações iniciais =====
    const livroId = app.dataset.livroId;
    const pdfUrl = app.dataset.pdfUrl;
    const paginaInicial = parseInt(app.dataset.paginaInicial) || 1;

    // Estado do leitor
    let pdfDoc = null;
    let paginaAtual = paginaInicial;
    let totalPaginas = 0;
    let escala = 1.5;  // zoom inicial
    let renderizando = false;
    let proximaPagina = null;  // fila para não renderizar 2 páginas ao mesmo tempo

    // Elementos do DOM
    const canvas = document.getElementById('pdf-canvas');
    const ctx = canvas.getContext('2d');
    const loading = document.getElementById('leitor-loading');
    const canvasWrap = document.getElementById('canvas-wrap');
    const erro = document.getElementById('leitor-erro');
    const inputPagina = document.getElementById('pagina-atual-input');
    const spanTotal = document.getElementById('total-paginas');
    const spanZoom = document.getElementById('zoom-valor');
    const barraProgresso = document.getElementById('progresso-barra');
    const indicadorSave = document.getElementById('indicador-save');

    // ===== Carregamento do PDF =====
    pdfjsLib.getDocument(pdfUrl).promise
        .then(function (pdf) {
            pdfDoc = pdf;
            totalPaginas = pdf.numPages;
            spanTotal.textContent = totalPaginas;
            inputPagina.max = totalPaginas;

            // Esconde loading, mostra canvas
            loading.style.display = 'none';
            canvasWrap.style.display = 'flex';

            // Garante que a página inicial é válida
            if (paginaAtual > totalPaginas) paginaAtual = totalPaginas;
            if (paginaAtual < 1) paginaAtual = 1;

            // Renderiza a página salva
            renderizarPagina(paginaAtual);

            // Envia o total de páginas para o servidor (primeira vez)
            salvarProgresso(paginaAtual, totalPaginas);
        })
        .catch(function (err) {
            console.error('Erro ao carregar PDF:', err);
            loading.style.display = 'none';
            erro.style.display = 'flex';
            document.getElementById('leitor-erro-msg').textContent =
                'Não foi possível carregar o arquivo. Verifique se o PDF está disponível.';
        });


    // ===== Função principal: renderizar uma página =====
    function renderizarPagina(num) {
        if (renderizando) {
            // Se já está renderizando, guarda para executar depois
            proximaPagina = num;
            return;
        }

        renderizando = true;

        pdfDoc.getPage(num).then(function (page) {
            const viewport = page.getViewport({ scale: escala });

            // Ajusta o canvas
            canvas.width = viewport.width;
            canvas.height = viewport.height;

            const tarefa = page.render({
                canvasContext: ctx,
                viewport: viewport
            });

            tarefa.promise.then(function () {
                renderizando = false;

                // Se pediram outra página durante a renderização, renderiza agora
                if (proximaPagina !== null) {
                    const pendente = proximaPagina;
                    proximaPagina = null;
                    renderizarPagina(pendente);
                }
            });
        });

        // Atualiza UI
        paginaAtual = num;
        inputPagina.value = num;
        atualizarBarraProgresso();
    }


    // ===== Navegação =====
    function irParaPagina(num) {
        if (num < 1) num = 1;
        if (num > totalPaginas) num = totalPaginas;
        if (num === paginaAtual) return;

        renderizarPagina(num);
        salvarProgresso(num, totalPaginas);
    }

    document.getElementById('btn-anterior').addEventListener('click', function () {
        irParaPagina(paginaAtual - 1);
    });

    document.getElementById('btn-proxima').addEventListener('click', function () {
        irParaPagina(paginaAtual + 1);
    });

    // Input de página direta
    inputPagina.addEventListener('change', function () {
        const num = parseInt(inputPagina.value);
        if (!isNaN(num)) {
            irParaPagina(num);
        }
    });

    // Atalhos de teclado (setas e Page Up/Down)
    document.addEventListener('keydown', function (e) {
        // Ignora se estiver digitando em algum campo
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

        if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
            e.preventDefault();
            irParaPagina(paginaAtual - 1);
        } else if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {
            e.preventDefault();
            irParaPagina(paginaAtual + 1);
        }
    });


    // ===== Zoom =====
    document.getElementById('btn-aumentar').addEventListener('click', function () {
        if (escala < 3.0) {
            escala += 0.25;
            atualizarZoom();
        }
    });

    document.getElementById('btn-diminuir').addEventListener('click', function () {
        if (escala > 0.5) {
            escala -= 0.25;
            atualizarZoom();
        }
    });

    function atualizarZoom() {
        spanZoom.textContent = Math.round(escala * 100 / 1.5) + '%';
        renderizarPagina(paginaAtual);
    }


    // ===== Barra de progresso visual =====
    function atualizarBarraProgresso() {
        if (totalPaginas === 0) return;
        const percentual = (paginaAtual / totalPaginas) * 100;
        barraProgresso.style.width = percentual + '%';
    }


    // ===== Salvamento automático de progresso (RN002) =====
    let timeoutSave = null;

    function salvarProgresso(pagina, total) {
        // Debounce: espera 1 segundo sem mudança antes de salvar
        // (evita disparar salvamento a cada clique rápido em "próxima página")
        clearTimeout(timeoutSave);

        timeoutSave = setTimeout(function () {
            fetch('/leitura/' + livroId + '/progresso', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({
                    pagina: pagina,
                    total: total
                })
            })
            .then(function (resp) { return resp.json(); })
            .then(function (dados) {
                if (dados.sucesso) {
                    mostrarIndicadorSave();
                }
            })
            .catch(function (err) {
                console.error('Erro ao salvar progresso:', err);
            });
        }, 1000);
    }

    function mostrarIndicadorSave() {
        indicadorSave.classList.add('visivel');
        setTimeout(function () {
            indicadorSave.classList.remove('visivel');
        }, 2000);
    }


    // ===== Proteção contra cópia (RN003) =====
    // Desabilita seleção de texto no canvas
    canvas.style.userSelect = 'none';
    canvas.style.webkitUserSelect = 'none';
    canvas.style.mozUserSelect = 'none';

    // Desabilita clique direito (menu de contexto)
    canvas.addEventListener('contextmenu', function (e) {
        e.preventDefault();
        return false;
    });

    canvasWrap.addEventListener('contextmenu', function (e) {
        e.preventDefault();
        return false;
    });

    // Desabilita atalhos de teclado comuns para copiar/imprimir/salvar
    document.addEventListener('keydown', function (e) {
        // Só bloqueia se estamos realmente no leitor (não em inputs)
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

        // Ctrl+P (imprimir)
        if (e.ctrlKey && e.key === 'p') {
            e.preventDefault();
            alert('A impressão não é permitida para proteger direitos autorais.');
            return false;
        }

        // Ctrl+S (salvar)
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault();
            return false;
        }

        // Ctrl+A (selecionar tudo)
        if (e.ctrlKey && e.key === 'a') {
            e.preventDefault();
            return false;
        }

        // Ctrl+C (copiar) — dentro do canvas não há o que copiar,
        // mas bloqueamos por garantia
        if (e.ctrlKey && e.key === 'c') {
            e.preventDefault();
            return false;
        }

        // PrintScreen (não é 100% bloqueável, mas tentamos)
        if (e.key === 'PrintScreen') {
            e.preventDefault();
            return false;
        }
    });

    // Bloqueia arrastar a imagem do canvas
    canvas.addEventListener('dragstart', function (e) {
        e.preventDefault();
        return false;
    });

});
