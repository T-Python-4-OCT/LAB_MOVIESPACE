(() => {
  const catalog = JSON.parse(document.getElementById('site-translations')?.textContent || '{}');
  window.MovieSpaceI18n = {
    t(message, values = {}) {
      return (catalog[message] ?? message).replace(/\{(\w+)\}/g, (match, key) => String(values[key] ?? match));
    }
  };
})();
