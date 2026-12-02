<?php
$listado = is_array($listado ?? null) ? $listado : [];
$personas = is_array($listado['personas'] ?? null) ? $listado['personas'] : [];
$total = max(0, (int) ($listado['total'] ?? 0));
$page = max(1, (int) ($listado['page'] ?? 1));
$perPage = max(5, (int) ($listado['per_page'] ?? 20));
$totalPages = max(1, (int) ($listado['total_pages'] ?? 1));

$queryPage = static function (int $destino) use ($perPage): string {
    return '?' . http_build_query([
        'page' => $destino,
        'per_page' => $perPage,
    ]);
};
?>
<div class="content-wrapper">
    <div class="relative w-full px-3 mt-6">
        <header class="gp-page-header">
            <div class="gp-page-header__title">
                <h2 class="text-2xl mb-1">Usuarios en el centro</h2>
                <p class="text-slate-500 text-sm mb-0">
                    Solo cuentan entradas de hoy sin salida. Al cambiar de día se consideran fuera.
                </p>
            </div>
            <div class="gp-view-toolbar">
                <a href="<?= htmlspecialchars(url('/admin')) ?>" class="btn btn-outline-secondary btn-sm">
                    <i class="fas fa-arrow-left me-1" aria-hidden="true"></i> Panel
                </a>
            </div>
        </header>

        <div class="gp-admin-card-panel">
            <p class="gp-admin-kpi__value mb-2"><?= $total ?></p>
            <p class="gp-admin-kpi__meta mb-4">
                <?= $total === 1 ? '1 persona dentro ahora' : $total . ' personas dentro ahora' ?>
            </p>

            <?php if ($personas === []): ?>
                <p class="gp-admin-kpi__meta mb-0">Ahora mismo no hay nadie dentro.</p>
            <?php else: ?>
                <div class="flex justify-between items-center flex-wrap gap-2 mb-3">
                    <p class="text-sm text-slate-500 mb-0">
                        Página <?= $page ?> de <?= $totalPages ?>
                        · <?= $total ?> en total
                    </p>
                    <?php if ($totalPages > 1): ?>
                        <nav aria-label="Paginación de usuarios en el centro">
                            <ul class="pagination pagination-sm mb-0">
                                <li class="page-item<?= $page <= 1 ? ' disabled' : '' ?>">
                                    <a class="page-link" href="<?= $page > 1 ? htmlspecialchars($queryPage($page - 1)) : '#' ?>">Anterior</a>
                                </li>
                                <?php
                                $start = max(1, $page - 2);
                                $end = min($totalPages, $page + 2);
                                for ($p = $start; $p <= $end; ++$p):
                                ?>
                                    <li class="page-item<?= $p === $page ? ' active' : '' ?>">
                                        <a class="page-link" href="<?= htmlspecialchars($queryPage($p)) ?>"><?= $p ?></a>
                                    </li>
                                <?php endfor; ?>
                                <li class="page-item<?= $page >= $totalPages ? ' disabled' : '' ?>">
                                    <a class="page-link" href="<?= $page < $totalPages ? htmlspecialchars($queryPage($page + 1)) : '#' ?>">Siguiente</a>
                                </li>
                            </ul>
                        </nav>
                    <?php endif; ?>
                </div>

                <ul class="gp-dentro-lista">
                    <?php foreach ($personas as $persona): ?>
                        <?php
                        $desde = (string) ($persona['desde'] ?? '');
                        $desdeTxt = $desde !== '' ? date('d/m/Y H:i', strtotime($desde)) : '';
                        ?>
                        <li>
                            <span class="gp-dentro-lista__name"><?= htmlspecialchars((string) ($persona['nombre'] ?? 'Socio')) ?></span>
                            <?php if ($desdeTxt !== ''): ?>
                                <span class="gp-dentro-lista__meta">dentro desde <?= htmlspecialchars($desdeTxt) ?></span>
                            <?php endif; ?>
                        </li>
                    <?php endforeach; ?>
                </ul>
            <?php endif; ?>
        </div>
    </div>
</div>
