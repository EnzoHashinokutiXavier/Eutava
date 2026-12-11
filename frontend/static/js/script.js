const botaoTema = document.getElementById('btn-tema');

function aplicarTema(tema) {
    document.documentElement.setAttribute('data-bs-theme', tema);
    localStorage.setItem('tema', tema);

    // Swap the icon: moon in light mode, sun in dark mode
    if (botaoTema) {
        botaoTema.innerHTML = tema === 'dark'
        ? '<i class="bi bi-sun-fill"></i> <span>Light mode</span>'
        : '<i class="bi bi-moon-fill"></i> <span>Dark mode</span>';
    }
}

if (botaoTema) {
    // Show the correct icon when the page loads
    aplicarTema(document.documentElement.getAttribute('data-bs-theme'));

    botaoTema.addEventListener('click', () => {
        const temaAtual = document.documentElement.getAttribute('data-bs-theme');
        aplicarTema(temaAtual === 'dark' ? 'light' : 'dark');
    });
}


