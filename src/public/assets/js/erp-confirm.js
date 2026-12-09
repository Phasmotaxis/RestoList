/**
 * EIMS ERP confirm-dialog helper (B2B shell only).
 * Intercepts submit on any <form data-confirm="message"> and runs window.confirm,
 * replacing former inline onsubmit/onclick handlers under the strict CSP.
 */
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const message = form.getAttribute("data-confirm");
            if (message && !window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
});
