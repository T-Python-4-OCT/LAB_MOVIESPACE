const castField = document.querySelector('.movie-editor .field-cast');
if (castField) {
  const count = document.createElement('span');
  count.className = 'cast-selection-count';
  count.setAttribute('aria-live', 'polite');
  castField.querySelector('legend').append(count);
  const updateCount = () => {
    count.textContent = castField.querySelectorAll('input:checked').length + ' selected';
  };
  castField.addEventListener('change', updateCount);
  window.addEventListener('pageshow', updateCount);
  updateCount();

  const list = castField.querySelector('#id_cast');
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'cast-toggle';
  toggle.setAttribute('aria-controls', list.id);
  toggle.setAttribute('aria-expanded', 'false');
  toggle.textContent = 'Show full cast';
  list.after(toggle);
  toggle.addEventListener('click', () => {
    const expanded = list.classList.toggle('expanded');
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.textContent = expanded ? 'Show less' : 'Show full cast';
  });
  const checkHeight = () => {
    toggle.hidden = !list.classList.contains('expanded') && list.scrollHeight <= list.clientHeight + 1;
  };
  new ResizeObserver(checkHeight).observe(list);
  checkHeight();
}
