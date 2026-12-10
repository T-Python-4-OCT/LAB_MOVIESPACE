(() => {
  const intro = document.querySelector('[data-intro]');
  const key = 'moviespace.intro.seen.brand-v2';
  if (!intro?.showModal || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  try {
    if (sessionStorage.getItem(key)) return;
  } catch (_) { /* Browsing still works when storage is unavailable. */ }

  let closeTimer;
  let closing = false;
  function finish() {
    if (closing || !intro.open) return;
    closing = true;
    intro.classList.add('is-leaving');
    closeTimer = window.setTimeout(() => intro.close(), 350);
  }
  intro.addEventListener('close', () => {
    window.clearTimeout(holdTimer);
    window.clearTimeout(closeTimer);
    document.body.classList.remove('intro-open');
    try { sessionStorage.setItem(key, '1'); } catch (_) { /* Optional storage. */ }
    document.dispatchEvent(new Event('moviespace:intro-end'));
  }, { once: true });
  intro.querySelector('[data-intro-skip]').addEventListener('click', finish);
  intro.showModal();
  document.body.classList.add('intro-open');
  const holdTimer = window.setTimeout(finish, 1650);
})();
