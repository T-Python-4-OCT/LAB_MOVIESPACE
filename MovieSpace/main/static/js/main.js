document.querySelectorAll(".slider").forEach((slider) => {
    const track = slider.querySelector(".slider-track");
    const images = [...slider.querySelectorAll(".slider-image")];
    const thumbs = [...slider.querySelectorAll(".slider-thumb")];
    const count = slider.querySelector(".slider-count");
    let current = 0;
    let target = null;
    let scrollTimer;

    const update = () => {
        count.textContent = `${current + 1} / ${images.length}`;
        thumbs.forEach((thumb, index) => thumb.classList.toggle("is-active", index === current));
    };

    const show = (index) => {
        current = (index + images.length) % images.length;
        target = current;
        track.scrollTo({ left: track.clientWidth * current });
        update();
    };

    slider.querySelector(".slider-prev").addEventListener("click", () => show(current - 1));
    slider.querySelector(".slider-next").addEventListener("click", () => show(current + 1));
    thumbs.forEach((thumb, index) => thumb.addEventListener("click", () => show(index)));

    track.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight") show(current + 1);
        if (event.key === "ArrowLeft") show(current - 1);
    });

    track.addEventListener("scroll", () => {
        clearTimeout(scrollTimer);
        scrollTimer = setTimeout(() => {
            const index = Math.round(track.scrollLeft / track.clientWidth);
            if (target !== null) {
                if (index === target) target = null;
                return;
            }
            current = index;
            update();
        }, 150);
    });

    ["wheel", "touchstart", "pointerdown"].forEach((type) => {
        track.addEventListener(type, () => {
            target = null;
        }, { passive: true });
    });

    update();
});

const castList = document.querySelector("#id_cast");

if (castList) {
    const picker = document.createElement("div");
    picker.className = "cast-picker";

    const box = document.createElement("div");
    box.className = "cast-box";

    const chips = document.createElement("div");
    chips.className = "cast-chips";

    const search = document.createElement("input");
    search.type = "search";
    search.className = "cast-search";
    search.placeholder = "Search or pick actors";
    search.autocomplete = "off";

    const dropdown = document.createElement("div");
    dropdown.className = "cast-dropdown";
    dropdown.hidden = true;

    const noMatch = document.createElement("p");
    noMatch.className = "cast-empty";
    noMatch.textContent = "No actors match your search.";
    noMatch.hidden = true;

    castList.before(picker);
    box.append(chips, search);
    dropdown.append(castList, noMatch);
    picker.append(box, dropdown);

    const options = [...castList.querySelectorAll("label")];

    const renderChips = () => {
        const checked = options.filter((label) => label.querySelector("input").checked);
        chips.replaceChildren(...checked.map((label) => {
            const chip = document.createElement("button");
            chip.type = "button";
            chip.className = "cast-chip";
            chip.textContent = label.textContent.trim();
            chip.setAttribute("aria-label", `Remove ${chip.textContent}`);
            chip.addEventListener("click", (event) => {
                event.stopPropagation();
                label.querySelector("input").checked = false;
                renderChips();
            });
            return chip;
        }));
    };

    const filter = () => {
        const query = search.value.trim().toLowerCase();
        let shown = 0;
        options.forEach((label) => {
            const match = label.textContent.toLowerCase().includes(query);
            label.parentElement.hidden = !match;
            if (match) shown += 1;
        });
        noMatch.hidden = shown > 0;
    };

    const open = () => {
        dropdown.hidden = false;
    };

    const close = () => {
        dropdown.hidden = true;
    };

    search.addEventListener("focus", open);
    search.addEventListener("input", () => {
        filter();
        open();
    });

    search.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            event.preventDefault();
            const first = options.find((label) => !label.parentElement.hidden);
            if (first) {
                const checkbox = first.querySelector("input");
                checkbox.checked = !checkbox.checked;
                search.value = "";
                filter();
                renderChips();
            }
        }
        if (event.key === "Escape" || event.key === "Tab") close();
    });

    box.addEventListener("click", () => {
        search.focus();
        open();
    });

    castList.addEventListener("change", renderChips);

    document.addEventListener("click", (event) => {
        if (!picker.contains(event.target)) close();
    });

    renderChips();
}

document.querySelectorAll('form input[type="file"]').forEach((input) => {
    const preview = document.createElement("div");
    preview.className = "image-preview";
    const caption = document.createElement("p");
    caption.className = "image-preview-caption";
    const pictures = document.createElement("div");
    pictures.className = "image-preview-pictures";
    preview.append(caption, pictures);
    input.after(preview);

    const currentLink = input.parentElement.querySelector('a[href*="/media/"]');

    const showImages = (urls, text) => {
        pictures.replaceChildren(...urls.map((url) => {
            const image = document.createElement("img");
            image.src = url;
            image.alt = "";
            return image;
        }));
        caption.textContent = text;
        preview.hidden = urls.length === 0;
    };

    const showCurrent = () => {
        if (currentLink) {
            showImages([currentLink.href], "Current image");
        } else {
            showImages([], "");
        }
    };

    input.addEventListener("change", () => {
        const files = [...input.files];
        if (!files.length) {
            showCurrent();
            return;
        }
        const text = files.length > 1 ? `Preview of ${files.length} images (not saved yet)` : "Preview (not saved yet)";
        showImages(files.map((file) => URL.createObjectURL(file)), text);
    });

    showCurrent();
});
