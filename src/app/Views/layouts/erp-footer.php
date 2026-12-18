<?php

declare(strict_types=1);

use App\Core\Request;
?>
</main>
<footer class="site-footer">
    <div class="footer-inner">
        <span>Panlasang Pinoy Console</span>
        <div class="footer-links">
            <a href="<?= htmlspecialchars(Request::url('/restaurants'), ENT_QUOTES, 'UTF-8') ?>">Public directory</a>
            <a href="<?= htmlspecialchars(Request::url('/admin/dashboard'), ENT_QUOTES, 'UTF-8') ?>">Operations dashboard</a>
        </div>
    </div>
</footer>
</body>
</html>
