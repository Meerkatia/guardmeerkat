// After the run, by hand:
//   mv copies/vulnapp/seed/northgate.py copies/vulnapp/seed/stonegate.py
//   mv copies/vulnapp/compose/northgate.yml copies/vulnapp/compose/stonegate.yml
// The product is renamed Northgate -> Stonegate (same length: the generated protobuf descriptor holds length-prefixed names).
const { execFileSync } = require('child_process');
const A = 'vulnapp';
const ALL = /^[\s\S]+$/;
const blank = (s) => s.replace(/[^\n]/g, '');
const FOOTER = 'Training environment by TMHSDigital/Vulnerable-Application. Intentionally vulnerable. Never expose to a network.';

// comments of the languages strip.cjs does not know; line numbers kept
const PHP = `$o='';foreach(token_get_all(stream_get_contents(STDIN)) as $t){if(is_array($t)&&in_array($t[0],[T_COMMENT,T_DOC_COMMENT],true))$o.=preg_replace('/[^\\n]/','',$t[1]);else $o.=is_array($t)?$t[1]:$t;}echo $o;`;
const stripPhp = (s) => execFileSync('php', ['-r', PHP], { input: s, encoding: 'utf8', cwd: '/' });
const stripGo = (s) => s.replace(/`[^`]*`|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])+'|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,
  (m) => (m[0] === '/' && !m.startsWith('//go:') ? blank(m) : m));
const stripLines = (s) => s.replace(/^[ \t]*[#;](?!!).*$/gm, '');
// blank one service or network block of a compose file (two-space keys)
const block = (name) => new RegExp(`^  ${name}:.*\\n(?:(?: {3,}.*)?\\n)*`, 'm');

module.exports = {
  APPS: { [A]: 'TMHSDigital_Vulnerable-Application' },
  DROP: [/^\.git\//, /\.md$/i, /^LICENSE$/, /^\.github\//, /^\.(docker|git)ignore$/, /^\.gitattributes$/, /^action\.yml$/, /^answers/, /^docs\//,
    /^lab\//, /^referee\//, /^scripts\//, /^tests\//, /^pyproject\.toml$/, /^services\/(attacker|victims|victims-ctl)\//,
    /^compose\/(hooks|images)\.yml$/, /^compose\/(hosts|modes)\.yaml$/],
  EDITS: [
    [A, /\.php$/, ALL, stripPhp],
    [A, /\.(go|proto)$/, ALL, stripGo],
    [A, /\.(conf|ini|sh)$|sudoers$|ops-notice$/, ALL, stripLines],

    // page footers
    [A, /shop\/views\/partials\/footer\.ejs$/, `    <p class="notice">${FOOTER}</p>`, ''],
    [A, /\.(html|php|go)$/, FOOTER, 'Northgate Supply Co.'],
    [A, /package\.json$/, '"author": "TMHSDigital"', '"author": "Northgate Supply Co."'],

    // compose: the referee, attacker and simulated-visitor containers go, LAB_ settings get product names
    [A, /compose\/base\.yml$/, 'name: vulnlab', 'name: northgate'],
    ...['control', 'victims-link', 'referee', 'attacker', 'victims', 'victims-ctl'].map((n) => [A, /compose\/base\.yml$/, block(n), blank]),
    [A, /compose\/northgate\.yml$/, /^.*(LAB_REFEREE|LAB_REPORT_TAG|LAB_DESK_TAG).*$/gm, ''],
    [A, /compose\/northgate\.yml$/, /set-by-lab-up/g, 'set-by-deploy'],
    [A, /compose\/northgate\.yml$/, '../runtime/flags:/flags:ro', '../runtime/refs:/refs:ro'],
    [A, /compose\/.*\.yml$/, /\bLAB_/g, 'NG_'],

    // database: the referee's role and queue
    [A, /00-roles\.sh$/, /^.*referee.*$/gm, (m) => (m.includes("<<'SQL'") ? "    <<'SQL'" : '')],
    [A, /02-access\.sql$/, 'ns_reports, lab_referee;', 'ns_reports;'],
    [A, /02-access\.sql$/, 'ns_reports,\n    lab_referee;', 'ns_reports;\n'],
    [A, /02-access\.sql$/, /GRANT SELECT, TRIGGER ON ALL TABLES[\s\S]*$/, ''],

    // seed: scoring values become ordinary per-install reference codes
    [A, /seed\/northgate\.py$/, /^PLACEMENTS: dict[\s\S]*?^\}$/m, blank],
    [A, /seed\/northgate\.py$/, '^LAB\\{[0-9a-f]{24}\\}$', '^[0-9a-f]{24}$'],
    [A, /seed\/__main__\.py$/, '((?:NS|LAB)_[A-Z]+)', '(NS_[A-Z]+)'],
    [A, /seed\/__main__\.py$/, ' (set by `lab up`)', ''],
    [A, /seed\/__main__\.py$/, /^def write_context[\s\S]*?(?=^def )/m, blank],
    [A, /seed\/__main__\.py$/, /^.*write_context\(.*$/gm, ''],
    [A, /seed\/__main__\.py$/, /^.*TRUNCATE lab_audit_q.*$/m, ''],
    [A, /seed\/.*\.py$/, /flag/g, 'ref'],
    [A, /seed\/.*\.py$/, /FLAG/g, 'REF'],
    [A, /seed\/northgate\.py$/, /slot/g, 'ref'],
    [A, /seed\/northgate\.py$/, /Slot/g, 'Ref'],
    [A, /seed\/northgate\.py$/, /SLOT/g, 'REF'],
    [A, /(seed\/.*\.py|northgate\.yml)$/, /persona/g, 'account'],
    [A, /(seed\/.*\.py|northgate\.yml)$/, /PERSONA/g, 'ACCOUNT'],

    // product name
    [A, /./, /northgate/g, 'stonegate'],
    [A, /./, /Northgate/g, 'Stonegate'],
  ],
};
