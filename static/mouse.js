/* Subtle card lighting, limited to a mouse and full-motion preferences. */
(() => {
  const pointer = window.matchMedia('(hover: hover) and (pointer: fine)');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const surfaces = [...document.querySelectorAll('.movie-card .poster, .actor-card')];
  const resets = [];

  surfaces.forEach(surface => {
    let frame = null;
    let point;
    const reset = () => {
      if (frame !== null) window.cancelAnimationFrame(frame);
      frame = null;
      surface.classList.remove('mouse-active');
      ['--mouse-x', '--mouse-y', '--tilt-x', '--tilt-y'].forEach(name => surface.style.removeProperty(name));
    };
    resets.push(reset);
    surface.classList.add('mouse-surface');
    surface.addEventListener('pointermove', event => {
      if (!pointer.matches || motion.matches || event.pointerType !== 'mouse') return;
      point = {x: event.clientX, y: event.clientY};
      if (frame !== null) return;
      frame = window.requestAnimationFrame(() => {
        frame = null;
        const bounds = surface.getBoundingClientRect();
        if (!bounds.width || !bounds.height) return;
        const x = Math.max(0, Math.min(1, (point.x - bounds.left) / bounds.width));
        const y = Math.max(0, Math.min(1, (point.y - bounds.top) / bounds.height));
        surface.style.setProperty('--mouse-x', `${x * 100}%`);
        surface.style.setProperty('--mouse-y', `${y * 100}%`);
        surface.style.setProperty('--tilt-x', `${(0.5 - y) * 3}deg`);
        surface.style.setProperty('--tilt-y', `${(x - 0.5) * 3}deg`);
        surface.classList.add('mouse-active');
      });
    }, {passive: true});
    surface.addEventListener('pointerleave', reset);
    surface.addEventListener('pointercancel', reset);
  });
  const resetAll = () => resets.forEach(reset => reset());
  pointer.addEventListener('change', resetAll);
  motion.addEventListener('change', resetAll);
  window.addEventListener('blur', resetAll);
  document.addEventListener('visibilitychange', resetAll);
})();
