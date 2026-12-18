    </main>
    <?php
    // Guest concierge drawer: shown to anonymous diners and customer-role
    // users only (staff/admin portals keep a clean chrome).
    require_once __DIR__ . '/../../Core/Session.php';
    require_once __DIR__ . '/../../Middleware/RoleMiddleware.php';

    use App\Core\Session;
    use App\Middleware\RoleMiddleware;

    $footerMask = (int) (Session::get('role_mask') ?? 0);
    $isStaffPortal = ($footerMask & (RoleMiddleware::ROLE_SUPERADMIN | RoleMiddleware::ROLE_ADMIN | RoleMiddleware::ROLE_FRONTOFHOUSE | RoleMiddleware::ROLE_KITCHEN)) !== 0;
    $showConcierge = !$isStaffPortal;
    ?>
    <footer class="site-footer">
        <div class="container ref-footer">
            <div class="ref-footer-top">
                <div>
                    <a class="ref-mark footer-brand" href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>">
                        <span class="mark-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor"><path d="M12 1.5l2.7 7.8 7.8 2.7-7.8 2.7L12 22.5l-2.7-7.8-7.8-2.7 7.8-2.7z"/></svg></span>
                        <span>PANLASANG PINOY</span>
                    </a>
                    <p class="footer-note">Lasang Pinoy. Sarap Pinoy. Sama-sama. &middot; <?= htmlspecialchars(\App\Core\Config::get('system.short_name', 'Panlasang Pinoy'), ENT_QUOTES, 'UTF-8') ?></p>
                </div>
                <div class="ref-footer-links">
                    <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Explore restaurants</a>
                    <a href="<?= htmlspecialchars(\App\Core\Request::url('/'), ENT_QUOTES, 'UTF-8') ?>#about">About Panlasang Pinoy</a>
                    <a href="<?= htmlspecialchars(\App\Core\Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Book a table</a>
                    <?php if ($showConcierge): ?>
                        <button type="button" class="ref-footer-link-btn" data-concierge-open>Ask the dining assistant</button>
                        <button type="button" class="ref-footer-link-btn" data-booking-lookup-open>Find my booking</button>
                    <?php endif; ?>
                    <?php if ($showConcierge): ?>
                        <!-- Mobile/tablet: rendered as a static footer link (see app.css
                             @media max-width:900px). Desktop: fixed floating pill. -->
                        <button type="button" class="guest-chat-launch" data-concierge-open aria-label="Open dining assistant">&#10022; Ask us</button>
                    <?php endif; ?>
                    <a href="<?= htmlspecialchars(\App\Core\Request::url('/login'), ENT_QUOTES, 'UTF-8') ?>">Staff &amp; admin sign in</a>
                </div>
            </div>
            <div class="ref-footer-bottom">
                <span>&copy; 2026 <?= htmlspecialchars(\App\Core\Config::get('system.short_name', 'Panlasang Pinoy'), ENT_QUOTES, 'UTF-8') ?> &middot; Cavite State University &middot; DCIT24 Information Management</span>
                <span>Thoughtfully made for diners and restaurants.</span>
            </div>
        </div>
    </footer>

    <?php if ($showConcierge): ?>
    <!-- Guest booking lookup modal (progressive enhancement, CSP-safe) -->
    <div class="modalback hidden" id="booking-lookup-modal" data-modal>
        <div class="modal" role="dialog" aria-modal="true" aria-labelledby="booking-lookup-title">
            <div class="modalhead">
                <div>
                    <div class="eyebrow">Guest access</div>
                    <h2 id="booking-lookup-title">Find your reservation</h2>
                    <p class="small muted">No password needed. Use your booking reference and the email used at booking.</p>
                </div>
                <button type="button" class="close" data-modal-close aria-label="Close">&times;</button>
            </div>
            <form id="booking-lookup-form">
                <div class="formgroup">
                    <label for="lookup-ref">Booking reference</label>
                    <input id="lookup-ref" name="ref" required placeholder="e.g. your booking ID" autocomplete="off">
                </div>
                <div class="formgroup">
                    <label for="lookup-email">Email address used for booking</label>
                    <input id="lookup-email" name="email" type="email" required placeholder="you@example.com" autocomplete="email">
                </div>
                <div id="booking-lookup-result" class="notice hidden" role="status"></div>
                <div class="guest-booking-actions">
                    <button type="submit" class="btn">Find reservation</button>
                    <button type="button" class="btn secondary" data-modal-close>Close</button>
                </div>
            </form>
        </div>
    </div>

    <!-- Guest concierge drawer -->
    <section class="guest-chat-panel" id="guest-chat-panel" hidden aria-label="Dining assistant">
        <div class="guest-chat-head">
            <strong>Panlasang Pinoy Dining Assistant</strong>
            <div class="guest-chat-head-actions">
                <button type="button" class="guest-chat-clear" data-concierge-clear aria-label="Clear conversation">Clear</button>
                <button type="button" data-concierge-close aria-label="Close assistant">&times;</button>
            </div>
        </div>
        <div class="guest-chat-messages" id="guest-chat-messages">
            <p class="bot-message bot-greeting">Hello! Ask me about reservations, menus, cancellations, waitlists, or dietary notes.</p>
        </div>
        <form class="guest-chat-form" id="guest-chat-form">
            <input id="guest-chat-input" name="message" placeholder="Type your question..." aria-label="Your question" autocomplete="off" required>
            <button type="submit">Send</button>
        </form>
    </section>
    <?php endif; ?>
</body>
</html>
