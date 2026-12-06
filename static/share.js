/* Share only the movie's canonical detail URL, without filters or fragments. */
(() => {
  const t = window.MovieSpaceI18n.t;
  const button = document.querySelector('[data-share-movie]');
  if (!button) return;

  const status = document.querySelector('[data-share-status]');
  const manual = document.querySelector('[data-share-manual]');
  const input = document.querySelector('[data-share-url]');
  const localNote = document.querySelector('[data-local-share-note]');
  const url = new URL(button.dataset.sharePath, window.location.origin).href;
  const title = `${button.dataset.shareTitle} | MovieSpace`;
  const localHosts = new Set(['localhost', '127.0.0.1', '[::1]', '::1']);

  if (localNote && localHosts.has(window.location.hostname)) {
    localNote.hidden = false;
  }

  async function copyLink() {
    if (navigator.clipboard?.writeText) {
      try {
        await navigator.clipboard.writeText(url);
        manual.hidden = true;
        status.textContent = t('Movie link copied!');
        return;
      } catch {
        // Clipboard permission can be unavailable; keep a selectable link.
      }
    }
    manual.hidden = false;
    input.value = url;
    input.focus();
    input.select();
    status.textContent = t('Select and copy the movie link below.');
  }

  button.addEventListener('click', async () => {
    button.disabled = true;
    status.textContent = '';
    try {
      if (typeof navigator.share === 'function') {
        try {
          await navigator.share({ title, text: t('Take a look at {title}.', {title: button.dataset.shareTitle}), url });
          status.textContent = t('Sharing completed.');
          return;
        } catch (error) {
          if (error.name === 'AbortError') return;
          // Fall back to copying if the browser cannot open native sharing.
        }
      }
      await copyLink();
    } finally {
      button.disabled = false;
    }
  });
})();
