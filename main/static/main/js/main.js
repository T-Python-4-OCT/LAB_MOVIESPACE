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
