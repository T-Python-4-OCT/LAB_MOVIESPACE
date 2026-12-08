document.querySelectorAll('.toast-alert').forEach(toast => {
    const closeButton = toast.querySelector('.toast-close');
    function closeToast() {
        if (toast.classList.contains('toast-hide')) {
            return;
        }
        toast.classList.add('toast-hide');
        setTimeout(() => toast.remove(), 300);
    }
    closeButton.addEventListener('click', closeToast);
    setTimeout(closeToast, 5000);
});
