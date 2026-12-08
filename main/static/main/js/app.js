/* =========================================================
   MovieSpace — small enhancements on top of the Django pages.
   Every feature is optional: without JavaScript the forms and
   links still work the normal way (full page reloads).
   ========================================================= */
(function () {
    "use strict";

    const T = JSON.parse(document.getElementById("js-i18n")?.textContent || "{}");
    const isRTL = document.documentElement.dir === "rtl";

    const $ = (selector, root = document) => root.querySelector(selector);
    const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

    function escapeHTML(text) {
        const div = document.createElement("div");
        div.textContent = text == null ? "" : String(text);
        return div.innerHTML;
    }

    function debounce(fn, wait) {
        let timer;
        return (...args) => {
            clearTimeout(timer);
            timer = setTimeout(() => fn(...args), wait);
        };
    }

    /* ---------------- Toast notifications ---------------- */
    function toast(message, type = "info") {
        const stack = $(".toast-stack");
        if (!stack) return;
        const el = document.createElement("div");
        el.className = `toast toast-${type}`;
        el.textContent = message;
        stack.appendChild(el);
        requestAnimationFrame(() => el.classList.add("show"));
        setTimeout(() => {
            el.classList.remove("show");
            el.addEventListener("transitionend", () => el.remove(), { once: true });
        }, 2600);
    }

    /* ---------------- 1. Live search suggestions ---------------- */
    function initLiveSearch() {
        const form = $(".nav-search[data-suggest-url]");
        if (!form) return;
        const input = $("input[name=search]", form);
        const url = form.dataset.suggestUrl;

        const box = document.createElement("div");
        box.className = "suggest";
        box.setAttribute("role", "listbox");
        box.hidden = true;
        form.appendChild(box);

        let active = -1;
        let controller = null;

        const items = () => $$(".suggest-item", box);

        function close() {
            box.hidden = true;
            active = -1;
        }

        function highlight(index) {
            const list = items();
            if (!list.length) return;
            active = (index + list.length) % list.length;
            list.forEach((el, i) => el.classList.toggle("active", i === active));
            list[active].scrollIntoView({ block: "nearest" });
        }

        function itemHTML(item, round) {
            const meta = [item.year, item.extra].filter(Boolean).map(escapeHTML).join(" · ");
            return `<a href="${escapeHTML(item.url)}" class="suggest-item" role="option">
                        <img src="${escapeHTML(item.image)}" alt="" class="${round ? "round" : ""}">
                        <span><strong>${escapeHTML(item.title)}</strong>${meta ? `<small>${meta}</small>` : ""}</span>
                    </a>`;
        }

        function render(data, query) {
            let html = "";
            if (data.movies.length) {
                html += `<p class="suggest-head">${escapeHTML(T.movies)}</p>`;
                html += data.movies.map((m) => itemHTML(m, false)).join("");
            }
            if (data.actors.length) {
                html += `<p class="suggest-head">${escapeHTML(T.actors)}</p>`;
                html += data.actors.map((a) => itemHTML(a, true)).join("");
            }
            if (!html) html = `<p class="suggest-empty">${escapeHTML(T.noResults)}</p>`;
            html += `<button type="submit" class="suggest-all">${escapeHTML(T.seeAll)} “${escapeHTML(query)}”</button>`;
            box.innerHTML = html;
            box.hidden = false;
            active = -1;
        }

        const search = debounce(async () => {
            const query = input.value.trim();
            if (query.length < 2) return close();
            controller?.abort();
            controller = new AbortController();
            try {
                const response = await fetch(`${url}?q=${encodeURIComponent(query)}`, { signal: controller.signal });
                if (!response.ok) return;
                render(await response.json(), query);
            } catch (err) {
                if (err.name !== "AbortError") close();
            }
        }, 220);

        input.addEventListener("input", search);
        input.addEventListener("focus", () => { if (box.innerHTML && input.value.trim().length >= 2) box.hidden = false; });
        input.addEventListener("keydown", (e) => {
            if (box.hidden) return;
            if (e.key === "ArrowDown") { e.preventDefault(); highlight(active + 1); }
            else if (e.key === "ArrowUp") { e.preventDefault(); highlight(active - 1); }
            else if (e.key === "Escape") { close(); }
            else if (e.key === "Enter" && active >= 0) { e.preventDefault(); items()[active].click(); }
        });
        document.addEventListener("click", (e) => { if (!form.contains(e.target)) close(); });

        // Press "/" anywhere to jump to the search box (like IMDb / GitHub)
        document.addEventListener("keydown", (e) => {
            const tag = document.activeElement?.tagName;
            if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
                e.preventDefault();
                input.focus();
            }
        });
    }

    /* ---------------- 2. Watchlist without page reload ---------------- */
    function initWatchlist() {
        const pill = $("[data-watchlist-count]");
        const onWatchlistPage = !!$("[data-watchlist-page]");

        function paint(form, inList) {
            const button = $("button[type=submit]", form);
            button.classList.toggle("in-list", inList);
            if (button.classList.contains("ribbon")) {
                button.textContent = inList ? "✓" : "+";
                const label = inList ? T.removeFromWatchlist : T.addToWatchlist;
                button.title = label;
                button.setAttribute("aria-label", label);
            } else {
                button.textContent = inList ? `✓ ${T.inWatchlist}` : `+ ${T.addToWatchlist}`;
            }
            button.classList.remove("pop");
            void button.offsetWidth; // restart the animation
            button.classList.add("pop");
        }

        document.addEventListener("submit", async (e) => {
            const form = e.target.closest("form[data-watchlist]");
            if (!form) return;
            e.preventDefault();
            const button = $("button[type=submit]", form);
            button.disabled = true;
            try {
                const response = await fetch(form.action, {
                    method: "POST",
                    body: new FormData(form),
                    headers: { "X-Requested-With": "fetch" },
                });
                if (!response.ok) throw new Error(response.statusText);
                const data = await response.json();

                // the same movie may appear more than once on a page
                $$(`form[data-watchlist="${form.dataset.watchlist}"]`).forEach((f) => paint(f, data.in_watchlist));
                if (pill) {
                    pill.textContent = data.count;
                    pill.hidden = data.count === 0;
                    pill.classList.remove("bump");
                    void pill.offsetWidth;
                    pill.classList.add("bump");
                }
                toast(data.in_watchlist ? T.added : T.removed, data.in_watchlist ? "success" : "info");

                if (onWatchlistPage && !data.in_watchlist) {
                    const card = form.closest(".movie-card");
                    card?.classList.add("leaving");
                    card?.addEventListener("transitionend", () => {
                        card.remove();
                        if (!$(".movie-card", $("[data-watchlist-page]"))) location.reload();
                    }, { once: true });
                }
            } catch (err) {
                toast(T.error, "error");
            } finally {
                button.disabled = false;
            }
        });
    }

    /* ---------------- 2b. Likes without page reload ---------------- */
    function initLikes() {
        document.addEventListener("submit", async (e) => {
            const form = e.target.closest("form[data-like]");
            if (!form) return;
            e.preventDefault();
            const button = $("button[type=submit]", form);
            button.disabled = true;
            try {
                const response = await fetch(form.action, {
                    method: "POST",
                    body: new FormData(form),
                    headers: { "X-Requested-With": "fetch" },
                });
                if (!response.ok) throw new Error(response.statusText);
                const data = await response.json();
                // the same movie may appear more than once on a page
                $$(`form[data-like="${form.dataset.like}"] button`).forEach((b) => {
                    b.classList.toggle("liked", data.liked);
                    b.setAttribute("aria-pressed", data.liked);
                    b.title = data.liked ? T.unlike : T.like;
                    $(".like-count", b).textContent = data.likes;
                    b.classList.toggle("pop", false);
                    void b.offsetWidth; // restart the animation
                    b.classList.toggle("pop", data.liked);
                });
            } catch (err) {
                toast(T.error, "error");
            } finally {
                button.disabled = false;
            }
        });
    }

    /* ---------------- 2c. Home trailer behind the title (plays trailers one after another) ---------------- */
    function initHero() {
        const hero = $("[data-hero]");
        const dataTag = $("#hero-data");
        if (!hero || !dataTag) return;
        const movies = JSON.parse(dataTag.textContent);
        if (!movies.length) return;

        const iframe = $("#hero-iframe", hero);
        const backdrop = $("[data-hero-backdrop]", hero);
        const info = $("[data-hero-info]", hero);
        const steps = $$("[data-hero-index]", hero);
        const sound = $("[data-hero-sound]", hero);
        let current = 0;
        let player = null;
        let visible = true;
        let bufferTimer = null;

        function renderInfo(movie) {
            $$("[data-hero-link]", info).forEach((a) => {
                a.href = a.hasAttribute("data-hero-trailer-link") ? `${movie.url}#trailer` : movie.url;
            });
            $("[data-hero-title]", info).textContent = movie.title;
            const score = $("[data-hero-score]", info);
            score.hidden = movie.score === null;
            $("strong", score).textContent = movie.score === null ? "" : movie.score.toFixed(1);
            $("[data-hero-meta]", info).textContent = [movie.year, movie.runtime, movie.category].filter(Boolean).join(" · ");
            $("[data-hero-age]", info).textContent = movie.age;
            $("[data-hero-plot]", info).textContent = movie.plot;
        }

        function paintSteps() {
            steps.forEach((step, i) => {
                step.classList.toggle("active", i === current);
                step.classList.toggle("done", i < current);
                $("span", step).style.width = "";
            });
        }

        function play(index) {
            current = (index + movies.length) % movies.length;
            const movie = movies[current];
            paintSteps();
            hero.classList.remove("playing"); // show the still image while the next trailer loads
            backdrop.src = movie.backdrop;
            info.classList.add("switching");
            setTimeout(() => {
                renderInfo(movie);
                info.classList.remove("switching");
            }, 450);
            if (player && player.loadVideoById) player.loadVideoById(movie.video);
            else iframe.src = iframe.src.replace(/embed\/[\w-]{11}/, `embed/${movie.video}`);
        }

        steps.forEach((step) => step.addEventListener("click", () => play(Number(step.dataset.heroIndex))));

        sound?.addEventListener("click", () => {
            if (!player) return;
            if (player.isMuted()) {
                player.unMute();
                player.setVolume(80);
            } else {
                player.mute();
            }
        });

        // progress of the current trailer + sound button state
        setInterval(() => {
            if (!player || !player.getDuration) return;
            const duration = player.getDuration();
            const bar = steps[current] && $("span", steps[current]);
            if (bar && duration) bar.style.width = `${Math.min(100, (player.getCurrentTime() / duration) * 100)}%`;
            if (sound) {
                sound.hidden = false;
                const on = !player.isMuted();
                sound.classList.toggle("on", on);
            }
        }, 400);

        // pause the trailer when the visitor scrolls away from it, resume when it is back in view
        if ("IntersectionObserver" in window) {
            new IntersectionObserver(([entry]) => {
                visible = entry.isIntersecting;
                if (!player || !player.getPlayerState) return;
                if (visible) player.playVideo();
                else player.pauseVideo();
            }, { threshold: 0.25 }).observe(hero);
        }

        // YouTube IFrame API: tells us when a trailer starts and ends
        const previousReady = window.onYouTubeIframeAPIReady;
        window.onYouTubeIframeAPIReady = () => {
            if (previousReady) previousReady();
            player = new YT.Player(iframe, {
                events: {
                    onReady: () => {
                        player.mute(); // browsers only allow autoplay when muted
                        if (visible) player.playVideo();
                    },
                    onStateChange: (e) => {
                        clearTimeout(bufferTimer);
                        if (e.data === YT.PlayerState.PLAYING) hero.classList.add("playing");
                        // long loading: show the still image instead of YouTube's spinner
                        if (e.data === YT.PlayerState.BUFFERING) {
                            bufferTimer = setTimeout(() => hero.classList.remove("playing"), 900);
                        }
                        if (e.data === YT.PlayerState.ENDED) play(current + 1);
                    },
                    onError: () => setTimeout(() => play(current + 1), 1500), // skip trailers that can't play
                },
            });
        };
        const api = document.createElement("script");
        api.src = "https://www.youtube.com/iframe_api";
        document.head.appendChild(api);
    }

    /* ---------------- 3. Photo lightbox ---------------- */
    function initLightbox() {
        const galleries = $$("[data-lightbox]");
        if (!galleries.length) return;

        const overlay = document.createElement("div");
        overlay.className = "lightbox";
        overlay.hidden = true;
        overlay.setAttribute("role", "dialog");
        overlay.setAttribute("aria-modal", "true");
        overlay.innerHTML = `
            <button type="button" class="lb-close" aria-label="${escapeHTML(T.close)}">✕</button>
            <button type="button" class="lb-nav lb-prev" aria-label="${escapeHTML(T.previous)}">‹</button>
            <figure><img alt=""><figcaption></figcaption></figure>
            <button type="button" class="lb-nav lb-next" aria-label="${escapeHTML(T.next)}">›</button>`;
        document.body.appendChild(overlay);

        const img = $("img", overlay);
        const caption = $("figcaption", overlay);
        let links = [];
        let index = 0;
        let lastFocus = null;

        function show(i) {
            index = (i + links.length) % links.length;
            img.src = links[index].href;
            img.alt = $("img", links[index])?.alt || "";
            caption.textContent = `${index + 1} / ${links.length}`;
            const single = links.length < 2;
            $(".lb-prev", overlay).hidden = single;
            $(".lb-next", overlay).hidden = single;
        }

        function open(gallery, link) {
            links = $$("a", gallery);
            lastFocus = document.activeElement;
            show(links.indexOf(link));
            overlay.hidden = false;
            document.body.classList.add("no-scroll");
            requestAnimationFrame(() => overlay.classList.add("open"));
            $(".lb-close", overlay).focus();
        }

        function close() {
            overlay.classList.remove("open");
            overlay.hidden = true;
            document.body.classList.remove("no-scroll");
            lastFocus?.focus();
        }

        galleries.forEach((gallery) => {
            gallery.addEventListener("click", (e) => {
                const link = e.target.closest("a");
                if (!link || e.ctrlKey || e.metaKey) return;
                e.preventDefault();
                open(gallery, link);
            });
        });

        $(".lb-close", overlay).addEventListener("click", close);
        $(".lb-prev", overlay).addEventListener("click", () => show(index - 1));
        $(".lb-next", overlay).addEventListener("click", () => show(index + 1));
        overlay.addEventListener("click", (e) => { if (e.target === overlay || e.target.tagName === "FIGURE") close(); });

        document.addEventListener("keydown", (e) => {
            if (overlay.hidden) return;
            const forward = isRTL ? "ArrowLeft" : "ArrowRight";
            const backward = isRTL ? "ArrowRight" : "ArrowLeft";
            if (e.key === "Escape") close();
            else if (e.key === forward) show(index + 1);
            else if (e.key === backward) show(index - 1);
        });

        // swipe on phones
        let startX = null;
        overlay.addEventListener("touchstart", (e) => { startX = e.touches[0].clientX; }, { passive: true });
        overlay.addEventListener("touchend", (e) => {
            if (startX === null || links.length < 2) return;
            const dx = e.changedTouches[0].clientX - startX;
            if (Math.abs(dx) > 50) show(index + ((dx < 0) !== isRTL ? 1 : -1));
            startX = null;
        });
    }

    /* ---------------- 4. Filters apply on change ---------------- */
    function initAutoSubmit() {
        $$("form[data-autosubmit]").forEach((form) => {
            $$("select, input[type=checkbox]", form).forEach((select) => {
                select.addEventListener("change", () => {
                    form.classList.add("is-loading");
                    form.requestSubmit ? form.requestSubmit() : form.submit();
                });
            });
        });
    }

    /* ---------------- 4b. Django messages: close button + success alerts hide by themselves ---------------- */
    function initMessages() {
        $$("[data-messages] .alert").forEach((alert) => {
            const close = () => {
                alert.classList.add("hide");
                setTimeout(() => {
                    const box = alert.parentElement;
                    alert.remove();
                    if (box && !box.children.length) box.remove();
                }, 300);
            };
            const button = $("[data-dismiss]", alert);
            if (button) {
                button.hidden = false;
                button.addEventListener("click", close);
            }
            if (alert.classList.contains("alert-success")) setTimeout(close, 6000);
        });
    }

    /* ---------------- 5. Star rating caption ---------------- */
    function initStarInput() {
        $$("[data-star-input]").forEach((stars) => {
            const caption = stars.parentElement.querySelector("[data-star-caption]");
            if (!caption) return;
            const checkedText = () => {
                const checked = $("input:checked", stars);
                return checked ? $(`label[for="${checked.id}"]`, stars).title : "";
            };
            caption.textContent = checkedText();
            $$("label", stars).forEach((label) => {
                label.addEventListener("mouseenter", () => { caption.textContent = label.title; });
            });
            stars.addEventListener("mouseleave", () => { caption.textContent = checkedText(); });
            stars.addEventListener("change", () => {
                caption.textContent = checkedText();
                stars.closest(".field")?.classList.remove("has-error");
            });
        });
    }

    /* ---------------- 6. Image preview before upload ---------------- */
    function initImagePreview() {
        $$("input[type=file][accept*=image], input[type=file]").forEach((input) => {
            let preview = null;
            input.addEventListener("change", () => {
                const file = input.files[0];
                if (!file || !file.type.startsWith("image/")) return;
                if (!preview) {
                    preview = document.createElement("img");
                    preview.className = "upload-preview";
                    preview.alt = "";
                    input.insertAdjacentElement("afterend", preview);
                }
                URL.revokeObjectURL(preview.src);
                preview.src = URL.createObjectURL(file);
                // hide the old saved image so only the new one shows
                const old = input.closest("form")?.querySelector(".form-preview");
                if (old) old.style.opacity = ".35";
            });
        });
    }

    /* ---------------- 7. "Read more" on long reviews ---------------- */
    function initReadMore() {
        $$("[data-clamp]").forEach((text) => {
            text.classList.add("clamped");
            if (text.scrollHeight <= text.clientHeight + 4) {
                text.classList.remove("clamped");
                return;
            }
            const button = document.createElement("button");
            button.type = "button";
            button.className = "read-more";
            button.textContent = T.readMore;
            button.addEventListener("click", () => {
                const open = text.classList.toggle("clamped") === false;
                button.textContent = open ? T.readLess : T.readMore;
            });
            text.insertAdjacentElement("afterend", button);
        });
    }

    /* ---------------- 8. Character counter on textareas ---------------- */
    function initCounters() {
        $$("textarea[maxlength]").forEach((area) => {
            const counter = document.createElement("span");
            counter.className = "char-counter muted small";
            const update = () => {
                const left = area.maxLength - area.value.length;
                counter.textContent = `${left} ${T.charsLeft}`;
                counter.classList.toggle("low", left < 50);
            };
            area.insertAdjacentElement("afterend", counter);
            area.addEventListener("input", update);
            update();
        });
    }

    /* ---------------- 9. Back to top + sticky navbar shadow ---------------- */
    function initScroll() {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "to-top";
        button.setAttribute("aria-label", T.backToTop);
        button.textContent = "↑";
        button.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
        document.body.appendChild(button);

        const header = $(".navbar-wrap");
        const onScroll = () => {
            button.classList.toggle("visible", window.scrollY > 600);
            header?.classList.toggle("scrolled", window.scrollY > 10);
        };
        window.addEventListener("scroll", onScroll, { passive: true });
        onScroll();
    }

    /* ---------------- 10. Fade-in sections while scrolling ---------------- */
    function initReveal() {
        if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        const targets = $$("main .section, main .card");
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("revealed");
                    observer.unobserve(entry.target);
                }
            });
        }, { rootMargin: "0px 0px -40px 0px" });
        targets.forEach((el) => {
            if (el.getBoundingClientRect().top > window.innerHeight) {
                el.classList.add("reveal");
                observer.observe(el);
            }
        });
    }

    document.addEventListener("DOMContentLoaded", () => {
        initLiveSearch();
        initWatchlist();
        initLikes();
        initHero();
        initLightbox();
        initAutoSubmit();
        initMessages();
        initStarInput();
        initImagePreview();
        initReadMore();
        initCounters();
        initScroll();
        initReveal();
    });
})();
