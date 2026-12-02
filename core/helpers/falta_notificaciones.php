<?php

declare(strict_types=1);

require_once __DIR__ . '/mail_smtp.php';
require_once __DIR__ . '/url.php';
require_once __DIR__ . '/horario_centro.php';

/**
 * Correo de apoyo cuando un socio llega a 3 faltas de asistencia.
 */
function gp_falta_notificar_tercera(int $clienteId): void
{
    if ($clienteId <= 0) {
        return;
    }

    require_once dirname(__DIR__, 2) . '/app/modelos/database.php';
    $db = BasedeDatos::Conectar();
    $st = $db->prepare(
        'SELECT u.email, u.nombre, u.apellido1
         FROM clientes c
         INNER JOIN usuarios u ON u.id = c.usuario_id
         WHERE c.id = ?
         LIMIT 1'
    );
    $st->execute([$clienteId]);
    $row = $st->fetch(PDO::FETCH_ASSOC);
    if (!is_array($row)) {
        return;
    }

    $email = trim((string) ($row['email'] ?? ''));
    if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        error_log('[Spartum faltas] sin email válido para cliente_id=' . $clienteId);

        return;
    }

    $nombre = trim((string) ($row['nombre'] ?? '') . ' ' . (string) ($row['apellido1'] ?? ''));
    if ($nombre === '') {
        $nombre = 'socio/a';
    }

    $contacto = url('/contacto');
    $faltas = url('/usuario/faltas');
    $centroMail = gp_centro_email();
    $centroTel = gp_centro_telefono();

    $asunto = '¿Todo bien? Queremos ayudarte desde Spartum';
    $html = '<p>Hola ' . htmlspecialchars($nombre, ENT_QUOTES, 'UTF-8') . ',</p>'
        . '<p>Hemos registrado <strong>3 faltas de asistencia</strong> en tus clases. '
        . 'Solo queremos comprobar si necesitas algo: cambiar de horario, pausar el plan, '
        . 'hablar con el equipo o cualquier otra ayuda.</p>'
        . '<p>Puedes revisar tus faltas aquí: '
        . '<a href="' . htmlspecialchars($faltas, ENT_QUOTES, 'UTF-8') . '">Ver tus faltas</a>.</p>'
        . '<p>Si quieres que te echemos una mano, escríbenos desde '
        . '<a href="' . htmlspecialchars($contacto, ENT_QUOTES, 'UTF-8') . '">Contacto</a>';
    if ($centroMail !== '') {
        $html .= ' o en <a href="mailto:' . htmlspecialchars($centroMail, ENT_QUOTES, 'UTF-8') . '">'
            . htmlspecialchars($centroMail, ENT_QUOTES, 'UTF-8') . '</a>';
    }
    if ($centroTel !== '') {
        $html .= ' · tel. ' . htmlspecialchars($centroTel, ENT_QUOTES, 'UTF-8');
    }
    $html .= '.</p><p>— Equipo Spartum</p>';

    $text = "Hola {$nombre},\n\n"
        . "Hemos registrado 3 faltas de asistencia en tus clases. "
        . "Solo queremos comprobar si necesitas algo (horario, plan, o hablar con el equipo).\n\n"
        . "Tus faltas: {$faltas}\n"
        . "Contacto: {$contacto}\n";
    if ($centroMail !== '') {
        $text .= "Email: {$centroMail}\n";
    }
    if ($centroTel !== '') {
        $text .= "Teléfono: {$centroTel}\n";
    }
    $text .= "\n— Equipo Spartum\n";

    $err = null;
    if (!gp_mail_send($email, $asunto, $html, $text, $err)) {
        error_log('[Spartum faltas] correo 3.ª falta no enviado a ' . $email . ': ' . (string) $err);
    }
}
