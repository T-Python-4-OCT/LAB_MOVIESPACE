(() => {
  const t = window.MovieSpaceI18n.t;
  const dialog = document.querySelector('[data-quick-dialog]');
  if (!dialog?.showModal) return;
  const loading = dialog.querySelector('[data-quick-loading]');
  const content = dialog.querySelector('[data-quick-content]');
  let request;
  let opener;
  const field = name => dialog.querySelector(`[data-quick-${name}]`);
  const setImage = (element, url, alt = '') => {
    element.hidden = !url;
    if (url) element.src = url; else element.removeAttribute('src');
    element.alt = alt;
  };
  document.querySelectorAll('[data-quick-open]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', async () => {
      request?.abort();
      const controller = new AbortController();
      request = controller;
      opener = button;
      content.hidden = true;
      loading.hidden = false;
      loading.textContent = t('Setting the scene...');
      dialog.querySelector('#quick-title').textContent = t('Movie preview');
      field('note').textContent = '';
      setImage(field('backdrop'), '');
      dialog.showModal();
      document.body.classList.add('quick-look-open');
      try {
        const response = await fetch(button.dataset.quickOpen, {signal: controller.signal, headers: {'Accept': 'application/json'}});
        if (!response.ok) throw new Error('Preview unavailable');
        const movie = await response.json();
        if (controller.signal.aborted || !dialog.open) return;
        dialog.querySelector('#quick-title').textContent = movie.title;
        field('original').textContent = movie.original_title || '';
        field('original').hidden = document.documentElement.lang !== 'ar' || movie.original_title === movie.title;
        field('meta').textContent = [movie.year, movie.category, movie.age, movie.runtime].filter(Boolean).join(' · ');
        field('rating').hidden = !movie.rating;
        field('rating').textContent = movie.rating ? `★ ${movie.rating} / 10 · IMDb` : '';
        field('description').textContent = movie.description;
        setImage(field('poster'), movie.poster, t('{title} poster', {title: movie.title}));
        setImage(field('backdrop'), movie.backdrop || movie.poster);
        field('details').href = movie.url;
        field('trailer').hidden = !movie.trailer;
        if (movie.trailer) field('trailer').href = movie.trailer;
        else field('trailer').removeAttribute('href');
        const save = dialog.querySelector('[data-watch-toggle]');
        save.dataset.watchToggle = movie.id;
        save.dataset.watchTitle = movie.title;
        document.dispatchEvent(new Event('moviespace:watch-refresh'));
        loading.hidden = true;
        content.hidden = false;
      } catch (error) {
        if (error.name !== 'AbortError' && dialog.open) loading.textContent = t('Could not load this preview. Close this window and open the film from its poster.');
      }
    });
  });
  field('close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => {
    request?.abort();
    document.body.classList.remove('quick-look-open');
    if (opener?.isConnected && !opener.closest('[hidden]')) opener.focus({preventScroll: true});
    else document.querySelector('.page-heading a')?.focus({preventScroll: true});
  });
})();
