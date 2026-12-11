const themeButton = document.getElementById('btn-theme');

function applyTheme(theme) {
    document.documentElement.setAttribute('data-bs-theme', theme);
    localStorage.setItem('theme', theme);

    // Swap the icon: moon in light mode, sun in dark mode
    if (themeButton) {
        themeButton.innerHTML = theme === 'dark'
        ? '<i class="bi bi-sun-fill"></i> <span>Light mode</span>'
        : '<i class="bi bi-moon-fill"></i> <span>Dark mode</span>';
    }
}

if (themeButton) {
    // Show the correct icon when the page loads
    applyTheme(document.documentElement.getAttribute('data-bs-theme'));

    themeButton.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-bs-theme');
        applyTheme(currentTheme === 'dark' ? 'light' : 'dark');
    });
}


