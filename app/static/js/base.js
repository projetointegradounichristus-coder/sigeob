

document.addEventListener('DOMContentLoaded', function () {

    // ===== Menu mobile =====
    const botaoMenu = document.querySelector('.menu-mobile-btn');
    const navegacao = document.querySelector('.navegacao');

    if (botaoMenu && navegacao) {
        botaoMenu.addEventListener('click', function () {
            navegacao.classList.toggle('ativa');
        });
    }

    // ===== Dropdown do perfil =====
    const perfilMenu = document.querySelector('.perfil-menu');
    const perfilBotao = document.querySelector('.perfil-botao');

    if (perfilMenu && perfilBotao) {
        // Abre/fecha ao clicar no botão
        perfilBotao.addEventListener('click', function (evento) {
            evento.stopPropagation();
            perfilMenu.classList.toggle('aberto');
        });

        // Fecha ao clicar fora
        document.addEventListener('click', function (evento) {
            if (!perfilMenu.contains(evento.target)) {
                perfilMenu.classList.remove('aberto');
            }
        });
    }

    // ===== Botão "olho" para mostrar/esconder senha =====
    const botoesOlho = document.querySelectorAll('.campo-olho');
    botoesOlho.forEach(function (botao) {
        botao.addEventListener('click', function () {
            const idAlvo = botao.getAttribute('data-alvo');
            const campo = document.getElementById(idAlvo);
            if (!campo) return;

            const icone = botao.querySelector('i');

            if (campo.type === 'password') {
                campo.type = 'text';
                icone.classList.remove('ph-eye');
                icone.classList.add('ph-eye-slash');
            } else {
                campo.type = 'password';
                icone.classList.remove('ph-eye-slash');
                icone.classList.add('ph-eye');
            }
        });
    });

    // ===== Fechar alertas =====
    // Botão de fechar manual
    const botoesFechar = document.querySelectorAll('.alerta-fechar');
    botoesFechar.forEach(function (botao) {
        botao.addEventListener('click', function () {
            const alerta = botao.closest('.alerta');
            fecharAlerta(alerta);
        });
    });

    // Fechamento automático depois de 6 segundos
    const alertas = document.querySelectorAll('.alerta');
    alertas.forEach(function (alerta) {
        setTimeout(function () {
            fecharAlerta(alerta);
        }, 6000);
    });

    function fecharAlerta(alerta) {
        if (!alerta) return;
        alerta.style.transition = 'opacity 300ms ease, transform 300ms ease';
        alerta.style.opacity = '0';
        alerta.style.transform = 'translateY(-10px)';
        setTimeout(function () {
            alerta.remove();
        }, 300);
    }

});
