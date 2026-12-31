(() => {
  const root = document.documentElement;
  const theme = document.querySelector('[data-theme-toggle]');
  const mobile = document.querySelector('[data-menu-toggle]');
  const nav = document.querySelector('#primary-nav');
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  let saved;
  try { saved = localStorage.getItem('nevos-theme'); } catch (_) {}
  const apply = (value) => {
    root.dataset.theme = value;
    if (theme) {
      theme.textContent = value === 'dark' ? '☀' : '☾';
      theme.setAttribute('aria-label', value === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
      theme.title = theme.getAttribute('aria-label');
    }
  };
  apply(saved === 'dark' || saved === 'light' ? saved : media.matches ? 'dark' : 'light');
  theme?.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    apply(next);
    saved = next;
    try { localStorage.setItem('nevos-theme', next); } catch (_) {}
  });
  media.addEventListener('change', e => { if (!saved) apply(e.matches ? 'dark' : 'light'); });
  const closeMenu = () => {
    nav?.classList.remove('open');
    mobile?.setAttribute('aria-expanded', 'false');
    mobile?.setAttribute('aria-label', 'Open menu');
    if (mobile) mobile.textContent = '☰';
  };
  mobile?.addEventListener('click', () => {
    if (nav.classList.contains('open')) { closeMenu(); return; }
    nav.classList.add('open');
    mobile.setAttribute('aria-expanded','true');
    mobile.setAttribute('aria-label','Close menu');
    mobile.textContent = '×';
  });
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav?.classList.contains('open')) { closeMenu(); mobile.focus(); }
  });
  window.matchMedia('(min-width: 951px)').addEventListener('change', e => { if (e.matches) closeMenu(); });
  const toc = document.querySelector('.side-nav');
  if (toc && 'IntersectionObserver' in window) {
    const links = Array.from(toc.querySelectorAll('a[href^="#"]'));
    const sections = links.map(a => document.getElementById(a.hash.slice(1))).filter(Boolean);
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) links.forEach(a => a.classList.toggle('active', a.hash === '#' + entry.target.id));
      });
    }, {rootMargin:'-10% 0px -65% 0px'});
    sections.forEach(section => observer.observe(section));
  }
})();

const menuButton = document.querySelector('[data-menu-toggle]');
const menuPanel = document.querySelector('#primary-nav');
if (menuButton && menuPanel) {
  menuButton.addEventListener('click', () => {
    if (menuPanel.classList.contains('open') && document.activeElement === menuButton) menuPanel.querySelector('a')?.focus();
  });
  const dismissOutside = event => {
    if (menuPanel.classList.contains('open') && !event.target.closest('.site-header')) menuButton.click();
  };
  document.addEventListener('click', dismissOutside);
  document.addEventListener('focusin', dismissOutside);
}
