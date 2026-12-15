// Wait until the HTML document has been parsed to ensure all toast elements
// are available to be manipulated by JavaScript.
document.addEventListener('DOMContentLoaded', function () {

    // Get all toast elements on the page, which have the class 'toast'.
    const toastElements = document.querySelectorAll('.toast');

    // Loop through each toast element.
    toastElements.forEach(function (toastElement) {

        // For each toast element, create a Bootstrap toast instance.
        const toast = new bootstrap.Toast(toastElement);

        // Display the toast, making it visible to the user.
        toast.show();
    });
});