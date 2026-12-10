/* =========================================================
   MovieSpace — interactive touches (plain JavaScript, no libraries)
   ---------------------------------------------------------
   1. Navbar: active link, sliding brass plate, scroll shadow, mobile menu
   2. Toast messages: auto-hide
   3. Custom dropdowns (replace <select>)
   4. Star rating (replaces the score dropdown)
   5. Search box: clear button + "/" shortcut
   6. Image upload preview
   7. Gallery lightbox
   8. Home marquee carousel
   9. Smooth image loading
   ========================================================= */

document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', function () {
    setupNavbar();
    setupToasts();
    setupDropdowns();
    setupStarRating();
    setupSearchBox();
    setupUploadPreview();
    setupLightbox();
    setupCarousel();
    setupImageLoading();
});


/* ----- 1. Navbar ----- */
function setupNavbar() {
    const navbar = document.querySelector('.navbar');
    const navLinks = document.querySelector('.nav-links');
    const links = navLinks.querySelectorAll('a');
    const indicator = navLinks.querySelector('.nav-indicator');
    const toggle = document.querySelector('.nav-toggle');
    const path = window.location.pathname;

    // Mark the link of the current page
    let activeLink = null;
    links.forEach(function (link) {
        const href = link.getAttribute('href');
        if ((href === '/' && path === '/') || (href !== '/' && path.startsWith(href))) {
            link.classList.add('active');
            activeLink = link;
        }
    });

    // Brass plate follows the hovered link and returns to the active one
    function moveIndicator(link) {
        links.forEach(function (a) { a.classList.toggle('lit', a === link); });
        if (!link) {
            indicator.classList.remove('ready');
            return;
        }
        indicator.style.width = link.offsetWidth + 'px';
        indicator.style.transform = 'translateX(' + link.offsetLeft + 'px)';
        indicator.classList.add('ready');
    }

    moveIndicator(activeLink);
    links.forEach(function (link) {
        link.addEventListener('mouseenter', function () { moveIndicator(link); });
    });
    navLinks.addEventListener('mouseleave', function () { moveIndicator(activeLink); });
    window.addEventListener('resize', function () { moveIndicator(activeLink); });

    // Darker navbar after scrolling
    window.addEventListener('scroll', function () {
        navbar.classList.toggle('scrolled', window.scrollY > 10);
    });

    // Mobile menu
    toggle.addEventListener('click', function () {
        document.querySelector('.nav-menu').classList.toggle('open');
    });
}


/* ----- 2. Toast messages ----- */
function setupToasts() {
    document.querySelectorAll('.toast').forEach(function (toast) {
        function hide() {
            toast.classList.add('hide');
            toast.addEventListener('animationend', function () { toast.remove(); });
        }
        toast.querySelector('.toast-close').addEventListener('click', hide);
        setTimeout(hide, 4000);
    });
}


/* ----- 3. Custom dropdowns -----
   The real <select> stays hidden inside the form,
   so Django still receives exactly the same data.
   A <select multiple> (categories) lets visitors tick several options. */
function setupDropdowns() {
    const chevronIcon = '<svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>';
    const checkIcon = '<svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg>';

    function optionText(option) {
        return !option || option.text === '---------' ? 'Choose…' : option.text;
    }

    document.querySelectorAll('select:not([name="score"])').forEach(function (select) {
        const multiple = select.multiple;
        const placeholder = select.dataset.placeholder || 'Choose…';

        const wrapper = document.createElement('div');
        wrapper.className = multiple ? 'cselect multi' : 'cselect';

        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'cselect-btn';
        button.setAttribute('aria-haspopup', 'listbox');
        button.innerHTML = '<span class="cselect-label"></span>' + (multiple ? '<span class="cselect-count" hidden></span>' : '') + chevronIcon;

        const menu = document.createElement('ul');
        menu.className = 'cselect-menu';
        menu.setAttribute('role', 'listbox');
        if (multiple) menu.setAttribute('aria-multiselectable', 'true');

        function addItem(text, index, extraClass) {
            const item = document.createElement('li');
            item.setAttribute('role', 'option');
            item.dataset.index = index;
            if (extraClass) item.className = extraClass;
            item.innerHTML = '<span>' + text + '</span>' + checkIcon;
            item.addEventListener('click', function () { choose(index); });
            menu.appendChild(item);
        }

        // A multiple select gets a first item that clears every choice ("All Categories")
        if (multiple) addItem(placeholder, -1, 'all-option');
        Array.from(select.options).forEach(function (option, index) {
            addItem(optionText(option), index);
        });

        const items = menu.querySelectorAll('li');
        let highlighted = 0;

        function updateLabel() {
            const label = button.querySelector('.cselect-label');
            if (multiple) {
                const chosen = Array.from(select.selectedOptions).map(function (o) { return o.text; });
                label.textContent = chosen.length === 0 ? placeholder
                    : chosen.length <= 2 ? chosen.join(', ')
                    : chosen.length + ' categories';
                const count = button.querySelector('.cselect-count');
                count.hidden = chosen.length < 3;
                count.textContent = chosen.length;
                button.classList.toggle('has-value', chosen.length > 0);
                items.forEach(function (li) {
                    const i = Number(li.dataset.index);
                    li.classList.toggle('selected', i === -1 ? chosen.length === 0 : select.options[i].selected);
                    li.setAttribute('aria-selected', li.classList.contains('selected'));
                });
            } else {
                label.textContent = optionText(select.options[select.selectedIndex]);
                button.classList.toggle('has-value', select.value !== '');
                items.forEach(function (li) {
                    li.classList.toggle('selected', Number(li.dataset.index) === select.selectedIndex);
                });
            }
        }

        function highlight(position) {
            highlighted = (position + items.length) % items.length;
            items.forEach(function (li, n) { li.classList.toggle('hover', n === highlighted); });
            items[highlighted].scrollIntoView({ block: 'nearest' });
        }

        function open() {
            document.querySelectorAll('.cselect.open').forEach(function (other) {
                if (other !== wrapper) other.classList.remove('open');
            });
            wrapper.classList.add('open');
            highlight(multiple ? 0 : Math.max(select.selectedIndex, 0));
        }

        function close() {
            wrapper.classList.remove('open');
        }

        function choose(index) {
            if (multiple) {
                // Toggle one option, or clear all with the first item; the menu stays open
                if (index === -1) {
                    Array.from(select.options).forEach(function (o) { o.selected = false; });
                } else {
                    select.options[index].selected = !select.options[index].selected;
                }
                select.dispatchEvent(new Event('change'));
                updateLabel();
                return;
            }
            select.selectedIndex = index;
            select.dispatchEvent(new Event('change'));
            updateLabel();
            close();
            button.focus();
        }

        button.addEventListener('click', function () {
            wrapper.classList.contains('open') ? close() : open();
        });

        button.addEventListener('keydown', function (e) {
            const isOpen = wrapper.classList.contains('open');
            if (e.key === 'ArrowDown') { e.preventDefault(); isOpen ? highlight(highlighted + 1) : open(); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); isOpen ? highlight(highlighted - 1) : open(); }
            else if ((e.key === 'Enter' || (e.key === ' ' && multiple)) && isOpen) {
                e.preventDefault();
                choose(Number(items[highlighted].dataset.index));
            }
            else if (e.key === 'Escape') { close(); }
        });

        document.addEventListener('click', function (e) {
            if (!wrapper.contains(e.target)) close();
        });

        // Clicking the field label (e.g. "Category:") opens the dropdown
        const fieldLabel = select.id ? document.querySelector('label[for="' + select.id + '"]') : null;
        if (fieldLabel) {
            fieldLabel.addEventListener('click', function (e) {
                e.preventDefault();
                e.stopPropagation();
                button.focus();
                open();
            });
        }

        // A hidden field can't show the browser's "required" bubble; Django still validates it
        select.removeAttribute('required');
        select.classList.add('cselect-native');
        select.parentNode.insertBefore(wrapper, select);
        wrapper.append(select, button, menu);
        updateLabel();
    });
}


/* ----- 4. Star rating ----- */
function setupStarRating() {
    const scoreSelect = document.querySelector('select[name="score"]');
    if (!scoreSelect) return;

    const stars = document.createElement('div');
    stars.className = 'star-rating';

    function paint(value) {
        stars.querySelectorAll('button').forEach(function (star, index) {
            star.classList.toggle('on', index < value);
        });
    }

    for (let i = 1; i <= 5; i++) {
        const star = document.createElement('button');
        star.type = 'button';
        star.textContent = '★';
        star.setAttribute('aria-label', i + (i === 1 ? ' star' : ' stars'));
        star.addEventListener('click', function () {
            scoreSelect.value = i;
            paint(i);
        });
        star.addEventListener('mouseenter', function () { paint(i); });
        stars.appendChild(star);
    }
    stars.addEventListener('mouseleave', function () { paint(Number(scoreSelect.value) || 0); });

    // A hidden field can't show the browser's "required" bubble; Django still validates it
    scoreSelect.removeAttribute('required');
    scoreSelect.style.display = 'none';
    scoreSelect.after(stars);
    paint(Number(scoreSelect.value) || 0);
}


/* ----- 5. Search box ----- */
function setupSearchBox() {
    const field = document.querySelector('.search-field');
    if (!field) return;

    const input = field.querySelector('input');
    const clearButton = field.querySelector('.search-clear');

    function toggleClear() {
        field.classList.toggle('has-text', input.value.length > 0);
    }

    input.addEventListener('input', toggleClear);
    clearButton.addEventListener('click', function () {
        input.value = '';
        toggleClear();
        input.focus();
    });
    toggleClear();

    // Leave empty fields out of the URL (?category=Horror instead of ?q=&category=Horror&age_rating=)
    const form = field.closest('form');
    form.addEventListener('submit', function () {
        form.querySelectorAll('input[name], select[name]').forEach(function (input) {
            if (!input.value) input.disabled = true;
        });
    });
    // Coming back with the browser's Back button: turn the fields on again
    window.addEventListener('pageshow', function () {
        form.querySelectorAll('[disabled]').forEach(function (input) { input.disabled = false; });
    });

    // Press "/" anywhere to jump to the search box
    document.addEventListener('keydown', function (e) {
        const typing = ['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName);
        if (e.key === '/' && !typing) {
            e.preventDefault();
            input.focus();
        }
    });
}


/* ----- 6. Image upload preview ----- */
function setupUploadPreview() {
    document.querySelectorAll('input[type="file"]').forEach(function (input) {
        input.addEventListener('change', function () {
            if (!input.files.length) return;

            let preview = input.parentElement.querySelector('.upload-preview');
            if (!preview) {
                preview = document.createElement('img');
                preview.className = 'upload-preview';
                preview.alt = 'Preview';
                input.after(preview);
            }
            preview.src = URL.createObjectURL(input.files[0]);
        });
    });
}


/* ----- 7. Gallery lightbox ----- */
function setupLightbox() {
    const images = document.querySelectorAll('.gallery-item img');
    if (!images.length) return;

    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox';
    lightbox.innerHTML = '<img alt="">';
    document.body.appendChild(lightbox);

    images.forEach(function (img) {
        img.addEventListener('click', function () {
            lightbox.querySelector('img').src = img.src;
            lightbox.classList.add('open');
        });
    });

    lightbox.addEventListener('click', function () { lightbox.classList.remove('open'); });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') lightbox.classList.remove('open');
    });
}


/* ----- 8. Home marquee carousel ----- */
function setupCarousel() {
    const carousel = document.querySelector('.hero-carousel');
    if (!carousel) return;

    const slides = carousel.querySelectorAll('.slide');
    const dots = carousel.querySelectorAll('.carousel-dot');
    const bar = carousel.querySelector('.carousel-progress span');
    const slideTime = 6000;
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let current = 0;
    let timer = null;
    let hovering = false;

    carousel.style.setProperty('--slide-time', slideTime + 'ms');

    function show(index) {
        current = (index + slides.length) % slides.length;
        slides.forEach(function (slide, n) { slide.classList.toggle('active', n === current); });
        dots.forEach(function (dot, n) { dot.classList.toggle('active', n === current); });
        restartTimer();
    }

    function restartTimer() {
        clearInterval(timer);
        bar.classList.remove('run');
        if (reduceMotion || slides.length < 2) return;
        void bar.offsetWidth;            // restart the CSS animation
        bar.classList.add('run');
        if (hovering) return;           // the bar waits too (paused in CSS on hover)
        timer = setInterval(function () { show(current + 1); }, slideTime);
    }

    carousel.querySelector('.prev').addEventListener('click', function () { show(current - 1); });
    carousel.querySelector('.next').addEventListener('click', function () { show(current + 1); });
    dots.forEach(function (dot, n) {
        dot.addEventListener('click', function () { show(n); });
    });

    // Pause while the mouse is over the carousel
    carousel.addEventListener('mouseenter', function () {
        hovering = true;
        clearInterval(timer);
    });
    carousel.addEventListener('mouseleave', function () {
        hovering = false;
        restartTimer();
    });

    // Swipe on phones
    let touchStartX = 0;
    carousel.addEventListener('touchstart', function (e) { touchStartX = e.touches[0].clientX; }, { passive: true });
    carousel.addEventListener('touchend', function (e) {
        const distance = e.changedTouches[0].clientX - touchStartX;
        if (Math.abs(distance) > 50) show(current + (distance < 0 ? 1 : -1));
    });

    restartTimer();
}


/* ----- 9. Smooth image loading ----- */
function setupImageLoading() {
    const images = document.querySelectorAll('.movie-card img, .actor-card img, .detail-image, .gallery-item img, .cast-list img, .slide-poster');

    images.forEach(function (img) {
        if (img.complete && img.naturalWidth) return;   // already loaded (from cache)

        img.classList.add('img-wait');
        img.addEventListener('load', function () {
            img.classList.remove('img-wait');
            img.classList.add('img-ready');
        }, { once: true });
        img.addEventListener('error', function () { img.classList.remove('img-wait'); }, { once: true });
    });
}
