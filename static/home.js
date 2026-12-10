(() => {
  const t = window.MovieSpaceI18n.t;
  const hero = document.querySelector('[data-carousel]');
  if (!hero) return;
  const slides = [...hero.querySelectorAll('[data-slide]')];
  const position = hero.querySelector('[data-carousel-current]');
  const progress = hero.querySelector('[data-carousel-progress]');
  const toggle = hero.querySelector('[data-pause]');
  if (slides.length < 2 || !toggle) return;
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let current = 0;
  let paused = motion.matches;
  let hovering = false;
  let focused = false;
  let timer;
  let introActive = Boolean(document.querySelector('[data-intro]')?.open);
  // Hold the still image while the muted trailer warms up behind it.
  const imageHoldMs = 3000;
  const previewDurationMs = 18000;
  const stillSlideDurationMs = 6500;
  let previewTimer;
  let previewReady = false;
  const status = hero.querySelector('[data-carousel-status]');
  const players = new Map();
  let videoAPIRequested = false;

  // Only the active trailer may play; reveal it after the image hold.
  function syncPreview() {
    const active = slides[current];
    players.forEach((player, slide) => {
      if (typeof player.pauseVideo !== 'function') return;
      if (slide !== active || paused || introActive || document.hidden) {
        player.pauseVideo();
      } else {
        player.mute();
        player.playVideo();
      }
      slide.classList.toggle('video-playing', slide === active && previewReady &&
        !paused && !introActive && !document.hidden && player.getPlayerState?.() === window.YT?.PlayerState.PLAYING);
    });
    if (!active.dataset.trailer || paused || introActive || document.hidden) return;
    if (!window.YT?.Player) {
      if (!videoAPIRequested) {
        videoAPIRequested = true;
        const previousReady = window.onYouTubeIframeAPIReady;
        window.onYouTubeIframeAPIReady = () => {
          if (typeof previousReady === 'function') previousReady();
          syncPreview();
        };
        const script = document.createElement('script');
        script.src = 'https://www.youtube.com/iframe_api';
        script.async = true;
        document.head.appendChild(script);
      }
      return;
    }
    if (players.has(active)) return;
    const start = Number(active.dataset.start) || 0;
    const player = new window.YT.Player(active.querySelector('[data-video-player]'), {
      host: 'https://www.youtube-nocookie.com',
      videoId: active.dataset.trailer,
      playerVars: {
        autoplay: 0,
        controls: 0,
        playsinline: 1,
        disablekb: 1,
        start,
        end: start + 18,
        rel: 0,
        fs: 0,
        origin: window.location.origin
      },
      events: {
        onReady(event) {
          const iframe = event.target.getIframe();
          iframe.tabIndex = -1;
          iframe.title = t('{title} muted trailer preview', {title: active.dataset.title});
          iframe.setAttribute('aria-hidden', 'true');
          event.target.mute();
          syncPreview();
        },
        onStateChange(event) {
          active.classList.toggle('video-playing', event.data === window.YT.PlayerState.PLAYING && active === slides[current] && previewReady && !introActive);
          if (event.data === window.YT.PlayerState.ENDED && active === slides[current] && !paused && !introActive) {
            event.target.seekTo(start, true);
            event.target.playVideo();
          }
        },
        onError() {
          active.classList.remove('video-playing');
        }
      }
    });
    players.set(active, player);
  }

  // Hover and keyboard focus hold the current slide for easier browsing.
  function schedule() {
    window.clearTimeout(timer);
    hero.classList.toggle('is-paused', paused || introActive || hovering || focused || document.hidden);
    syncPreview();
    if (!paused && !introActive && !hovering && !focused && !document.hidden) {
      timer = window.setTimeout(() => show(current + 1, false), slides[current].dataset.trailer ? imageHoldMs + previewDurationMs : stillSlideDurationMs);
    }
  }

  function show(index, announce = true) {
    window.clearTimeout(previewTimer);
    previewReady = false;
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      const active = i === current;
      slide.classList.toggle('is-active', active);
      slide.classList.remove('video-playing');
      slide.inert = !active;
      slide.setAttribute('aria-hidden', String(!active));
    });
    if (announce) status.textContent = t('Featured movie: {title}', {title: slides[current].dataset.title});
    position.textContent = String(current + 1).padStart(2, '0');
    progress.style.width = `${(current + 1) / slides.length * 100}%`;
    const player = players.get(slides[current]);
    if (typeof player?.seekTo === 'function') {
      player.pauseVideo();
      player.seekTo(Number(slides[current].dataset.start) || 0, true);
    }
    previewTimer = window.setTimeout(() => {
      previewReady = true;
      syncPreview();
    }, imageHoldMs);
    schedule();
  }

  function updateToggle() {
    toggle.textContent = t(paused ? 'Play slideshow' : 'Pause slideshow');
    toggle.setAttribute('aria-label', toggle.textContent);
    toggle.setAttribute('aria-pressed', String(paused));
    schedule();
  }
  hero.querySelector('[data-previous]').addEventListener('click', () => show(current - 1));
  hero.querySelector('[data-next]').addEventListener('click', () => show(current + 1));
  toggle.addEventListener('click', () => {
    paused = !paused;
    updateToggle();
  });
  hero.addEventListener('mouseenter', () => {
    hovering = true;
    schedule();
  });
  hero.addEventListener('mouseleave', () => {
    hovering = false;
    schedule();
  });
  hero.addEventListener('focusin', () => {
    focused = true;
    schedule();
  });
  hero.addEventListener('focusout', (event) => {
    if (!hero.contains(event.relatedTarget)) {
      focused = false;
      schedule();
    }
  });
  hero.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      const direction = event.key === 'ArrowRight' ? 1 : -1;
      show(current + (document.documentElement.dir === 'rtl' ? -direction : direction));
    }
  });
  document.addEventListener('visibilitychange', schedule);
  document.addEventListener('moviespace:intro-end', () => {
    introActive = false;
    show(current, false);
  });
  motion.addEventListener('change', () => {
    paused = motion.matches;
    updateToggle();
  });
  hero.classList.add('carousel-ready');
  show(0, false);
  updateToggle();
})();
