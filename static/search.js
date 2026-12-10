/* Search suggestions remain optional: the GET form also works without JavaScript. */
(() => {
  const t = window.MovieSpaceI18n.t;
  const form = document.querySelector('[data-search-suggestions]');
  if (!form) return;

  const input = form.querySelector('input[name="q"]');
  const popup = form.querySelector('[data-suggestion-popup]');
  const list = form.querySelector('[data-suggestion-list]');
  const status = form.querySelector('[data-suggestion-status]');
  const count = form.querySelector('[data-suggestion-count]');
  const clear = form.querySelector('[data-search-clear]');
  const allResults = form.querySelector('[data-search-all]');
  const corner = form.closest('.corner-search');
  if (corner) {
    corner.addEventListener('toggle', () => {
      if (corner.open) input.focus();
      else dismiss();
    });
    corner.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        dismiss();
        corner.open = false;
        corner.querySelector('summary').focus();
      }
    });
    corner.addEventListener('focusout', event => {
      if (!corner.contains(event.relatedTarget)) corner.open = false;
    });
  }
  let timer;
  let request;
  let generation = 0;
  let selected = -1;
  let links = [];

  function open() {
    popup.hidden = false;
    input.setAttribute('aria-expanded', 'true');
  }

  function close() {
    popup.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
    selected = -1;
  }

  function dismiss() {
    window.clearTimeout(timer);
    request?.abort();
    generation += 1;
    close();
    form.classList.remove('is-loading');
    input.removeAttribute('aria-busy');
  }

  function select(index) {
    selected = index;
    links.forEach((link, i) => link.setAttribute('aria-selected', String(i === selected)));
    input.setAttribute('aria-activedescendant', links[selected].id);
    links[selected].scrollIntoView({block: 'nearest'});
  }

  function highlight(title, query) {
    const name = document.createElement('strong');
    name.dir = 'auto';
    const needle = query.toLowerCase();
    let cursor = 0;
    let match = title.toLowerCase().indexOf(needle);
    while (match >= 0) {
      name.append(document.createTextNode(title.slice(cursor, match)));
      const mark = document.createElement('mark');
      mark.textContent = title.slice(match, match + query.length);
      name.append(mark);
      cursor = match + query.length;
      match = title.toLowerCase().indexOf(needle, cursor);
    }
    name.append(document.createTextNode(title.slice(cursor)));
    return name;
  }

  function message(title, explanation) {
    list.replaceChildren();
    links = [];
    selected = -1;
    input.removeAttribute('aria-activedescendant');
    const item = document.createElement('li');
    item.className = 'suggestion-empty';
    item.setAttribute('role', 'presentation');
    const heading = document.createElement('strong');
    heading.textContent = title;
    const detail = document.createElement('p');
    detail.textContent = explanation;
    item.append(heading, detail);
    list.append(item);
    status.textContent = `${title} ${explanation}`;
    open();
  }

  function showResults(results, query) {
    list.replaceChildren();
    links = [];
    selected = -1;
    input.removeAttribute('aria-activedescendant');
    count.textContent = t('{count} matches', {count: results.length});
    if (!results.length) {
      message(t('No matches yet.'), t('Try another title or part of an actor name.'));
      return;
    }

    for (const type of ['Movie', 'Actor']) {
      const group = results.filter(result => result.type === type);
      if (!group.length) continue;
      const heading = document.createElement('li');
      heading.className = 'suggestion-group';
      heading.setAttribute('role', 'presentation');
      heading.textContent = `${t(type === 'Movie' ? 'MOVIES' : 'ACTORS')} / ${group.length}`;
      list.append(heading);
      for (const result of group) {
        const item = document.createElement('li');
        item.setAttribute('role', 'presentation');
        const link = document.createElement('a');
        link.href = result.url;
        link.id = `discovery-option-${links.length}`;
        link.className = type === 'Actor' ? 'suggestion-actor' : 'suggestion-movie';
        link.setAttribute('role', 'option');
        link.setAttribute('aria-selected', 'false');
        const thumbnail = document.createElement('span');
        thumbnail.className = 'suggestion-thumbnail';
        if (result.image) {
          const image = document.createElement('img');
          image.src = result.image;
          image.alt = '';
          thumbnail.append(image);
        }
        const caption = document.createElement('span');
        caption.className = 'suggestion-caption';
        const meta = document.createElement('small');
        meta.textContent = type === 'Movie' ?
          [result.year, result.category, result.runtime].filter(Boolean).join(' · ') :
          t(result.movie_count === 1 ? '{count} film in the collection' : '{count} films in the collection', {count: result.movie_count});
        caption.append(highlight(result.title, query), meta);
        if (result.original_title && result.original_title !== result.title) {
          const original = document.createElement('small');
          original.className = 'original-title';
          original.dir = 'ltr';
          original.lang = 'en';
          original.textContent = result.original_title;
          caption.append(original);
        }
        link.append(thumbnail, caption);
        if (result.rating) {
          const score = document.createElement('span');
          score.className = 'suggestion-score';
          score.textContent = `IMDb ${result.rating}/10`;
          link.append(score);
        }
        item.append(link);
        list.append(item);
        links.push(link);
      }
    }
    status.textContent = t('{count} suggestions. Use the arrow keys to choose.', {count: results.length});
    open();
  }

  async function suggest(query, version) {
    request = new AbortController();
    form.classList.add('is-loading');
    input.setAttribute('aria-busy', 'true');
    count.textContent = t('Searching');
    message(t('Finding your next great watch...'), t('Searching movies and actors.'));
    const fullSearch = new URL(form.action, window.location.origin);
    fullSearch.searchParams.set('q', query);
    allResults.href = fullSearch.href;
    try {
      const endpoint = new URL(form.dataset.searchSuggestions, window.location.origin);
      endpoint.searchParams.set('q', query);
      const response = await fetch(endpoint, {signal: request.signal});
      if (!response.ok) throw new Error('Suggestions unavailable');
      const data = await response.json();
      if (version === generation && input.value.trim() === query) {
        showResults(data.results, query);
      }
    } catch (error) {
      if (error.name !== 'AbortError' && version === generation) {
        count.textContent = t('Try again');
        message(t('Suggestions could not load.'), t('Press Search to see the full results.'));
      }
    } finally {
      if (version === generation) {
        form.classList.remove('is-loading');
        input.removeAttribute('aria-busy');
      }
    }
  }

  function queueSuggestions() {
    dismiss();
    const query = input.value.trim();
    clear.hidden = !input.value;
    if (query) {
      const version = generation;
      timer = window.setTimeout(() => suggest(query, version), 180);
    }
  }

  clear.hidden = !input.value;
  clear.addEventListener('click', () => {
    input.value = '';
    dismiss();
    clear.hidden = true;
    input.focus();
  });
  input.addEventListener('input', queueSuggestions);
  input.addEventListener('focus', () => {
    if (input.value.trim() && popup.hidden) queueSuggestions();
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      dismiss();
    } else if (!popup.hidden && links.length) {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const direction = event.key === 'ArrowDown' ? 1 : -1;
        const index = selected < 0 ? (direction > 0 ? 0 : links.length - 1) :
          (selected + direction + links.length) % links.length;
        select(index);
      } else if (event.key === 'Enter' && selected >= 0) {
        event.preventDefault();
        window.location.assign(links[selected].href);
      }
    }
  });
  form.addEventListener('focusout', (event) => {
    if (!form.contains(event.relatedTarget)) dismiss();
  });
  form.addEventListener('submit', dismiss);
  document.addEventListener('click', (event) => {
    if (!form.contains(event.target)) dismiss();
    if (corner && !corner.contains(event.target)) corner.open = false;
  });
  document.addEventListener('keydown', (event) => {
    const target = event.target;
    const editing = target?.matches?.('input, textarea, select') || target?.isContentEditable;
    if (event.key === '/' && !editing && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault();
      if (corner) corner.open = true;
      input.focus();
    }
  });
})();
