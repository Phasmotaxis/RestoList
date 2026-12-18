<?php

declare(strict_types=1);

namespace App\Services;

use App\Core\Database;
use App\Core\Session;
use App\Middleware\RoleMiddleware;

/**
 * Resolves which venues an authenticated operations user may manage.
 */
class VenueAccess
{
    public static function venuesForUser(string $userId, int $roleMask, string $primaryTenantId): array
    {
        if (($roleMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            return Database::executeQuery(
                'SELECT id, name, subdomain, is_active FROM tenants ORDER BY name ASC'
            )->fetchAll();
        }

        $ids = [];
        if ($primaryTenantId !== '') {
            $ids[$primaryTenantId] = true;
        }
        try {
            $rows = Database::executeQuery(
                'SELECT org_id FROM admin_venues WHERE user_id = :uid',
                ['uid' => $userId]
            )->fetchAll();
            foreach ($rows as $row) {
                $ids[(string) $row['org_id']] = true;
            }
        } catch (\Throwable $e) {
            // Table absent before migration: primary venue only.
        }
        if ($ids === []) {
            return [];
        }
        $placeholders = implode(',', array_fill(0, count($ids), '?'));
        $stmt = Database::getConnection()->prepare(
            "SELECT id, name, subdomain, is_active FROM tenants WHERE id IN ({$placeholders}) ORDER BY name ASC"
        );
        $stmt->execute(array_keys($ids));
        return $stmt->fetchAll();
    }

    public static function canAccess(string $orgId): bool
    {
        $userId = (string) (Session::get('user_id') ?? '');
        $roleMask = (int) (Session::get('role_mask') ?? 0);
        if (($roleMask & RoleMiddleware::ROLE_SUPERADMIN) === RoleMiddleware::ROLE_SUPERADMIN) {
            return true;
        }
        if ($userId === '' || $orgId === '') {
            return false;
        }
        if ((string) (Session::get('tenant_id') ?? '') === $orgId) {
            return true;
        }
        try {
            $row = Database::executeQuery(
                'SELECT 1 AS ok FROM admin_venues WHERE user_id = :uid AND org_id = :org',
                ['uid' => $userId, 'org' => $orgId]
            )->fetch();
            return (bool) $row;
        } catch (\Throwable $e) {
            return false;
        }
    }

    public static function switchTo(string $orgId): bool
    {
        if (!self::canAccess($orgId)) {
            return false;
        }
        $tenant = Database::executeQuery(
            'SELECT id, name FROM tenants WHERE id = :id',
            ['id' => $orgId]
        )->fetch();
        if (!$tenant) {
            return false;
        }
        Session::set('tenant_id', $tenant['id']);
        Session::set('org_id', $tenant['id']);
        Session::set('tenant_name', $tenant['name']);
        return true;
    }
}
