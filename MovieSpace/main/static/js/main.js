const UI = (() => {
  try { return JSON.parse(document.getElementById("ui-strings").textContent); } catch (e) { return {}; }
})();
const t = (key, fallback) => UI[key] || fallback;
const RTL = document.documentElement.dir === "rtl";

const BgVideo = {
  allowed: window.matchMedia("(min-width: 900px) and (prefers-reduced-motion: no-preference)").matches,
  soundOn: false,

  command(frame, func) {
    if (frame && frame.contentWindow) {
      frame.contentWindow.postMessage(JSON.stringify({ event: "command", func, args: [] }), "*");
    }
  },

  start(bg, { isCurrent = () => true } = {}) {
    if (!this.allowed || !bg || bg.querySelector(".hero-video")) return null;
    const id = bg.dataset.video;
    const params = new URLSearchParams({
      autoplay: 1, mute: 1, controls: 0, loop: 1, playlist: id, playsinline: 1, rel: 0,
      modestbranding: 1, disablekb: 1, iv_load_policy: 3, fs: 0, enablejsapi: 1, start: 4,
      origin: window.location.origin,
    });
    const box = document.createElement("div");
    box.className = "hero-video";
    const frame = document.createElement("iframe");
    frame.src = `https://www.youtube-nocookie.com/embed/${id}?${params}`;
    frame.title = t("backgroundTrailer", "Trailer playing in the background");
    frame.allow = "autoplay; encrypted-media";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.tabIndex = -1;
    frame.setAttribute("aria-hidden", "true");
    box.appendChild(frame);
    bg.prepend(box);
    frame.addEventListener("load", () => {
      frame.contentWindow.postMessage(JSON.stringify({ event: "listening" }), "*");
      if (this.soundOn) this.command(frame, "unMute");
      setTimeout(() => {
        if (!box.isConnected || !isCurrent()) return;
        box.classList.add("is-playing");
        bg.classList.add("video-on");
      }, 2200);
    });
    return frame;
  },

  stop(bg) {
    if (!bg) return;
    bg.classList.remove("video-on");
    const box = bg.querySelector(".hero-video");
    if (box) { box.classList.remove("is-playing"); setTimeout(() => box.remove(), 1600); }
  },

  soundButtons(scope, frameNow) {
    const buttons = scope.querySelectorAll("[data-sound]");
    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        this.soundOn = !this.soundOn;
        buttons.forEach((b) => {
          b.setAttribute("aria-pressed", String(this.soundOn));
          b.setAttribute("aria-label", this.soundOn ? t("soundOff", "Mute trailer") : t("soundOn", "Turn trailer sound on"));
        });
        this.command(frameNow(), this.soundOn ? "unMute" : "mute");
      });
    });
  },
};

document.addEventListener("DOMContentLoaded", () => {
  const trailerDialog = document.getElementById("trailer-dialog");
  const lightbox = document.getElementById("lightbox");

  if (trailerDialog) {
    const frame = trailerDialog.querySelector("iframe");
    const title = trailerDialog.querySelector("[data-trailer-title]");

    document.querySelectorAll("[data-trailer]").forEach((button) => {
      button.addEventListener("click", () => {
        frame.src = button.dataset.trailer;
        title.textContent = button.dataset.title || t("trailer", "Trailer");
        const rgb = getComputedStyle(button).getPropertyValue("--accent-rgb").trim();
        trailerDialog.style.setProperty("--cinema", rgb || "139, 92, 246");
        trailerDialog.showModal();
      });
    });

    trailerDialog.addEventListener("close", () => { frame.src = ""; });
  }

  if (lightbox) {
    const image = lightbox.querySelector("[data-lb-image]");
    const title = lightbox.querySelector("[data-lb-title]");
    const count = lightbox.querySelector("[data-lb-count]");
    const strip = lightbox.querySelector("[data-lb-thumbs]");
    let items = [];
    let index = 0;

    const show = (i) => {
      index = (i + items.length) % items.length;
      const item = items[index];
      image.classList.remove("is-in");
      image.src = item.dataset.full;
      image.alt = item.dataset.alt || "";
      title.textContent = item.dataset.alt || "";
      count.textContent = `${index + 1} / ${items.length}`;
      strip.querySelectorAll("button").forEach((b, n) => b.classList.toggle("is-active", n === index));
      strip.children[index]?.scrollIntoView({ block: "nearest", inline: "center" });
      requestAnimationFrame(() => image.classList.add("is-in"));
    };

    const open = (group, start = 0) => {
      items = [...document.querySelectorAll(`[data-full][data-gallery="${group}"]`)];
      if (!items.length) return;
      strip.innerHTML = "";
      items.forEach((item, n) => {
        const b = document.createElement("button");
        b.type = "button";
        b.innerHTML = `<img src="${item.dataset.full}" alt="">`;
        b.addEventListener("click", () => show(n));
        strip.appendChild(b);
      });
      lightbox.classList.toggle("single", items.length < 2);
      lightbox.showModal();
      document.body.classList.add("no-scroll");
      show(start);
    };

    document.querySelectorAll("[data-full]").forEach((button) => {
      button.addEventListener("click", () => {
        const group = button.dataset.gallery;
        const all = [...document.querySelectorAll(`[data-full][data-gallery="${group}"]`)];
        open(group, all.indexOf(button));
      });
    });
    document.querySelectorAll("[data-open-gallery]").forEach((b) => b.addEventListener("click", () => open(b.dataset.openGallery)));

    lightbox.querySelector("[data-lb-prev]").addEventListener("click", () => show(index - 1));
    lightbox.querySelector("[data-lb-next]").addEventListener("click", () => show(index + 1));
    lightbox.querySelector("[data-lb-close]").addEventListener("click", () => lightbox.close());
    lightbox.addEventListener("close", () => document.body.classList.remove("no-scroll"));
    lightbox.addEventListener("click", (e) => { if (e.target === lightbox || e.target.classList.contains("lb-stage")) lightbox.close(); });
    document.addEventListener("keydown", (e) => {
      if (!lightbox.open) return;
      if (e.key === "ArrowRight") show(index + 1);
      if (e.key === "ArrowLeft") show(index - 1);
    });

    let touchX = null;
    lightbox.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
    lightbox.addEventListener("touchend", (e) => {
      if (touchX === null) return;
      const dx = e.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
      touchX = null;
    });
  }

  document.querySelectorAll("[data-slideshow]").forEach((show) => {
    const frames = show.querySelectorAll("img");
    if (frames.length < 2) return;
    let n = 0;
    setInterval(() => {
      if (document.hidden) return;
      frames[n].classList.remove("is-active");
      n = (n + 1) % frames.length;
      frames[n].classList.add("is-active");
    }, 6000);
  });

  document.querySelectorAll("dialog.modal").forEach((dialog) => {
    dialog.querySelectorAll("[data-close]").forEach((b) => b.addEventListener("click", () => dialog.close()));
    dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const navbar = document.querySelector(".navbar");
  const onScroll = () => navbar.classList.toggle("scrolled", window.scrollY > 40);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("in"));
  }

  document.querySelectorAll("[data-row]").forEach((row) => {
    const track = row.querySelector("[data-row-track]");
    const prev = row.querySelector("[data-row-prev]");
    const next = row.querySelector("[data-row-next]");
    const update = () => {
      const offset = Math.abs(track.scrollLeft);
      prev.disabled = offset <= 4;
      next.disabled = offset + track.clientWidth >= track.scrollWidth - 4;
    };
    const step = (sign) => track.scrollBy({ left: sign * (RTL ? -1 : 1) * track.clientWidth * 0.85, behavior: "smooth" });
    prev.addEventListener("click", () => step(-1));
    next.addEventListener("click", () => step(1));
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  });

  const carousel = document.querySelector("[data-carousel]");
  if (carousel) {
    const slides = carousel.querySelectorAll("[data-slide]");
    const thumbs = carousel.querySelectorAll("[data-goto]");
    const trailer = document.getElementById("trailer-dialog");
    let current = 0;

    const stopVideo = (slide) => BgVideo.stop(slide.querySelector("[data-video]"));
    const startVideo = (slide) => {
      const bg = slide.querySelector("[data-video]");
      if (BgVideo.start(bg, { isCurrent: () => slide.classList.contains("is-active") })) {
        slide.querySelector("[data-sound]")?.removeAttribute("hidden");
      }
    };
    BgVideo.soundButtons(carousel, () => slides[current].querySelector(".hero-video iframe"));

    const show = (index) => {
      const previous = slides[current];
      current = (index + slides.length) % slides.length;
      if (previous !== slides[current]) stopVideo(previous);
      slides.forEach((s, i) => s.classList.toggle("is-active", i === current));
      startVideo(slides[current]);
      thumbs.forEach((t, i) => {
        t.classList.remove("is-active");
        if (i === current) { void t.offsetWidth; t.classList.add("is-active"); }
      });
    };

    thumbs.forEach((thumb, i) => {
      thumb.addEventListener("click", () => show(i));
      thumb.querySelector(".thumb-bar span").addEventListener("animationend", () => {
        if (i === current) show(current + 1);
      });
    });

    const pause = () => carousel.classList.add("paused");
    const resume = () => carousel.classList.remove("paused");
    carousel.addEventListener("mouseenter", pause);
    carousel.addEventListener("mouseleave", resume);
    if (trailer) {
      carousel.querySelectorAll("[data-trailer]").forEach((b) => b.addEventListener("click", () => {
        pause();
        stopVideo(slides[current]);
      }));
      trailer.addEventListener("close", () => {
        if (!carousel.matches(":hover")) resume();
        setTimeout(() => startVideo(slides[current]), 1700);
      });
    }
    startVideo(slides[current]);
  }
});

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-imdb-refresh]").forEach((form) => {
    form.addEventListener("submit", () => {
      form.classList.add("is-busy");
      form.querySelector("button span").textContent = t("updating", "Updating…");
    });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const fine = window.matchMedia("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)");
  if (!fine.matches) return;
  document.documentElement.classList.add("tilt-on");
  const targets = document.querySelectorAll(".movie-card .poster, .cast-card, .genre-tile, .quote");
  targets.forEach((el) => {
    const light = document.createElement("span");
    light.className = "light";
    el.appendChild(light);
    el.classList.add("tilt");
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width;
      const y = (e.clientY - r.top) / r.height;
      el.style.setProperty("--ry", `${(x - 0.5) * 12}deg`);
      el.style.setProperty("--rx", `${(0.5 - y) * 10}deg`);
      el.style.setProperty("--mx", `${x * 100}%`);
      el.style.setProperty("--my", `${y * 100}%`);
    });
    el.addEventListener("pointerleave", () => {
      el.style.removeProperty("--rx");
      el.style.removeProperty("--ry");
    });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const hero = document.querySelector(".detail-hero");
  const bg = hero && hero.querySelector("[data-video]");
  if (!bg) return;
  const begin = () => {
    if (BgVideo.start(bg)) hero.querySelector("[data-sound]")?.removeAttribute("hidden");
  };
  BgVideo.soundButtons(hero, () => bg.querySelector(".hero-video iframe"));
  const trailer = document.getElementById("trailer-dialog");
  document.querySelectorAll("[data-trailer]").forEach((b) => b.addEventListener("click", () => BgVideo.stop(bg)));
  trailer?.addEventListener("close", () => setTimeout(begin, 1700));
  setTimeout(begin, 600);
});

document.addEventListener("DOMContentLoaded", () => {
  const palette = document.getElementById("search-palette");
  if (!palette) return;
  const input = palette.querySelector("[data-search-input]");
  const results = palette.querySelector("[data-search-results]");
  let active = -1;
  let timer;
  let lastQuery = null;

  const open = () => {
    if (palette.open) return;
    palette.showModal();
    input.select();
    if (!input.value) render({ movies: [], actors: [], query: "" });
  };
  document.querySelectorAll("[data-search-open]").forEach((link) => link.addEventListener("click", (e) => { e.preventDefault(); open(); }));
  document.addEventListener("keydown", (e) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) && !palette.contains(document.activeElement);
    if ((e.key === "k" && (e.ctrlKey || e.metaKey)) || (e.key === "/" && !typing)) { e.preventDefault(); open(); }
  });
  palette.addEventListener("click", (e) => { if (e.target === palette) palette.close(); });

  const item = (href, image, title, meta, color, round) => {
    const a = document.createElement("a");
    a.className = "palette-item";
    a.href = href;
    a.setAttribute("role", "option");
    if (color) a.style.setProperty("--accent", color);
    const pic = document.createElement(image ? "img" : "span");
    pic.className = round ? "pi-pic round" : "pi-pic";
    if (image) { pic.src = image; pic.alt = ""; } else { pic.textContent = title.charAt(0); }
    const text = document.createElement("span");
    text.className = "pi-text";
    const strong = document.createElement("strong");
    strong.textContent = title;
    const small = document.createElement("small");
    small.textContent = meta;
    text.append(strong, small);
    const go = document.createElement("span");
    go.className = "pi-go";
    go.textContent = "↵";
    a.append(pic, text, go);
    return a;
  };
  const heading = (label) => { const h = document.createElement("div"); h.className = "palette-group"; h.textContent = label; return h; };

  function render(data) {
    results.replaceChildren();
    active = -1;
    if (!data.query) {
      const hint = document.createElement("p");
      hint.className = "palette-empty";
      hint.textContent = t("searchHint", "Start typing a movie title or an actor's name.");
      results.append(hint);
      return;
    }
    if (data.movies.length) {
      results.append(heading(t("movies", "Movies")));
      data.movies.forEach((m) => results.append(item(m.url, m.image,
        m.title, [m.year, m.category, m.imdb ? `IMDb ${m.imdb}` : ""].filter(Boolean).join(" · "), m.color, false)));
    }
    if (data.actors.length) {
      results.append(heading(t("actors", "Actors")));
      data.actors.forEach((a) => results.append(item(a.url, a.image, a.name,
        a.movies === 1 ? t("actorMovieOne", "1 movie on MovieSpace") : t("actorMovieMany", "{n} movies on MovieSpace").replace("{n}", a.movies), "", true)));
    }
    if (!data.movies.length && !data.actors.length) {
      const none = document.createElement("p");
      none.className = "palette-empty";
      none.textContent = t("nothingFound", "Nothing found for “{q}”. Try another word.").replace("{q}", data.query);
      results.append(none);
    } else {
      move(0);
    }
  }

  function move(index) {
    const items = results.querySelectorAll(".palette-item");
    if (!items.length) return;
    active = (index + items.length) % items.length;
    items.forEach((el, i) => el.classList.toggle("is-active", i === active));
    items[active].scrollIntoView({ block: "nearest" });
  }

  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const q = input.value.trim();
      if (q === lastQuery) return;
      lastQuery = q;
      try {
        const response = await fetch(`${input.dataset.endpoint}?${new URLSearchParams({ q })}`);
        const data = await response.json();
        if (data.query === input.value.trim()) render(data);
      } catch (err) {  }
    }, 140);
  });
  input.addEventListener("keydown", (e) => {
    const items = results.querySelectorAll(".palette-item");
    if (e.key === "ArrowDown") { e.preventDefault(); move(active + 1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); move(active - 1); }
    else if (e.key === "Enter" && items[active]) { e.preventDefault(); window.location.href = items[active].href; }
    else if (e.key === "Escape") { e.preventDefault(); palette.close(); }
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector("[data-to-top]");
  if (!button) return;
  const fill = button.querySelector(".to-top-fill");
  let ticking = false;
  const update = () => {
    ticking = false;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const progress = max > 0 ? Math.min(1, window.scrollY / max) : 0;
    fill.style.strokeDashoffset = String(100 - progress * 100);
    button.classList.toggle("is-visible", window.scrollY > window.innerHeight * 0.6);
  };
  window.addEventListener("scroll", () => {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  window.addEventListener("resize", update);
  button.addEventListener("click", (e) => {
    e.preventDefault();
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    document.querySelector(".brand")?.focus({ preventScroll: true });
  });
  update();
});

document.addEventListener("submit", (event) => {
  const message = event.target.dataset?.confirm;
  if (message && !window.confirm(message)) event.preventDefault();
});
