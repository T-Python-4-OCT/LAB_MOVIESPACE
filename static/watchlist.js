(() => {
  const t = window.MovieSpaceI18n.t;
  const key = 'moviespace.watchlist.v1';
  const account = document.body.dataset.watchAccount === 'true';
  const api = document.body.dataset.watchApi;
  const buttons = [...document.querySelectorAll('[data-watch-toggle]')];
  const page = document.querySelector('[data-watchlist-page]');
  const feedback = document.querySelector('[data-watch-feedback]');
  let saved = new Set();
  let feedbackTimer;
  let ready = !account;
  let busy = false;

  async function sync(payload) {
    const options = {credentials: 'same-origin', cache: 'no-store'};
    if (payload) {
      options.method = 'POST';
      options.headers = {'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value};
      options.body = JSON.stringify(payload);
    }
    const response = await fetch(api, options);
    if (!response.ok || response.redirected) throw new Error('Bookmark request failed');
    const result = await response.json();
    if (!Array.isArray(result.saved)) throw new Error('Invalid bookmarks');
    saved = new Set(result.saved);
  }

  function read() {
    const value = JSON.parse(localStorage.getItem(key) || '[]');
    return new Set(Array.isArray(value) ? value.filter(id => typeof id === 'string' && /^\d+$/.test(id)) : []);
  }
  function announce(message) {
    if (!feedback) return;
    window.clearTimeout(feedbackTimer);
    feedback.textContent = message;
    const quickNote = document.querySelector('[data-quick-note]');
    if (quickNote) quickNote.textContent = message;
    feedback.hidden = false;
    feedbackTimer = window.setTimeout(() => { feedback.hidden = true; }, 3500);
  }
  function render() {
    buttons.forEach(button => {
      button.disabled = !ready || busy;
      if (!button.dataset.watchToggle) { button.hidden = true; return; }
      const active = saved.has(button.dataset.watchToggle);
      button.hidden = false;
      button.setAttribute('aria-pressed', String(active));
      button.setAttribute('aria-label', t(active ? 'Remove {title} from watch later' : 'Save {title} to watch later', {title: button.dataset.watchTitle}));
      button.querySelector('[data-watch-label]').textContent = t(active ? 'Saved' : 'Watch later');
    });
    document.querySelectorAll('[data-watch-count]').forEach(count => {
      count.textContent = saved.size;
      count.hidden = !saved.size;
    });
    if (!page) return;
    let visible = 0;
    page.querySelectorAll('[data-saved-movie]').forEach(card => {
      card.hidden = !saved.has(card.dataset.savedMovie);
      if (!card.hidden) visible++;
    });
    page.querySelector('[data-watch-grid]').hidden = !visible;
    page.querySelector('[data-watch-empty]').hidden = !!visible;
    page.querySelector('[data-watch-summary]').textContent = visible ? t(visible === 1 ? '{count} film saved for another evening' : '{count} films saved for another evening', {count: visible}) : '';
  }
  if (!account) {
    try { saved = read(); } catch (_) { /* Keep browser bookmarks available to guests. */ }
  }
  buttons.forEach(button => button.addEventListener('click', async () => {
    if (!ready || busy) return;
    const id = button.dataset.watchToggle;
    const next = new Set(saved);
    if (next.has(id)) next.delete(id); else next.add(id);
    try {
      if (account) {
        busy = true;
        render();
        await sync({movie_id: Number(id), saved: next.has(id)});
      } else {
        localStorage.setItem(key, JSON.stringify([...next]));
        saved = next;
      }
    } catch (_) {
      announce(t(account ? 'Could not update your saved films. Please refresh and try again.' : 'Your browser could not save this film. Please allow site storage and try again.'));
      return;
    } finally {
      busy = false;
      render();
    }
    const removing = !saved.has(id);
    render();
    if (page && removing && !button.closest('dialog')) document.querySelector('.page-heading a')?.focus({preventScroll: true});
    announce(t(removing ? '{title} removed from watch later.' : '{title} added to watch later.', {title: button.dataset.watchTitle}));
  }));
  window.addEventListener('storage', event => {
    if (account) return;
    if (event.key !== key && event.key !== null) return;
    try { saved = read(); render(); } catch (_) { /* Keep the last readable list. */ }
  });
  render();
  if (account) sync().then(() => { ready = true; render(); }).catch(() => {
    announce(t('Could not load your saved films. Please refresh and try again.'));
  });
  document.addEventListener('moviespace:watch-refresh', render);
})();
