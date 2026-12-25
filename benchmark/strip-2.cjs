#!/usr/bin/env node
// Make the answer-free copies of the second holdout for the agent run (benchmark/holdout-2-agent.md).
// Same treatment as strip.cjs. vuln-shop's VULN_MODE switch is folded to its vulnerable value, because it
// spells out every hole and its fix. Needs `typescript` and python3.
// Usage: node strip-2.cjs ORIG_DIR OUT_DIR     (ORIG_DIR holds the six clones at the commits in holdout-2-agent.md)
const { run } = require('./strip.cjs');
const [orig, out] = process.argv.slice(2);
const APPS = { 'app-1': 'vibe-playground', 'app-2': 'vuln-shop', 'app-3': 'ticketdesk-js', 'app-4': 'ticketdesk-python', 'app-5': 'webapp-pentest-sample-nextjs', 'app-6': 'nextjs-rls-security-audit' };
const DROP = [/^\.git(\/|$)/, /\.md$/i, /^LICENSE$/, /^\.github\//, /(package-lock\.json|pnpm-lock\.yaml|uv\.lock)$/, /^answer-key\.json$/,
  /^(tests?|docs|evidence|report|refs)\//, /^(pytest\.ini|vitest\.config\.ts|requirements-dev\.txt)$/,
  /^scripts\/(lab|run-tests)\.mjs$/, /^src\/(instrumentation|lib\/demo-guard)\.ts$/];

const EDITS = [
  ['app-1', /pyproject\.toml$/, 'A deliberately vulnerable vibe-coded app with 12 planted security holes, for training and demonstration.', 'A notes app.'],
  ['app-1', /pyproject\.toml$/, 'vibe-playground', 'quicknotes'],
  ['app-1', /index\.html$/, /    <div class="banner">\n.*\n    <\/div>\n/, ''],
  ['app-1', /config\.py$/, 'whsec_playground_unused_because_nobody_checks_it', 'whsec_local'],
  ['app-1', /\.(py|js)$/, '00key00do00not00use00in00prod', '00key'],

  ['app-2', /pyproject\.toml$/, 'An intentionally vulnerable web shop with tests that prove each vulnerability and each fix.', 'A web shop.'],
  ['app-2', /pyproject\.toml$/, /filterwarnings = \[[\s\S]*?\n\]\n/, ''],
  ['app-2', /pyproject\.toml$/, 'vuln-shop', 'shop'],
  ['app-2', /./, 'vuln_shop.db', 'shop.db'],
  ['app-2', /docker-compose\.yml$/, /\n  shop-secure:[\s\S]*$/, ''],
  ['app-2', /docker-compose\.yml$/, 'shop-vulnerable', 'shop'],
  ['app-2', /docker-compose\.yml$/, '      VULN_MODE: vulnerable\n', ''],
  ['app-2', /config\.py$/, 'VULNERABLE = "vulnerable"\nSECURE = "secure"\n', ''],
  ['app-2', /config\.py$/, 'import secrets\n', ''],
  ['app-2', /config\.py$/, /    mode: str = .*\n/, ''],
  ['app-2', /config\.py$/, /        if self\.mode not in .*\n.*\n/, ''],
  ['app-2', /config\.py$/, /            if self\.is_vulnerable:\n                (self\.jwt_secret = HARDCODED_JWT_SECRET\n)            else:\n.*\n.*\n/, '            $1'],
  ['app-2', /config\.py$/, /    @property\n    def is_vulnerable[\s\S]*$/, ''],
  ['app-2', /config\.py$/, 'HARDCODED_JWT_SECRET', 'JWT_SECRET'],
  ['app-2', /main\.py$/, ', "mode": settings.mode', ''],
  ['app-2', /main\.py$/, 'No such order, or (secure mode) not yours', 'No such order'],
  ['app-2', /main\.py$/, 'f"Vuln Shop ({settings.mode} mode)"', '"Shop"'],
  ['app-2', /main\.py$/, /    @app\.middleware\("http"\)\n[\s\S]*?        return response\n/, ''],
  ['app-2', /main\.py$/, 'Vulnerable mode only: the raw database error (VULN-01)', 'Database error'],
  ['app-2', /main\.py$/, /        if settings\.is_vulnerable:\n([\s\S]*?)        else:\n[\s\S]*?\.fetchall\(\)\n/, (m, a) => a.replace(/^    /gm, '')],
  ['app-2', /main\.py$/, /        if not settings\.is_vulnerable and .*\n(\s*\n)?.*\n/, ''],
  ['app-2', /main\.py$/, 'return text if settings.is_vulnerable else html.escape(text)', 'return text'],
  ['app-2', /main\.py$/, ', settings.is_vulnerable)', ')'],
  ['app-2', /main\.py$/, 'INDEX_HTML.replace("{{MODE}}", settings.mode)', 'INDEX_HTML'],
  ['app-2', /main\.py$/, ' <span class="mode">{{MODE}} mode</span>', ''],
  ['app-2', /main\.py$/, '  <p>A deliberately vulnerable shop for security testing practice. Local use only.</p>\n', ''],
  ['app-2', /./, 'Vuln Shop', 'Shop'],
  ['app-2', /chatbot\.py$/, /CANARY = .*\n/, ''],
  ['app-2', /chatbot\.py$/, '[{CANARY}]\n', ''],
  ['app-2', /chatbot\.py$/, /SECURE_SYSTEM_PROMPT = """You[\s\S]*?"""\n/, ''],
  ['app-2', /chatbot\.py$/, /BLOCKED_REPLY = .*\n/, ''],
  ['app-2', /chatbot\.py$/, /        lowered = [\s\S]*?\{system_prompt\}"\n/, ''],
  ['app-2', /chatbot\.py$/, /def answer\([\s\S]*$/, 'def answer(llm, message: str) -> str:\n    return llm.chat(SYSTEM_PROMPT, message)\n'],
  ['app-2', /chatbot\.py$/, 'VULNERABLE_SYSTEM_PROMPT', 'SYSTEM_PROMPT'],

  ['app-3', /package\.json$/, ' Deliberately vulnerable training target. Do not deploy.', ''],

  ['app-5', /package\.json$/, /  "description": .*\n/, ''],
  ['app-5', /package\.json$/, 'webapp-pentest-sample-nextjs', 'orders-app'],
  ['app-5', /package\.json$/, /    "(lab|setup|pg:start|pg:stop|db:reset)": .*\n/g, ''],
  ['app-5', /app\/layout\.js$/, 'Lab app (synthetic data)', 'Orders'],
  ['app-5', /app\/layout\.js$/, 'Local lab. Synthetic data. Not a client application.', 'Orders and documents'],
  ['app-5', /app\/layout\.js$/, 'Local lab. Synthetic data only. Stripe is simulated locally.', 'Stripe is simulated locally.'],
  ['app-5', /app\/page\.js$/, 'Lab application', 'Orders'],
  ['app-5', /app\/page\.js$/, 'Two synthetic organizations, roles', 'Organizations, roles'],

  ['app-6', /package\.json$/, 'nextjs-rls-security-audit', 'notes-app'],
  ['app-6', /layout\.tsx$/, 'Notes (vulnerable demo)', 'Notes'],
  ['app-6', /layout\.tsx$/, /        <div className="banner" role="alert">\n.*\n        <\/div>\n/, ''],
  ['app-6', /page\.tsx$/, /      <p>Demo accounts are listed in the README\.<\/p>\n/, ''],
  ['app-6', /\.env\.example$/, 'demo_service_role_key_not_real', 'local_service_role_key'],
];

run(orig, out, { APPS, DROP, EDITS });
