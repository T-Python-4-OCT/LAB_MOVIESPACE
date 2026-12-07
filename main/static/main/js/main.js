// MovieSpace — small interactive touches (no libraries)

document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', function () {

    // 1) Navbar: highlight the current page and add a shadow on scroll
    const navbar = document.querySelector('.navbar');
    const path = window.location.pathname;

    document.querySelectorAll('.nav-links a').forEach(function (link) {
        const href = link.getAttribute('href');
        if ((href === '/' && path === '/') || (href !== '/' && path.startsWith(href))) {
            link.classList.add('active');
        }
    });

    // Sliding yellow pill that follows the hovered link and rests on the active one
    const indicator = document.querySelector('.nav-indicator');
    const navLinks = document.querySelectorAll('.nav-links a');
    const activeLink = document.querySelector('.nav-links a.active');

    function moveIndicator(link) {
        navLinks.forEach(function (a) { a.classList.toggle('lit', a === link); });
        if (!link) { indicator.classList.remove('ready'); return; }
        indicator.style.width = link.offsetWidth + 'px';
        indicator.style.transform = 'translateX(' + link.offsetLeft + 'px)';
        indicator.classList.add('ready');
    }

    if (indicator) {
        moveIndicator(activeLink);
        navLinks.forEach(function (link) {
            link.addEventListener('mouseenter', function () { moveIndicator(link); });
        });
        document.querySelector('.nav-links').addEventListener('mouseleave', function () { moveIndicator(activeLink); });
        window.addEventListener('resize', function () { moveIndicator(activeLink); });
    }

    window.addEventListener('scroll', function () {
        navbar.classList.toggle('scrolled', window.scrollY > 10);
    });

    // 2) Mobile menu button
    const toggle = document.querySelector('.nav-toggle');
    const links = document.querySelector('.nav-links');
    if (toggle) {
        toggle.addEventListener('click', function () {
            links.classList.toggle('open');
        });
    }

    // 3) Reveal cards and sections while scrolling
    const revealItems = document.querySelectorAll('.card, .review, .gallery-item, .section-header, .detail');
    revealItems.forEach(function (item) { item.classList.add('reveal'); });

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    revealItems.forEach(function (item, index) {
        item.style.transitionDelay = (index % 6) * 60 + 'ms';
        observer.observe(item);
    });

    // 4) Gallery lightbox: click an image to view it large
    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox';
    lightbox.innerHTML = '<img alt="">';
    document.body.appendChild(lightbox);

    document.querySelectorAll('.gallery-item img').forEach(function (img) {
        img.addEventListener('click', function () {
            lightbox.querySelector('img').src = img.src;
            lightbox.classList.add('open');
        });
    });
    lightbox.addEventListener('click', function () { lightbox.classList.remove('open'); });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') lightbox.classList.remove('open');
    });

    // 5) Star rating: replace the score dropdown with clickable stars
    const scoreSelect = document.querySelector('select[name="score"]');
    if (scoreSelect) {
        const stars = document.createElement('div');
        stars.className = 'star-rating';

        for (let i = 1; i <= 5; i++) {
            const star = document.createElement('button');
            star.type = 'button';
            star.textContent = '★';
            star.setAttribute('aria-label', i + ' star' + (i > 1 ? 's' : ''));
            star.addEventListener('click', function () {
                scoreSelect.value = i;
                paint(i);
            });
            star.addEventListener('mouseenter', function () { paint(i); });
            stars.appendChild(star);
        }
        stars.addEventListener('mouseleave', function () { paint(Number(scoreSelect.value) || 0); });

        function paint(value) {
            stars.querySelectorAll('button').forEach(function (btn, index) {
                btn.classList.toggle('on', index < value);
            });
        }

        // Hidden fields can't show the browser's "required" bubble, so Django validates it instead
        scoreSelect.removeAttribute('required');
        scoreSelect.style.display = 'none';
        scoreSelect.after(stars);
        paint(Number(scoreSelect.value) || 0);
    }

    // 6) Image upload preview
    document.querySelectorAll('input[type="file"]').forEach(function (input) {
        input.addEventListener('change', function () {
            let preview = input.parentElement.querySelector('.upload-preview');
            if (!input.files.length) return;
            if (!preview) {
                preview = document.createElement('img');
                preview.className = 'upload-preview';
                input.after(preview);
            }
            preview.src = URL.createObjectURL(input.files[0]);
        });
    });
});


// =========================================================
// v3: custom dropdowns, smarter search, card effects
// =========================================================
document.addEventListener('DOMContentLoaded', function () {

    const chevron = '<svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>';
    const check = '<svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg>';

    // 1) Replace normal <select> menus with a styled dropdown
    //    (the real <select> stays hidden inside the form, so Django receives the same data)
    document.querySelectorAll('select:not([multiple]):not([name="score"])').forEach(function (select) {
        const wrapper = document.createElement('div');
        wrapper.className = 'cselect';

        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'cselect-btn';
        button.setAttribute('aria-haspopup', 'listbox');
        button.innerHTML = '<span class="cselect-label"></span>' + chevron;

        const menu = document.createElement('ul');
        menu.className = 'cselect-menu';
        menu.setAttribute('role', 'listbox');

        Array.from(select.options).forEach(function (option, index) {
            const item = document.createElement('li');
            item.setAttribute('role', 'option');
            item.dataset.index = index;
            item.innerHTML = '<span>' + (option.text === '---------' ? 'Choose…' : option.text) + '</span>' + check;
            item.addEventListener('click', function () { choose(index); });
            menu.appendChild(item);
        });

        function label() {
            const option = select.options[select.selectedIndex];
            const text = !option || option.text === '---------' ? 'Choose…' : option.text;
            button.querySelector('.cselect-label').textContent = text;
            button.classList.toggle('has-value', !!select.value);
            menu.querySelectorAll('li').forEach(function (li) {
                li.classList.toggle('selected', Number(li.dataset.index) === select.selectedIndex);
            });
        }

        let highlighted = -1;
        function highlight(i) {
            const items = menu.querySelectorAll('li');
            highlighted = (i + items.length) % items.length;
            items.forEach(function (li, n) { li.classList.toggle('hover', n === highlighted); });
            items[highlighted].scrollIntoView({ block: 'nearest' });
        }

        function open() {
            document.querySelectorAll('.cselect.open').forEach(function (other) { if (other !== wrapper) other.classList.remove('open'); });
            wrapper.classList.add('open');
            highlight(select.selectedIndex);
        }
        function close() { wrapper.classList.remove('open'); }

        function choose(index) {
            select.selectedIndex = index;
            select.dispatchEvent(new Event('change'));
            label();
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
            else if (e.key === 'Enter' && isOpen) { e.preventDefault(); choose(highlighted); }
            else if (e.key === 'Escape') { close(); }
        });
        document.addEventListener('click', function (e) {
            if (!wrapper.contains(e.target)) close();
        });

        // Hidden fields can't show the browser's "required" bubble; Django still validates them
        select.removeAttribute('required');
        select.classList.add('cselect-native');
        select.parentNode.insertBefore(wrapper, select);
        wrapper.appendChild(select);
        wrapper.appendChild(button);
        wrapper.appendChild(menu);
        label();

        if (select.id) {
            const fieldLabel = document.querySelector('label[for="' + select.id + '"]');
            if (fieldLabel) {
                fieldLabel.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); button.focus(); open(); });
            }
        }
    });

    // 2) Search box: clear button + press "/" to jump to search
    document.querySelectorAll('.search-field').forEach(function (field) {
        const input = field.querySelector('input');
        const clear = field.querySelector('.search-clear');
        function toggleClear() { field.classList.toggle('has-text', input.value.length > 0); }
        input.addEventListener('input', toggleClear);
        toggleClear();
        clear.addEventListener('click', function () {
            input.value = '';
            toggleClear();
            input.focus();
        });
    });
    document.addEventListener('keydown', function (e) {
        const search = document.querySelector('.search-field input');
        if (e.key === '/' && search && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
            e.preventDefault();
            search.focus();
        }
    });

    // 3) Cards: soft 3D tilt + light that follows the mouse
    if (window.matchMedia('(hover: hover)').matches) {
        document.querySelectorAll('.card').forEach(function (card) {
            card.addEventListener('mousemove', function (e) {
                const box = card.getBoundingClientRect();
                const x = (e.clientX - box.left) / box.width;
                const y = (e.clientY - box.top) / box.height;
                card.style.setProperty('--mx', (x * 100) + '%');
                card.style.setProperty('--my', (y * 100) + '%');
                card.style.setProperty('--ry', ((x - 0.5) * 10) + 'deg');
                card.style.setProperty('--rx', ((0.5 - y) * 10) + 'deg');
            });
            card.addEventListener('mouseleave', function () {
                card.style.setProperty('--rx', '0deg');
                card.style.setProperty('--ry', '0deg');
            });
        });
    }
});
