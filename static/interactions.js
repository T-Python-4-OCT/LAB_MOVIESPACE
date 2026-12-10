/* Small progressive enhancements; ordinary links still work without JavaScript. */
(() => {
  const t = window.MovieSpaceI18n.t;
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const activeAnimations = new Set();

  if ('IntersectionObserver' in window) {
    const cards = [...document.querySelectorAll('.movie-card, .actor-card, .review-card')];
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry, index) => {
        if (!entry.isIntersecting) return;
        observer.unobserve(entry.target);
        if (motion.matches || !entry.target.animate) return;
        const animation = entry.target.animate(
          [{opacity: 0, transform: 'translateY(16px)'}, {opacity: 1, transform: 'translateY(0)'}],
          {duration: 420, delay: Math.min(index * 40, 200), easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'backwards'}
        );
        activeAnimations.add(animation);
        animation.onfinish = () => activeAnimations.delete(animation);
      });
    }, {threshold: 0.08});
    cards.forEach(card => observer.observe(card));
  }

  motion.addEventListener('change', () => {
    if (motion.matches) {
      activeAnimations.forEach(animation => animation.cancel());
      activeAnimations.clear();
    }
  });

  const topButton = document.querySelector('[data-back-to-top]');
  if (topButton) {
    let scrollFrame;
    const updateTopButton = () => {
      topButton.hidden = window.scrollY < 500;
      scrollFrame = null;
    };
    window.addEventListener('scroll', () => {
      if (!scrollFrame) scrollFrame = window.requestAnimationFrame(updateTopButton);
    }, {passive: true});
    topButton.addEventListener('click', () => {
      window.scrollTo({top: 0, behavior: motion.matches ? 'instant' : 'smooth'});
      document.querySelector('header a')?.focus({preventScroll: true});
    });
    updateTopButton();
  }

  const gallery = document.querySelector('[data-movie-gallery]');
  const dialog = document.querySelector('[data-lightbox]');
  if (!gallery || !dialog || typeof dialog.showModal !== 'function') return;
  const photos = [...gallery.querySelectorAll('a')].filter(link => link.querySelector('img'));
  if (!photos.length) return;

  const image = dialog.querySelector('[data-lightbox-image]');
  const title = dialog.querySelector('#lightbox-title');
  const counter = dialog.querySelector('[data-lightbox-counter]');
  const loading = dialog.querySelector('[data-lightbox-loading]');
  const original = dialog.querySelector('[data-lightbox-original]');
  const previous = dialog.querySelector('[data-lightbox-previous]');
  const next = dialog.querySelector('[data-lightbox-next]');
  const stage = dialog.querySelector('[data-lightbox-stage]');
  let current = 0;
  let opener;
  let touchStart;

  function showPhoto(index) {
    current = (index + photos.length) % photos.length;
    const photo = photos[current];
    const thumbnail = photo.querySelector('img');
    loading.hidden = false;
    loading.textContent = t('Loading image...');
    stage.classList.add('is-loading');
    title.textContent = gallery.dataset.galleryTitle;
    counter.textContent = `${current + 1} / ${photos.length}`;
    image.alt = thumbnail.alt;
    original.href = photo.href;
    image.src = photo.href;
    previous.disabled = next.disabled = photos.length < 2;
  }

  image.addEventListener('load', () => {
    loading.hidden = true;
    stage.classList.remove('is-loading');
  });
  image.addEventListener('error', () => {
    loading.hidden = false;
    loading.textContent = t('This image could not load. Try Open original below.');
    stage.classList.add('is-loading');
  });
  photos.forEach((photo, index) => {
    photo.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button > 0) return;
      event.preventDefault();
      opener = photo;
      showPhoto(index);
      dialog.showModal();
      document.body.classList.add('lightbox-open');
    });
  });
  previous.addEventListener('click', () => showPhoto(current - 1));
  next.addEventListener('click', () => showPhoto(current + 1));
  dialog.querySelector('[data-lightbox-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      const direction = event.key === 'ArrowRight' ? 1 : -1;
      showPhoto(current + (document.documentElement.dir === 'rtl' ? -direction : direction));
    }
  });
  dialog.addEventListener('close', () => {
    document.body.classList.remove('lightbox-open');
    image.removeAttribute('src');
    opener?.focus({preventScroll: true});
  });
  image.addEventListener('touchstart', (event) => {
    touchStart = event.touches[0]?.clientX;
  }, {passive: true});
  image.addEventListener('touchend', (event) => {
    const end = event.changedTouches[0]?.clientX;
    if (touchStart !== undefined && end !== undefined && Math.abs(end - touchStart) > 60) {
      const direction = end < touchStart ? 1 : -1;
      showPhoto(current + (document.documentElement.dir === 'rtl' ? -direction : direction));
    }
    touchStart = undefined;
  }, {passive: true});
})();
