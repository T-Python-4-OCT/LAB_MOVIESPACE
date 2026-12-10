
document.querySelectorAll('input[type="file"]').forEach((input) => {
    const preview = document.createElement("img");

    preview.className = "upload-preview";
    preview.alt = "Selected image preview";
    preview.hidden = true;

    input.insertAdjacentElement("afterend", preview);

    input.addEventListener("change", () => {
        const file = input.files[0];

        if (!file || !file.type.startsWith("image/")) {
            preview.removeAttribute("src");
            preview.hidden = true;
            return;
        }

        const reader = new FileReader();

        reader.addEventListener("load", () => {
            preview.src = reader.result;
            preview.hidden = false;
        });

        reader.readAsDataURL(file);
    });
});


const ratingStars = document.querySelector("#rating-stars");

if (ratingStars) {
    const stars = [...ratingStars.querySelectorAll(".rating-star")];
    const face = document.querySelector("#rating-face");
    const value = document.querySelector("#rating-value");
    const description = document.querySelector("#rating-description");

    const moods = {
        0: ["😶", "How did this movie make you feel?"],
        1: ["😢", "Very disappointing"],
        2: ["🙁", "Disappointing"],
        3: ["😐", "It was okay"],
        4: ["🙂", "Really good!"],
        5: ["😄", "Absolutely amazing!"],
    };

    let selected = Number(
        ratingStars.querySelector("input:checked")?.value || 0
    );

    function updateRating(rating) {
        stars.forEach((star) => {
            const input = star.querySelector("input");
            star.classList.toggle(
                "is-active",
                Number(input.value) <= rating
            );
        });

        face.textContent = moods[rating][0];
        description.textContent = moods[rating][1];
        value.textContent = rating ? `${rating} / 5` : "Select a rating";
    }

    stars.forEach((star) => {
        const input = star.querySelector("input");

        star.addEventListener("click", () => {
            input.checked = true;
            selected = Number(input.value);
            updateRating(selected);
        });

        star.addEventListener("mouseenter", () => {
            updateRating(Number(input.value));
        });

        input.addEventListener("change", () => {
            selected = Number(input.value);
            updateRating(selected);
        });
    });

    ratingStars.addEventListener("mouseleave", () => {
        updateRating(selected);
    });

    updateRating(selected);
}
