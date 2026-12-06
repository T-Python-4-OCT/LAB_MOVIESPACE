
const gallery = document.querySelector('.gallery-slider');

if (gallery) {
    let isDragging = false;
    let startX = 0;
    let scrollStart = 0;

    gallery.addEventListener('mousedown', function(event) {
        isDragging = true;
        startX = event.pageX;
        scrollStart = gallery.scrollLeft;
    });

    gallery.addEventListener('mouseleave', function() {
        isDragging = false;
    });

    gallery.addEventListener('mouseup', function() {
        isDragging = false;
    });

    gallery.addEventListener('mousemove', function(event) {
        if (!isDragging) return;

        event.preventDefault();

        const distance = event.pageX - startX;
        gallery.scrollLeft = scrollStart - distance;
    });
}

