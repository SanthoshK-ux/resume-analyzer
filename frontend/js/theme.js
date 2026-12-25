const THEME_STORAGE_KEY = 'resumeAnalyzerTheme';

function applyTheme(theme, persist = false) {
  document.documentElement.dataset.theme = theme;
  if (persist) localStorage.setItem(THEME_STORAGE_KEY, theme);

  const nextTheme = theme === 'dark' ? 'light' : 'dark';
  document.querySelectorAll('[data-theme-toggle]').forEach(button => {
    button.setAttribute('aria-label', `Switch to ${nextTheme} theme`);
    button.setAttribute('aria-pressed', String(theme === 'dark'));
    button.innerHTML = `<i class="fas fa-${theme === 'dark' ? 'sun' : 'moon'}" aria-hidden="true"></i><span>${nextTheme === 'dark' ? 'Dark' : 'Light'} theme</span>`;
  });
}

const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
applyTheme(savedTheme === 'dark' ? 'dark' : 'light');

document.addEventListener('click', event => {
  const button = event.target instanceof Element
    ? event.target.closest('[data-theme-toggle]')
    : null;
  if (!button) return;

  const nextTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(nextTheme, true);
  document.dispatchEvent(new CustomEvent('resume-theme-change', { detail: { theme: nextTheme } }));
});

document.addEventListener('DOMContentLoaded', () => {
  applyTheme(document.documentElement.dataset.theme);
});
