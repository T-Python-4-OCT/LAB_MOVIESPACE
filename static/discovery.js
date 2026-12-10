/* A small client-side movie finder; all cards stay available without JavaScript. */
(() => {
  const t = window.MovieSpaceI18n.t;
  const section = document.querySelector('[data-discovery]');
  if (!section) return;
  const cards = [...section.querySelectorAll('.movie-card')];
  if (!cards.length) return;
  const tools = section.querySelector('[data-discovery-tools]');
  const moods = [...section.querySelectorAll('[data-mood]')];
  const shortFilms = section.querySelector('[data-short-films]');
  const count = section.querySelector('[data-discovery-count]');
  const reset = section.querySelector('[data-discovery-reset]');
  const empty = section.querySelector('[data-discovery-empty]');
  const pick = section.querySelector('[data-tonight]');
  const another = section.querySelector('[data-pick-another]');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let mood = 'all';
  let matches = cards;
  let currentPick;

  function chooseFilm(surprise = false) {
    pick.hidden = !matches.length;
    if (!matches.length) return;
    const alternatives = matches.filter(card => card !== currentPick);
    const choices = alternatives.length ? alternatives : matches;
    currentPick = surprise ? choices[Math.floor(Math.random() * choices.length)] : matches[0];
    const data = currentPick.dataset;
    const poster = currentPick.querySelector('.poster img');
    const image = pick.querySelector('[data-tonight-image]');
    if (poster) {
      image.src = poster.src;
      image.alt = poster.alt;
      image.hidden = false;
    } else {
      image.removeAttribute('src');
      image.hidden = true;
    }
    pick.querySelector('[data-tonight-title]').textContent = data.discoveryTitle;
    pick.querySelector('[data-tonight-meta]').textContent = [
      data.discoveryYear, data.discoveryCategoryLabel || data.discoveryCategory,
      data.discoveryRuntime ? t('{minutes} min', {minutes: data.discoveryRuntime}) : '',
      data.discoveryRating ? `IMDb ${data.discoveryRating}/10` : ''
    ].filter(Boolean).join(' · ');
    pick.querySelector('[data-tonight-description]').textContent = data.discoveryDescription;
    pick.querySelector('[data-tonight-link]').href = currentPick.querySelector('.poster').href;
    another.disabled = matches.length < 2;
    if (surprise && !motion.matches && pick.animate) {
      pick.animate([{opacity: .45, transform: 'translateY(5px)'}, {opacity: 1, transform: 'translateY(0)'}], {duration: 250});
    }
  }

  function update() {
    const categories = mood.split(',');
    matches = cards.filter(card => {
      const minutes = Number(card.dataset.discoveryRuntime);
      const visible = (mood === 'all' || categories.includes(card.dataset.discoveryCategory)) &&
        (!shortFilms.checked || (minutes > 0 && minutes < 120));
      const wasHidden = card.hidden;
      card.hidden = !visible;
      if (visible && wasHidden && !motion.matches && card.animate) {
        card.animate([{opacity: 0}, {opacity: 1}], {duration: 250});
      }
      return visible;
    });
    moods.forEach(button => {
      const active = button.dataset.mood === mood;
      button.classList.toggle('is-selected', active);
      button.setAttribute('aria-pressed', String(active));
    });
    count.textContent = t(matches.length === 1 ? '{count} film for your mood' : '{count} films for your mood', {count: matches.length});
    empty.hidden = !!matches.length;
    reset.hidden = mood === 'all' && !shortFilms.checked;
    chooseFilm();
  }

  function showAll() {
    mood = 'all';
    shortFilms.checked = false;
    update();
  }

  moods.forEach(button => button.addEventListener('click', () => {
    mood = button.dataset.mood;
    update();
  }));
  shortFilms.addEventListener('change', update);
  reset.addEventListener('click', showAll);
  section.querySelector('[data-discovery-show-all]').addEventListener('click', showAll);
  another.addEventListener('click', () => chooseFilm(true));
  tools.hidden = false;
  update();
})();
