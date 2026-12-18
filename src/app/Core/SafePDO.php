<?php

declare(strict_types=1);

namespace App\Core;

use PDO;
use PDOStatement;

/**
 * PDO subclass that transparently repairs named-parameter usage that native
 * prepares (ATTR_EMULATE_PREPARES=false) reject with SQLSTATE HY093:
 *
 *  - Parameter keys passed with a leading colon (':id' => ...) are normalized.
 *  - Duplicate named placeholders in one statement (e.g. "id = :id OR
 *    subdomain = :id") are expanded into unique placeholders and the supplied
 *    parameter value is bound to each variant.
 *  - Named parameters that have no matching placeholder are dropped so extra
 *    keys cannot trigger HY093.
 *
 * Positional (?) parameters are passed through untouched.
 */
class SafePDO extends PDO
{
    /**
     * True when this connection IS the SQLite write-through replica. Replica
     * statements must not be mirrored again (no replication loops).
     */
    public bool $isMirrorReplica = false;

    /**
     * Prepare a statement, expanding duplicate named placeholders when needed.
     *
     * @param string $query SQL query.
     * @param array<int, mixed> $options Driver options.
     *
     * @return PDOStatement|false
     */
    public function prepare($query, $options = []): PDOStatement|false
    {
        $stmt = parent::prepare(self::expandDuplicatePlaceholders($query), $options);

        if ($stmt instanceof SafePDOStatement) {
            $stmt->paramGroups = self::$lastParamGroups;
            $stmt->placeholderNames = self::$lastPlaceholderNames;
            $stmt->ownerPdo = $this;
        }

        return $stmt;
    }

    /**
     * Execute a statement directly, mirroring writes to the SQLite replica.
     *
     * @param string $statement SQL statement.
     *
     * @return int|false
     */
    public function exec($statement): int|false
    {
        $result = parent::exec($statement);
        if ($result !== false && !$this->isMirrorReplica) {
            Database::replicateWrite((string) $statement, []);
        }
        return $result;
    }

    /** @var array<string, list<string>> Placeholder groups for the most recent prepare() call. */
    private static array $lastParamGroups = [];

    /** @var list<string> Placeholder names present in the most recent prepared SQL. */
    private static array $lastPlaceholderNames = [];

    /**
     * Rewrite duplicate :name placeholders into unique names and record the
     * mapping so SafePDOStatement::execute() can fan one parameter out.
     */
    private static function expandDuplicatePlaceholders(string $sql): string
    {
        self::$lastParamGroups = [];
        self::$lastPlaceholderNames = [];

        if (!preg_match_all('/(?<![:\w$]):([A-Za-z_][A-Za-z0-9_]*)/', $sql, $matches, PREG_OFFSET_CAPTURE)) {
            return $sql;
        }

        $names = array_map(static fn (array $m): string => $m[0], $matches[1]);
        $counts = array_count_values($names);
        self::$lastPlaceholderNames = array_values(array_unique($names));

        $hasDuplicates = false;
        foreach ($counts as $count) {
            if ($count > 1) {
                $hasDuplicates = true;
                break;
            }
        }
        if (!$hasDuplicates) {
            return $sql;
        }

        $groups = [];
        $seen = [];
        $rewritten = '';
        $cursor = 0;

        foreach ($matches[0] as $i => $tokenMatch) {
            $token = $tokenMatch[0];
            $offset = $tokenMatch[1];
            $name = $names[$i];

            $rewritten .= substr($sql, $cursor, $offset - $cursor);
            $cursor = $offset + strlen($token);

            $groups[$name][] = $name;
            $variant = $name;
            if (isset($seen[$name])) {
                $variant = $name . '__dup' . $seen[$name];
                $groups[$name][] = $variant;
                $token = ':' . $variant;
            }
            $seen[$name] = ($seen[$name] ?? 0) + 1;

            $rewritten .= $token;
        }
        $rewritten .= substr($sql, $cursor);

        self::$lastParamGroups = $groups;

        return $rewritten;
    }
}

/**
 * Statement class used by SafePDO. Normalizes named-parameter keys and fans
 * values out across expanded duplicate placeholders.
 */
class SafePDOStatement extends PDOStatement
{
    /** @var array<string, list<string>> */
    public array $paramGroups = [];

    /** @var list<string> */
    public array $placeholderNames = [];

    /** Connection that prepared this statement (for write mirroring). */
    public ?SafePDO $ownerPdo = null;

    protected function __construct()
    {
    }

    /**
     * Execute the statement, normalizing parameter keys for native prepares.
     *
     * @param array<int|string, mixed>|null $params
     *
     * @return bool
     */
    public function execute($params = null): bool
    {
        if (is_array($params) && $params !== [] && array_is_list($params) === false) {
            $normalized = [];
            foreach ($params as $key => $value) {
                $name = is_string($key) && str_starts_with($key, ':') ? substr($key, 1) : $key;
                if (!is_string($name)) {
                    $normalized[$key] = $value;
                    continue;
                }
                if ($this->placeholderNames !== [] && !in_array($name, $this->placeholderNames, true) && !isset($this->paramGroups[$name])) {
                    continue; // No matching placeholder: drop to avoid HY093.
                }
                $targets = $this->paramGroups[$name] ?? [$name];
                foreach ($targets as $target) {
                    $normalized[$target] = $value;
                }
            }
            $params = $normalized;
        }

        $ok = parent::execute($params);

        if ($ok && $this->ownerPdo !== null && !$this->ownerPdo->isMirrorReplica) {
            Database::replicateWrite($this->queryString, is_array($params) ? $params : null);
        }

        return $ok;
    }
}
