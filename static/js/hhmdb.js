/* H&HMDb — interactions: menu, live search suggestions, watchlist (localStorage),
   Swiper carousels, GLightbox gallery, rating dialog, list/grid view, and small helpers.
   Every page still works without JavaScript; this adds comfort on top. */
(function () {
  "use strict";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------- safe localStorage ---------- */
  var store = {
    get: function (key, fallback) {
      try { var v = window.localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch (e) { return fallback; }
    },
    set: function (key, value) {
      try { window.localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* private mode: ignore */ }
    }
  };

  /* ---------- toast ---------- */
  var toastEl = $("[data-toast]"), toastTimer = null;
  function toast(text) {
    if (!toastEl) return;
    toastEl.querySelector("span").textContent = text;
    toastEl.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("is-on"); }, 2200);
  }

  /* ---------- full-screen menu ---------- */
  var menu = $("[data-menu]"), menuOpen = $("[data-menu-open]"), menuClose = $("[data-menu-close]");
  function setMenu(open) {
    if (!menu) return;
    menu.classList.toggle("is-open", open);
    document.body.classList.toggle("menu-open", open);
    if (menuOpen) menuOpen.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) { setTimeout(function () { menuClose && menuClose.focus(); }, 50); } else if (menuOpen) { menuOpen.focus(); }
  }
  if (menuOpen) menuOpen.addEventListener("click", function () { setMenu(true); });
  if (menuClose) menuClose.addEventListener("click", function () { setMenu(false); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && menu && menu.classList.contains("is-open")) setMenu(false);
  });

  /* ---------- flash messages: close + auto-hide ---------- */
  $$(".message").forEach(function (msg, i) {
    function hide() { msg.classList.add("is-hiding"); setTimeout(function () { msg.remove(); }, 300); }
    var btn = msg.querySelector("button");
    if (btn) btn.addEventListener("click", hide);
    setTimeout(hide, 5000 + i * 600);
  });

  /* ---------- header search: "/" shortcut + live suggestions ---------- */
  var form = $("[data-search]");
  if (form) {
    var input = $("#site-search"), box = $("#suggest-box"), typeSel = $("[data-search-type]");
    var url = form.getAttribute("data-suggest-url"), timer = null, active = -1, lastQ = "", controller = null;

    var placeholders = { all: "Search H&HMDb", titles: "Search movie titles", people: "Search actors and directors" };
    function updatePlaceholder() { input.placeholder = placeholders[typeSel.value] || placeholders.all; }
    typeSel.addEventListener("change", function () { updatePlaceholder(); lastQ = ""; suggest(); input.focus(); });
    updatePlaceholder();

    document.addEventListener("keydown", function (e) {
      var tag = (document.activeElement && document.activeElement.tagName) || "";
      if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(tag) && !document.activeElement.isContentEditable) {
        e.preventDefault(); input.focus(); input.select();
      }
    });

    function close() { box.hidden = true; input.setAttribute("aria-expanded", "false"); active = -1; }
    function links() { return $$("a", box); }
    function setActive(i) {
      var items = links();
      if (!items.length) return;
      active = (i + items.length) % items.length;
      items.forEach(function (a, k) { a.classList.toggle("is-active", k === active); a.setAttribute("aria-selected", k === active ? "true" : "false"); });
      items[active].scrollIntoView({ block: "nearest" });
    }
    function row(item, round) {
      var a = document.createElement("a");
      a.href = item.url; a.setAttribute("role", "option");
      var thumb = document.createElement("span");
      thumb.className = "thumb" + (round ? " round" : "");
      if (item.image) { thumb.style.backgroundImage = "url('" + item.image.replace(/'/g, "%27") + "')"; }
      else { thumb.textContent = (item.name || item.title || "?").split(" ").map(function (w) { return w[0]; }).slice(0, 2).join(""); }
      var text = document.createElement("span");
      var strong = document.createElement("strong");
      strong.textContent = item.title || item.name;
      var small = document.createElement("small");
      small.textContent = item.year ? item.year + (item.extra ? " · " + item.extra : "") : (item.extra || "");
      text.appendChild(strong); text.appendChild(small);
      a.appendChild(thumb); a.appendChild(text);
      return a;
    }
    function render(data, q) {
      box.innerHTML = "";
      var type = typeSel.value;
      var movies = type === "people" ? [] : data.movies;
      var people = type === "titles" ? [] : data.people;
      movies.forEach(function (m) { box.appendChild(row(m, false)); });
      people.forEach(function (p) { box.appendChild(row(p, true)); });
      if (!movies.length && !people.length) {
        var none = document.createElement("div");
        none.className = "none"; none.textContent = "No results for “" + q + "”";
        box.appendChild(none);
      }
      var all = document.createElement("a");
      all.className = "all";
      all.href = form.action + "?q=" + encodeURIComponent(q) + "&type=" + encodeURIComponent(type);
      all.textContent = "See all results for “" + q + "”";
      box.appendChild(all);
      box.hidden = false; input.setAttribute("aria-expanded", "true"); active = -1;
    }
    function suggest() {
      var q = input.value.trim();
      if (q === lastQ && !box.hidden) return;
      lastQ = q;
      if (q.length < 1) { close(); return; }
      if (controller && controller.abort) controller.abort();
      controller = window.AbortController ? new AbortController() : null;
      fetch(url + "?q=" + encodeURIComponent(q), { signal: controller ? controller.signal : undefined, headers: { "Accept": "application/json" } })
        .then(function (r) { return r.json(); })
        .then(function (data) { if (input.value.trim() === q) render(data, q); })
        .catch(function () { /* aborted or offline: keep the plain search */ });
    }
    input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(suggest, 160); });
    input.addEventListener("focus", function () { if (input.value.trim()) { lastQ = ""; suggest(); } });
    input.addEventListener("keydown", function (e) {
      if (box.hidden) return;
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
      else if (e.key === "Enter" && active >= 0) { e.preventDefault(); window.location.href = links()[active].href; }
      else if (e.key === "Escape") { close(); }
    });
    document.addEventListener("click", function (e) { if (!form.contains(e.target)) close(); });
  }

  /* ---------- watchlist (kept in this browser) ---------- */
  var KEY = "hhmdb.watchlist";
  function readList() { var l = store.get(KEY, []); return Array.isArray(l) ? l : []; }
  function writeList(list) { store.set(KEY, list); syncWatch(); }
  function isSaved(id) { return readList().some(function (m) { return String(m.id) === String(id); }); }
  function syncWatch() {
    var list = readList();
    var ids = list.map(function (m) { return String(m.id); });
    $$("[data-watch]").forEach(function (el) {
      var on = ids.indexOf(String(el.getAttribute("data-watch"))) !== -1;
      el.classList.toggle("is-saved", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
      if (el.classList.contains("ribbon")) {
        var title = el.getAttribute("data-title");
        el.setAttribute("aria-label", (on ? "Remove " : "Add ") + title + (on ? " from" : " to") + " your watchlist");
        el.title = on ? "Remove from Watchlist" : "Add to Watchlist";
      }
    });
    $$("[data-watch-count]").forEach(function (el) { el.textContent = list.length; el.hidden = list.length === 0; });
    renderWatchPage();
  }
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-watch]");
    if (!btn) return;
    e.preventDefault();
    var id = btn.getAttribute("data-watch"), list = readList();
    if (isSaved(id)) {
      writeList(list.filter(function (m) { return String(m.id) !== String(id); }));
      toast("Removed from your Watchlist");
    } else {
      list.push({
        id: id, title: btn.getAttribute("data-title"), year: btn.getAttribute("data-year"), url: btn.getAttribute("data-url"),
        image: btn.getAttribute("data-image"), meta: btn.getAttribute("data-meta"), added: Date.now()
      });
      writeList(list);
      toast("Added to your Watchlist");
    }
  });

  var page = $("[data-watchlist-page]");
  function renderWatchPage() {
    if (!page) return;
    var listEl = $("[data-watch-list]", page), empty = $("[data-watch-empty]", page), sortSel = $("[data-watch-sort]", page);
    var items = readList().slice();
    var by = sortSel ? sortSel.value : "added";
    items.sort(function (a, b) {
      if (by === "title") return String(a.title).localeCompare(String(b.title));
      if (by === "year") return (parseInt(b.year, 10) || 0) - (parseInt(a.year, 10) || 0);
      return (b.added || 0) - (a.added || 0);
    });
    $("[data-watch-total]", page).textContent = items.length;
    empty.hidden = items.length > 0;
    listEl.innerHTML = "";
    items.forEach(function (m, i) {
      var li = document.createElement("li");
      li.className = "list-item";
      var poster = document.createElement("div"); poster.className = "poster";
      var pa = document.createElement("a"); pa.href = m.url; pa.tabIndex = -1;
      var img = document.createElement("img"); img.src = m.image; img.alt = ""; img.loading = "lazy";
      pa.appendChild(img); poster.appendChild(pa);
      var body = document.createElement("div");
      var h3 = document.createElement("h3"); var a = document.createElement("a"); a.href = m.url;
      var num = document.createElement("span"); num.className = "num"; num.textContent = (i + 1) + ".";
      a.appendChild(num); a.appendChild(document.createTextNode(m.title)); h3.appendChild(a);
      var meta = document.createElement("div"); meta.className = "meta"; meta.textContent = [m.year, m.meta].filter(Boolean).join(" · ");
      body.appendChild(h3); body.appendChild(meta);
      var rm = document.createElement("button");
      rm.type = "button"; rm.className = "btn btn-ghost btn-sm"; rm.textContent = "Remove";
      rm.setAttribute("aria-label", "Remove " + m.title + " from your watchlist");
      rm.addEventListener("click", function () {
        writeList(readList().filter(function (x) { return String(x.id) !== String(m.id); }));
        toast("Removed from your Watchlist");
      });
      li.appendChild(poster); li.appendChild(body); li.appendChild(rm);
      listEl.appendChild(li);
    });
  }
  if (page) {
    var sortSel = $("[data-watch-sort]", page), clearBtn = $("[data-watch-clear]", page);
    if (sortSel) sortSel.addEventListener("change", renderWatchPage);
    if (clearBtn) clearBtn.addEventListener("click", function () {
      if (readList().length && window.confirm("Remove every title from your watchlist?")) { writeList([]); toast("Watchlist cleared"); }
    });
  }
  window.addEventListener("storage", function (e) { if (e.key === KEY) syncWatch(); });
  syncWatch();

  /* ---------- carousels and lightbox (libraries load with defer, before this file) ---------- */
  function initLibraries() {
    if (window.Swiper) {
      var heroEl = $("[data-hero]");
      if (heroEl) {
        var upItems = $$("[data-slide-to]");
        var hero = new window.Swiper($(".swiper", heroEl), {
          loop: $$(".swiper-slide", heroEl).length > 2,
          speed: 600,
          autoplay: reduceMotion ? false : { delay: 6500, disableOnInteraction: false, pauseOnMouseEnter: true },
          navigation: { prevEl: $(".hero-nav.prev", heroEl), nextEl: $(".hero-nav.next", heroEl) },
          pagination: { el: $(".swiper-pagination", heroEl), clickable: true },
          a11y: { enabled: true },
          on: {
            slideChange: function (s) {
              // "Up next": show the three movies after the current one
              var n = upItems.length, cur = s.realIndex;
              upItems.forEach(function (b, k) {
                var dist = (k - cur + n) % n;
                b.hidden = dist === 0 || dist > 3;
                b.style.order = dist;
              });
            }
          }
        });
        upItems.forEach(function (b) {
          b.addEventListener("click", function () { hero.slideToLoop(parseInt(b.getAttribute("data-slide-to"), 10)); });
        });
        hero.emit("slideChange");
      }
      $$("[data-shoveler]").forEach(function (el) {
        new window.Swiper($(".swiper", el), {
          slidesPerView: "auto",
          spaceBetween: parseInt(getComputedStyle(el).getPropertyValue("--gap"), 10) || 16,
          slidesPerGroupAuto: true,
          speed: 500,
          watchOverflow: true,
          navigation: { prevEl: $(".shov-btn.prev", el), nextEl: $(".shov-btn.next", el) },
          a11y: { enabled: true },
          keyboard: { enabled: false }
        });
      });
    }
    if (window.GLightbox && $(".glightbox")) {
      window.GLightbox({ selector: ".glightbox", touchNavigation: true, loop: true, openEffect: "fade", closeEffect: "fade" });
    }
  }
  if (document.readyState === "complete" || document.readyState === "interactive") initLibraries();
  else document.addEventListener("DOMContentLoaded", initLibraries);

  /* ---------- rating dialog (movie page) ---------- */
  var dialog = $("[data-rate-dialog]");
  if (dialog && typeof dialog.showModal === "function") {
    var openDialog = function (e) {
      if (e) e.preventDefault();
      if (dialog.open) dialog.close();
      dialog.showModal();
      var first = $("input[type=radio]:checked", dialog) || $("input[type=radio]", dialog);
      if (first) first.focus();
    };
    $$("[data-open-rate]").forEach(function (b) { b.addEventListener("click", openDialog); });
    $$("[data-close-rate]").forEach(function (b) { b.addEventListener("click", function () { dialog.close(); }); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); }); // backdrop
    if (dialog.hasAttribute("data-open-on-load") || window.location.hash === "#rate") openDialog();
  }
  var picker = $("[data-star-picker]");
  if (picker) {
    var radios = $$("input[type=radio]", picker);
    var caption = $("[data-score-caption]"), badge = $("[data-score-badge]");
    var labelOf = function (r) { return picker.querySelector("label[for='" + r.id + "']"); };
    var paint = function (score) {
      radios.forEach(function (r) { labelOf(r).classList.toggle("is-on", parseInt(r.value, 10) <= score); });
      var r = radios.filter(function (x) { return parseInt(x.value, 10) === score; })[0];
      if (badge) badge.textContent = score || "?";
      if (caption) caption.textContent = r ? labelOf(r).getAttribute("data-label") : "Choose your score";
    };
    var current = function () {
      var c = radios.filter(function (r) { return r.checked; })[0];
      return c ? parseInt(c.value, 10) : 0;
    };
    radios.forEach(function (r) {
      labelOf(r).addEventListener("mouseenter", function () { paint(parseInt(r.value, 10)); });
      r.addEventListener("change", function () { paint(parseInt(r.value, 10)); });
    });
    picker.addEventListener("mouseleave", function () { paint(current()); });
    paint(current());
  }

  /* ---------- list / grid view (remembered) ---------- */
  var results = $("[data-results]");
  if (results) {
    var buttons = $$("[data-view]");
    var setView = function (v) {
      results.classList.toggle("is-grid", v === "grid");
      buttons.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-view") === v ? "true" : "false"); });
      store.set("hhmdb.view", v);
    };
    buttons.forEach(function (b) { b.addEventListener("click", function () { setView(b.getAttribute("data-view")); }); });
    setView(store.get("hhmdb.view", "list"));
  }
  $$("select[data-autosubmit]").forEach(function (s) { s.addEventListener("change", function () { s.form.submit(); }); });

  /* ---------- tabs on the celebs page follow the scroll position ---------- */
  var tabLinks = $$(".tabs a[href^='#']");
  if (tabLinks.length && "IntersectionObserver" in window) {
    var sections = tabLinks.map(function (a) { return $(a.getAttribute("href")); }).filter(Boolean);
    var tabIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        tabLinks.forEach(function (a) { a.classList.toggle("is-on", a.getAttribute("href") === "#" + en.target.id); });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    sections.forEach(function (s) { tabIO.observe(s); });
  }

  /* ---------- forms: cast filter, image previews, files note, confirm ---------- */
  $$("[data-filter-checks]").forEach(function (input) {
    var target = document.getElementById(input.getAttribute("data-filter-checks"));
    if (!target) return;
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      $$("label", target).forEach(function (l) { l.hidden = q && l.textContent.toLowerCase().indexOf(q) === -1; });
    });
  });
  $$("input[type=file][data-preview]").forEach(function (fileInput) {
    var preview = $("[data-preview-target='" + fileInput.dataset.preview + "']");
    if (!preview) return;
    fileInput.addEventListener("change", function () {
      var file = fileInput.files && fileInput.files[0];
      if (!file || !file.type.startsWith("image/")) return;
      var el = preview.querySelector("img");
      if (!el) { preview.innerHTML = ""; el = document.createElement("img"); el.alt = "Preview"; preview.appendChild(el); }
      el.src = URL.createObjectURL(file);
    });
  });
  $$("input[type=file][multiple]").forEach(function (fileInput) {
    var note = $("[data-files-note]");
    if (!note) return;
    fileInput.addEventListener("change", function () {
      var n = fileInput.files.length;
      note.textContent = n ? n + " image" + (n === 1 ? "" : "s") + " selected" : "You can select several images at once.";
    });
  });
  $$("form[data-confirm]").forEach(function (f) {
    f.addEventListener("submit", function (e) { if (!window.confirm(f.dataset.confirm)) e.preventDefault(); });
  });

  /* ---------- back to top ---------- */
  var toTop = $("[data-to-top]");
  if (toTop) {
    var onScroll = function () { toTop.classList.toggle("is-on", window.scrollY > 900); };
    window.addEventListener("scroll", onScroll, { passive: true });
    toTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }); });
    onScroll();
  }

  /* ---------- reveal on scroll ---------- */
  var items = $$(".reveal");
  if (reduceMotion || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -6% 0px" });
    items.forEach(function (el) { io.observe(el); });
  }
})();
