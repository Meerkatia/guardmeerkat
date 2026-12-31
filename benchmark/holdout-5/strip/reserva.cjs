const A = 'reserva';
// No renames by hand are needed.
module.exports = {
  APPS: { reserva: 'iamasters-academy_reserva-ya-practicas' },
  DROP: [/\.md$/i, /^\.git\//],
  EDITS: [
    [A, /^package(-lock)?\.json$/, 'reserva-ya-practicas', 'reserva-ya'],
    [A, /^package\.json$/, /"description": "[^"\n]*"/, '"description": "App de reservas para un estudio de yoga."'],
    [A, /^app\/layout\.js$/, 'estudio de yoga (prácticas)', 'estudio de yoga'],
    [A, /^app\/layout\.js$/, /^ *<p className="aviso">App de prácticas[^\n]*$/m, ''],
    [A, /^app\/api\/facturas\/\[id\]\/route\.js$/, ' (datos inventados)', ''],
    [A, /^lib\/stripe\.js$/, ' (la de modo prueba)', ''],
    [A, /^supabase\/datos-de-ejemplo\.sql$/, ' (inventada)', ''],
  ],
};
