function aplicarTema(tema) {
    document.documentElement.setAttribute('data-theme', tema);
    localStorage.setItem('decluter-tema', tema);
}

function alternarTema() {
    const atual = document.documentElement.getAttribute('data-theme');
    aplicarTema(atual === 'dark' ? 'light' : 'dark');
}

// Ao carregar a página, aplica o tema salvo (ou 'light' se for a primeira vez)
const temaSalvo = localStorage.getItem('decluter-tema') || 'light';
aplicarTema(temaSalvo);

const menuLateral = document.querySelector('.sidebar');
const botaoMenu = document.querySelector('.sidebar-toggle');
const fundoMenu = document.querySelector('.sidebar-backdrop');

if (menuLateral && botaoMenu && fundoMenu) {
    function fecharMenu() {
        menuLateral.classList.remove('is-open');
        botaoMenu.setAttribute('aria-expanded', 'false');
        botaoMenu.setAttribute('aria-label', 'Abrir menu');
    }

    function alternarMenu() {
        const aberto = menuLateral.classList.toggle('is-open');
        botaoMenu.setAttribute('aria-expanded', String(aberto));
        botaoMenu.setAttribute('aria-label', aberto ? 'Fechar menu' : 'Abrir menu');
        if (aberto) {
            menuLateral.querySelector('a')?.focus();
        }
    }

    botaoMenu.addEventListener('click', alternarMenu);
    fundoMenu.addEventListener('click', () => {
        fecharMenu();
        botaoMenu.focus();
    });

    menuLateral.addEventListener('click', (evento) => {
        if (evento.target.closest('a')) {
            fecharMenu();
        }
    });

    document.addEventListener('keydown', (evento) => {
        if (evento.key === 'Escape' && menuLateral.classList.contains('is-open')) {
            fecharMenu();
            botaoMenu.focus();
        }
    });

    window.matchMedia('(min-width: 769px)').addEventListener('change', fecharMenu);
}