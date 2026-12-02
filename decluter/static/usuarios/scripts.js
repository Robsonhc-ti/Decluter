const tabEntrar = document.getElementById('tab-entrar');
const tabCriar = document.getElementById('tab-criar');
const groupName = document.getElementById('group-name');
const groupConfirmarSenha = document.getElementById('group-confirmar-senha');
const passwordHelp = document.getElementById('password-help');
const submitBtn = document.getElementById('submit-btn');

function mostrarEntrar() {
    tabEntrar.classList.add('active');
    tabCriar.classList.remove('active');
    groupName.classList.add('hidden');
    groupConfirmarSenha.classList.add('hidden');
    passwordHelp.classList.add('hidden');
    submitBtn.textContent = 'Entrar';
    submitBtn.name = 'entrar';
    atualizarModoUrl(null);
}

function mostrarCriarConta() {
    tabCriar.classList.add('active');
    tabEntrar.classList.remove('active');
    groupName.classList.remove('hidden');
    groupConfirmarSenha.classList.remove('hidden');
    passwordHelp.classList.remove('hidden');
    submitBtn.textContent = 'Criar conta';
    submitBtn.name = 'criar_conta';
    atualizarModoUrl('cadastro');
}

function atualizarModoUrl(modo) {
    const parametros = new URLSearchParams(window.location.search);
    if (modo) {
        parametros.set('modo', modo);
    } else {
        parametros.delete('modo');
    }
    const consulta = parametros.toString();
    const url = `${window.location.pathname}${consulta ? `?${consulta}` : ''}${window.location.hash}`;
    window.history.replaceState(null, '', url);
}

tabEntrar.addEventListener('click', mostrarEntrar);
tabCriar.addEventListener('click', mostrarCriarConta);

if (new URLSearchParams(window.location.search).get('modo') === 'cadastro') {
    mostrarCriarConta();
}