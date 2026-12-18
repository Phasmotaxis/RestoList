<?php

declare(strict_types=1);

use App\Core\Request;
use App\Core\Session;
?>
</main>
<footer class="site-footer">
    <div class="footer-inner">
        <span>&copy; <?= date('Y') ?> Panlasang Pinoy. Independent dining reservations.</span>
        <div class="footer-links">
            <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Venue directory</a>
            <a href="<?= htmlspecialchars(Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Staff sign in</a>
            <a href="<?= htmlspecialchars(Request::url('/sitemap.xml'), ENT_QUOTES, 'UTF-8') ?>">Sitemap</a>
        </div>
    </div>
</footer>
<div class="drawer-backdrop" id="lookup-drawer" hidden>
    <aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="lookup-title">
        <div class="drawer-head">
            <h2 id="lookup-title">Lookup reservation</h2>
            <button type="button" class="btn btn-ghost btn-sm" data-drawer-close>Close</button>
        </div>
        <p class="muted small">Enter your booking reference and the email used to reserve.</p>
        <form id="lookup-form" data-lookup-form>
            <?= Session::csrfField() ?>
            <div class="field">
                <label for="lookup-ref">Booking reference</label>
                <input id="lookup-ref" name="ref" required autocomplete="off">
            </div>
            <div class="field">
                <label for="lookup-email">Email address</label>
                <input id="lookup-email" type="email" name="email" required autocomplete="email">
            </div>
            <button type="submit" class="btn btn-block">Find booking</button>
        </form>
        <div id="lookup-result" class="hidden" aria-live="polite"></div>
    </aside>
</div>
</body>
</html>
