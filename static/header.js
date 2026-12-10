(() => {
  if (!document.body.classList.contains('cinematic-home')) return;
  const header = document.querySelector('.site-header');
  if (!header) return;
  let frame = null;
  function update() {
    header.classList.toggle('is-scrolled', window.scrollY > 64);
    frame = null;
  }
  window.addEventListener('scroll', () => {
    if (frame === null) frame = window.requestAnimationFrame(update);
  }, {passive: true});
  window.addEventListener('pageshow', update);
  update();
})();
