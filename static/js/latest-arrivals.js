document.addEventListener('DOMContentLoaded', function () {
    const track = document.querySelector('.carousel-track');
    const prevButton = document.querySelector('.wax-carousel-prev');
    const nextButton = document.querySelector('.wax-carousel-next');

    // Exit if the carousel is not present.
    if (!track || !prevButton || !nextButton) {
        return;
    }

    // Scroll backwards through the carousel.
    prevButton.addEventListener('click', function () {
        track.scrollBy({
            left: -track.clientWidth
        });
    });

    // Scroll forwards through the carousel.
    nextButton.addEventListener('click', function () {
        track.scrollBy({
            left: track.clientWidth
        });
    });

    // Disable navigation buttons when the scroll limit is reached.
    function updateButtons() {
        prevButton.disabled = track.scrollLeft <= 1;
        // This was adapted from "A Scrollable Carousel with Buttons — Raghav
        // Velan" - https://raghavvelan.medium.com/a-scrollable-carousel-with-
        // buttons-40b8de20669c?utm_source=chatgpt.com - see Readme for more
        // info.
        nextButton.disabled =
            track.scrollLeft + track.clientWidth >= track.scrollWidth - 1;
    }

    // Update navigation buttons when scrolling or resizing.
    track.addEventListener('scroll', updateButtons);
    window.addEventListener('resize', updateButtons);

    // Set the initial button states.
    updateButtons();
});