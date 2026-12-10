(() => {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduceMotion || !("IntersectionObserver" in window)) {
    return;
  }

  const revealItems = document.querySelectorAll(
    ".hero-copy, .hero-art, .section-block, .movie-card, .actor-card, .review-card, " +
      ".detail-poster, .detail-copy, .detail-gallery, .review-detail-section, " +
      ".form-intro, .edit-form, .gallery-manager, .actor-profile, .confirm-card"
  );
  if (!revealItems.length) {
    return;
  }

  const observer = new IntersectionObserver(
    (entries, currentObserver) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          currentObserver.unobserve(entry.target);
        }
      });
    },
    { rootMargin: "0px 0px -36px 0px", threshold: 0.08 }
  );

  revealItems.forEach((item, index) => {
    item.classList.add("motion-reveal");
    item.style.setProperty("--reveal-delay", `${Math.min(index % 4, 3) * 55}ms`);
    observer.observe(item);
  });
  document.documentElement.classList.add("motion-ready");
})();
