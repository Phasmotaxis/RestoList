<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Core\Database;
use App\Core\Request;
use App\Core\Response;
use App\Core\Session;

/**
 * Customer Controller: Diner-facing portal entry points (Userspace 3).
 *
 * Only the routes registered in the gateway are served here: the portal
 * index (delegated to discovery) and the authenticated diner dashboard.
 */
class CustomerController
{
    /**
     * Customer portal index: Delegates to discovery.
     */
    public function index(Request $request, Response $response): void
    {
        (new DiscoveryController())->index($request, $response);
    }

    /**
     * Customer dashboard / profile view.
     */
    public function dashboard(Request $request, Response $response): void
    {
        $customerId = trim((string) (Session::get('user_id') ?? ''));
        if ($customerId === '') {
            $response->redirect(\App\Core\Request::url('/login'));
            return;
        }
        $pdo = Database::getConnection();

        $resStmt = $pdo->prepare('SELECT r.*, t.name as restaurant_name FROM reservations r INNER JOIN tenants t ON r.org_id = t.id WHERE r.customer_id = :cid ORDER BY r.start_at DESC LIMIT 10');
        $resStmt->execute([':cid' => $customerId]);
        $reservations = $resStmt->fetchAll() ?: [];

        $title = 'Diner Dashboard - EIMS';
        require_once __DIR__ . '/../Views/customer/dashboard.php';
    }
}
