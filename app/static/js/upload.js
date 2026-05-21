

document.addEventListener('DOMContentLoaded', function () {

    const camposUpload = document.querySelectorAll('.campo-upload-input');

    camposUpload.forEach(function (input) {
        input.addEventListener('change', function () {
            const wrapper = input.closest('.campo-upload');
            const spanNome = wrapper.querySelector('.campo-upload-nome');
            const spanTexto = wrapper.querySelector('.campo-upload-texto');

            if (input.files && input.files.length > 0) {
                const arquivo = input.files[0];

                // Mostra o nome do arquivo (limitado para não quebrar o layout)
                let nome = arquivo.name;
                if (nome.length > 30) {
                    nome = nome.substring(0, 27) + '...';
                }

                spanNome.textContent = nome;
                spanTexto.textContent = 'Arquivo selecionado';
                wrapper.classList.add('tem-arquivo');

                // Validação de tamanho (50 MB)
                const tamanhoMaxMB = 50;
                const tamanhoMB = arquivo.size / 1024 / 1024;

                if (tamanhoMB > tamanhoMaxMB) {
                    alert('O arquivo é muito grande (' + tamanhoMB.toFixed(1) +
                          ' MB). O tamanho máximo permitido é ' + tamanhoMaxMB + ' MB.');
                    input.value = '';
                    spanNome.textContent = '';
                    spanTexto.textContent = 'Escolher arquivo';
                    wrapper.classList.remove('tem-arquivo');
                }
            } else {
                spanNome.textContent = '';
                wrapper.classList.remove('tem-arquivo');
            }
        });
    });
});
