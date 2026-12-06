/**
 * EIMS Client-side Logic (Vanilla JavaScript)
 */
document.addEventListener("DOMContentLoaded", () => {
    // Basic client readiness hook
});

/**
 * CSRF-aware fetch wrapper: attaches the session CSRF token (rendered as the
 * `csrf-token` meta tag in partials/header.php) to state-changing requests.
 */
window.eimsFetch = function (url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
        const tokenMeta = document.querySelector('meta[name="csrf-token"]');
        const token = tokenMeta ? tokenMeta.getAttribute("content") : "";
        options.headers = Object.assign({}, options.headers, { "X-CSRF-Token": token });
    }
    return fetch(url, options);
};
