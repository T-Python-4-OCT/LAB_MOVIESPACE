if (document.getElementById("gallery-modal")) {
    const galleryModal = document.getElementById("gallery-modal");
    const galleryImage = document.getElementById("gallery-current-image");
    const galleryCounter = document.getElementById("gallery-counter");
    const thumbnails = document.querySelectorAll(".gallery-thumbnail");
    const galleryLinks = document.querySelectorAll(".gallery-link");
    const images = Array.from(thumbnails).map(
        item => item.querySelector("img").src
    );
    let currentIndex = 0;
    let previousOverflow = "";
    function showImage(index) {
        if (!images.length) return;
        currentIndex = (index + images.length) % images.length;
        galleryImage.src = images[currentIndex];
        galleryCounter.textContent =
            `${currentIndex + 1} / ${images.length}`;
        thumbnails.forEach((item, i) => {
            item.classList.toggle(
                "active",
                i === currentIndex
            );
            item.setAttribute(
                "aria-pressed",
                i === currentIndex
            );
        });
        const strip = thumbnails[currentIndex].parentElement;
        const thumb = thumbnails[currentIndex];
        const bounds = strip.getBoundingClientRect();
        const rect = thumb.getBoundingClientRect();
        if (rect.left < bounds.left) strip.scrollLeft -= bounds.left - rect.left;
        if (rect.right > bounds.right) strip.scrollLeft += rect.right - bounds.right;
    }
    function openGallery(index) {
        if (!images.length) return;
        if (!galleryModal.open) {
            previousOverflow = document.body.style.overflow;
            galleryModal.showModal();
            document.body.style.overflow = "hidden";
        }
        showImage(index);
    }
    function closeGallery() {
        galleryModal.close();
    }
    function changeImage(direction) {
        showImage(currentIndex + direction);
    }
    thumbnails.forEach((thumbnail, index) => {
        thumbnail.addEventListener("click", () => {
            showImage(index);
        });
    });
    galleryLinks.forEach(link => {
        link.addEventListener("click", event => {
            const index = images.indexOf(link.href);
            if (index !== -1) {
                event.preventDefault();
                openGallery(index);
            }
        });
    });
    document.addEventListener("keydown", event => {
        if (!galleryModal.open) return;
        if (event.key === "ArrowRight") {
            event.preventDefault();
            changeImage(1);
        }
        if (event.key === "ArrowLeft") {
            event.preventDefault();
            changeImage(-1);
        }
    });
    galleryModal.addEventListener("click", event => {
        if (event.target !== galleryModal) return;
        const rect = galleryModal.getBoundingClientRect();
        if (event.clientX < rect.left ||
            event.clientX > rect.right ||
            event.clientY < rect.top ||
            event.clientY > rect.bottom) {
            closeGallery();
        }
    });
    galleryModal.addEventListener("close", () => {
        document.body.style.overflow = previousOverflow;
    });
    galleryModal.querySelector('.gallery-close').addEventListener('click', closeGallery);
    galleryModal.querySelector('.gallery-prev').addEventListener('click', () => changeImage(-1));
    galleryModal.querySelector('.gallery-next').addEventListener('click', () => changeImage(1));
}
