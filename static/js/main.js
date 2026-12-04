document.addEventListener('DOMContentLoaded', function () {
    const html = document.documentElement;
    const themeToggle = document.getElementById('theme-toggle');
    const lightIcon = document.getElementById('theme-toggle-light');
    const darkIcon = document.getElementById('theme-toggle-dark');

    function atualizarTema() {
        if (!lightIcon || !darkIcon) return;

        lightIcon.classList.toggle('hidden', !html.classList.contains('dark'));
        darkIcon.classList.toggle('hidden', html.classList.contains('dark'));
    }

    if (localStorage.getItem('theme') === 'dark') {
        html.classList.add('dark');
    } else {
        html.classList.remove('dark');
    }

    atualizarTema();

    if (themeToggle) {
        themeToggle.addEventListener('click', function () {
            html.classList.toggle('dark');
            localStorage.setItem(
                'theme',
                html.classList.contains('dark') ? 'dark' : 'light'
            );
            atualizarTema();
        });
    }

    document.querySelectorAll('[data-id]').forEach(card => {
        if (card.id === 'adicionar-carrinho') return;

        card.addEventListener('click', () => {
            const id = card.getAttribute('data-id');
            if (id) window.location.href = '/livro/' + id;
        });
    });

    function obterCarrinho() {
        return JSON.parse(localStorage.getItem('carrinho') || '[]');
    }

    function atualizarContador() {
        const contador = document.getElementById('contador-carrinho');
        if (!contador) return;

        const quantidade = obterCarrinho().reduce(
            (soma, item) => soma + Number(item.quantidade),
            0
        );

        contador.textContent = quantidade;
    }

    const botaoAdicionar = document.getElementById('adicionar-carrinho');

    if (botaoAdicionar) {
        botaoAdicionar.addEventListener('click', function () {
            const id = this.dataset.id;
            const titulo = this.dataset.titulo;
            const preco = Number(this.dataset.preco);

            if (!id || !titulo || !Number.isFinite(preco)) {
                alert('Não foi possível adicionar este livro.');
                return;
            }

            const carrinho = obterCarrinho();
            const existente = carrinho.find(item => String(item.id) === String(id));

            if (existente) {
                existente.quantidade++;
            } else {
                carrinho.push({
                    id,
                    titulo,
                    preco,
                    quantidade: 1
                });
            }

            localStorage.setItem('carrinho', JSON.stringify(carrinho));
            atualizarContador();

            const mensagem = document.getElementById('mensagem-carrinho');
            if (mensagem) {
                mensagem.textContent = 'Livro adicionado ao carrinho com sucesso!';
            }
        });
    }

    window.addEventListener('carrinho-atualizado', atualizarContador);
    atualizarContador();
});