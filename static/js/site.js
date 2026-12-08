// Keep upload feedback local; all validation and data changes happen in Django.
document.querySelectorAll('input[type="file"]').forEach(input => {
  if (input.closest('.create-layout')) return;
  input.addEventListener('change', () => {
    let note = input.parentElement.querySelector('.upload-feedback');
    if (!note) { note = document.createElement('p'); note.className = 'help upload-feedback'; note.setAttribute('aria-live', 'polite'); input.after(note); }
    note.textContent = input.files.length ? `Selected: ${input.files[0].name}` : '';
  });
});

// Keep confirmation beside the review or gallery when a redirect opens an anchor.
const feedback = document.querySelector('.feedback');
const destination = document.getElementById(window.location.hash.slice(1));
if (feedback && destination?.matches('#gallery, .review-card')) {
  destination.prepend(feedback);
}
document.querySelector('.error-summary')?.focus();

const filterToggle = document.querySelector('.filter-toggle');
if (filterToggle) {
  const form = filterToggle.form;
  const options = Array.from(form.querySelectorAll('.filter-option'));
  const mobile = window.matchMedia('(max-width: 720px)');
  const categories = Array.from(form.querySelectorAll('input[name="category"]'));
  const age = form.querySelector('#age_rating');
  const caption = form.querySelector('#category-caption');
  const applied = categories.filter(box => box.defaultChecked).map(box => box.parentElement.textContent.trim());
  const appliedAge = age.querySelector('option[selected]');
  if (appliedAge?.value) applied.push(appliedAge.label);
  const summary = form.querySelector('.filter-summary');
  const reset = form.querySelector('.archive-reset');
  const search = form.querySelector('input[type=search]');
  const hasApplied = Boolean(search.defaultValue || applied.length);
  summary.textContent = applied.join(' · ');
  let expanded = false;

  const render = () => {
    filterToggle.hidden = !mobile.matches;
    filterToggle.setAttribute('aria-expanded', String(expanded));
    summary.hidden = !mobile.matches || !applied.length || expanded;
    options.forEach(option => { option.hidden = mobile.matches && !expanded; });
    const selected = categories.filter(box => box.checked);
    caption.textContent = selected.map(box => box.parentElement.textContent.trim()).join(', ') || 'All categories';
    const hasDraft = search.value || selected.length || age.value;
    reset.hidden = mobile.matches && !hasApplied && !hasDraft;
  };
  filterToggle.addEventListener('click', () => { expanded = !expanded; render(); });
  form.addEventListener('input', render);
  form.addEventListener('change', render);
  mobile.addEventListener('change', render);
  window.addEventListener('pageshow', render);
  render();
}

const galleryViewer = document.querySelector('#gallery-viewer');
if (galleryViewer) {
  const enlarged = galleryViewer.querySelector('img');
  document.querySelectorAll('.gallery-thumbnail').forEach(button => {
    button.addEventListener('click', () => {
      const thumbnail = button.querySelector('img');
      enlarged.src = thumbnail.currentSrc || thumbnail.src;
      enlarged.alt = thumbnail.alt;
      galleryViewer.showModal();
    });
  });
  galleryViewer.addEventListener('click', event => {
    if (event.target !== galleryViewer) return;
    const bounds = galleryViewer.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) {
      galleryViewer.close();
    }
  });
}
