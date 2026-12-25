#!/usr/bin/env node
// Make the answer-free copies of the four holdout apps for the agent run (benchmark/holdout-agent.md).
// Removed: docs, answer files, walkthroughs, fixed twins, git history, every comment, and wording that
// says the app is vulnerable. Code is otherwise untouched. Needs `typescript` (npm i typescript@5).
// strip-2.cjs uses the same code for the second holdout.
// Usage: node strip.cjs ORIG_DIR OUT_DIR     (ORIG_DIR holds the four clones at their frozen commits)
const fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const ts = require(require.resolve('typescript', { paths: [process.cwd(), __dirname] }));
const APPS = { 'app-a': 'vibeshield-rls-demo', 'app-b': 'supabase-security-audit', 'app-c': 'SupatestVibeDemo', 'app-d': 'tallybird' };
const DROP = [/^\.git\//, /\.md$/i, /^LICENSE$/, /^dist-fixed\//, /^talk\//, /^scripts\/walkthrough/, /^\.github\//, /package-lock\.json$/];

// [app, file regex, from, to]: names and page text that give it away, and Tallybird's FIXED switch folded to false
const EDITS = [
  ['app-a', /config\.toml$/, 'vibeshield-rls-demo', 'saas-starter'],
  ['app-b', /\.gitignore$/, 'project-3-audit-spec.md\n', ''],
  ['app-b', /Layout\.tsx$/, 'Clientdesk is a training app for a security audit demo. Do not enter real data.', 'Clientdesk'],
  ['app-c', /./, 'VulnBlog - Application de démonstration pour tests de sécurité', 'Blog'],
  ['app-c', /./, '⚠️ Cette application contient des failles de sécurité volontaires !', ''],
  ['app-c', /./, 'VulnBlog - Blog Vulnérable', 'Blog'],
  ['app-c', /./, 'VulnBlog', 'Blog'],
  ['app-c', /package\.json$/, 'vulnblog', 'blog'],
  ['app-c', /./, 'SupatestVibeDemo', 'blog'],
  ['app-d', /package\.json$/, 'A deliberately vulnerable invoicing app for learning how AI-built apps get hacked. Run it on your own machine only.', 'An invoicing app.'],
  ['app-d', /package\.json$/, '    "start:fixed": "node server/index.js --fixed",\n    "walkthrough": "node scripts/walkthrough.mjs",\n', ''],
  ['app-d', /package\.json$/, ' && vite build web --mode fixed --outDir ../dist-fixed --emptyOutDir', ''],
  ['app-d', /./, 'Tallybird is a demo app with deliberate security holes, built for a talk. All data is fake.', 'Tallybird'],
  ['app-d', /./, "Please don't upload a real ID here. This is a demo app with deliberate security holes.", 'We use your ID to verify your account.'],
  ['app-d', /config\.js$/, /export const FIXED = .*\n/, ''],
  ['app-d', /db\.js$/, 'import { FIXED, SEED_TODAY }', 'import { SEED_TODAY }'],
  ['app-d', /db\.js$/, 'rls: FIXED', 'rls: false'],
  ['app-d', /\.js$/, 'LEAKED_AI_KEY', 'AI_KEY'],
  ['app-d', /index\.js$/, '  FIXED, PORT', '  PORT'],
  ['app-d', /index\.js$/, "FIXED ? 'dist-fixed' : 'dist'", "'dist'"],
  ['app-d', /index\.js$/, 'FIXED || bucket !== ID_BUCKET', 'bucket !== ID_BUCKET'],
  ['app-d', /index\.js$/, /    if \(FIXED\) objects = .*\n/, ''],
  ['app-d', /index\.js$/, '!f || (FIXED && f.owner !== caller.uid)', '!f'],
  ['app-d', /index\.js$/, 'FIXED ? key === SERVER_AI_KEY : key === AI_KEY', 'key === AI_KEY'],
  ['app-d', /index\.js$/, "FIXED && key === AI_KEY ? 'This API key was revoked' : 'Incorrect API key provided'", "'Incorrect API key provided'"],
  ['app-d', /index\.js$/, /  if \(FIXED && spent >= AI_DAILY_CAP_USD\) \{\n.*\n  \}\n/, ''],
  ['app-d', /index\.js$/, ", mode: FIXED ? 'fixed' : 'vulnerable'", ''],
  ['app-d', /index\.js$/, '!inv || (FIXED && inv.owner_id !== caller.uid)', '!inv'],
  ['app-d', /index\.js$/, /    if \(FIXED && !me\?\.is_admin\) .*\n/, ''],
  ['app-d', /index\.js$/, /  const mode = FIXED .*\n/, ''],
  ['app-d', /index\.js$/, /  console\.log\(`  Mode: .*\n/, ''],
  ['app-d', /index\.js$/, 'Tallybird: a deliberately vulnerable demo app', 'Tallybird'],
  ['app-d', /index\.js$/, ' Anyone who can reach it can hack it.', ''],
  ['app-d', /ai\.js$/, /  if \(import\.meta\.env\.MODE === 'fixed'\) \{\n.*\n.*\n  \}\n/, ''],
  ['app-d', /vite\.config\.js$/, "({ mode }) => ({", "() => ({"],
  ['app-d', /vite\.config\.js$/, "mode === 'fixed' ? '' : AI_KEY", 'AI_KEY'],
];

const blank = (s) => s.replace(/[^\n]/g, '');
function stripTs(text, file) {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, /x$/.test(file) ? ts.ScriptKind.TSX : /\.ts$/.test(file) ? ts.ScriptKind.TS : ts.ScriptKind.JS);
  const cut = new Map();
  (function visit(n) {
    if (n.kind === ts.SyntaxKind.JsxText) return;
    if (n.getChildCount(sf) === 0) {
      for (const r of [...(ts.getLeadingCommentRanges(text, n.pos) || []), ...(ts.getTrailingCommentRanges(text, n.end) || [])]) cut.set(r.pos, r.end);
    }
    n.getChildren(sf).forEach(visit);
  })(sf);
  let s = text;
  for (const [a, b] of [...cut].sort((x, y) => y[0] - x[0])) s = s.slice(0, a) + blank(s.slice(a, b)) + s.slice(b);
  return s.replace(/^[ \t]*\{\s*\}[ \t]*$/gm, (m) => blank(m));  // what is left of {/* ... */}
}
// quotes and $tag$ bodies are kept as they are; comments inside a function body go too
function stripSql(s) {
  return s.replace(/'(?:[^']|'')*'|\/\*[\s\S]*?\*\/|--[^\n]*/g, (m) => (m[0] === "'" ? m : blank(m)));
}
// Python: comments by the tokenizer, docstrings by the parser, line numbers kept
const PY = `import ast,io,sys,tokenize
s=sys.stdin.read(); L=s.split("\\n")
for t in tokenize.generate_tokens(io.StringIO(s).readline):
    if t.type==tokenize.COMMENT: r,c=t.start; L[r-1]=L[r-1][:c].rstrip()
for n in ast.walk(ast.parse(s)):
    b=getattr(n,"body",None)
    if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and b and isinstance(b[0],ast.Expr) and isinstance(b[0].value,ast.Constant) and isinstance(b[0].value.value,str):
        e=b[0]
        for i in range(e.lineno-1,e.end_lineno): L[i]=""
        if len(b)==1 and not isinstance(n,ast.Module): L[e.lineno-1]=" "*e.col_offset+"pass"
out="\\n".join(L); ast.parse(out); sys.stdout.write(out)`;
const stripPy = (s) => execFileSync('python3', ['-I', '-c', PY], { input: s, encoding: 'utf8' });
const stripHash = (s) => s.replace(/^\s*#.*$/gm, '').replace(/[ \t]+#[^"'\n]*$/gm, '');
const stripHtml = (s) => s.replace(/<!--[\s\S]*?-->/g, blank);

function run(orig, out, { APPS, DROP, EDITS }) {
for (const [name, repo] of Object.entries(APPS)) {
  const root = path.join(orig, repo), used = new Set();
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));
  for (const f of walk(root)) {
    let rel = path.relative(root, f);
    if (DROP.some((r) => r.test(rel))) continue;
    const to = path.join(out, name, rel.replace('initial_vulnblog', 'initial'));
    fs.mkdirSync(path.dirname(to), { recursive: true });
    if (/\.(png|ico|jpe?g|webp|woff2?)$/.test(rel)) { fs.copyFileSync(f, to); continue; }
    let s = fs.readFileSync(f, 'utf8');
    if (!rel.startsWith('dist/')) {
      if (/\.(m?[jt]sx?|cjs)$/.test(rel)) s = stripTs(s, rel);
      else if (/\.sql$/.test(rel)) s = stripSql(s);
      else if (/\.py$/.test(rel)) s = stripPy(s);
      else if (/\.(toml|ya?ml)$|\.env|gitignore$|requirements.*\.txt$|Dockerfile$/.test(rel)) s = stripHash(s);
      else if (/\.(html|svg)$/.test(rel)) s = stripHtml(s);
      else if (/\.css$/.test(rel)) s = s.replace(/\/\*[\s\S]*?\*\//g, blank);
    }
    EDITS.forEach(([app, re, a, b], i) => { if (app === name && re.test(rel) && (a instanceof RegExp ? a.test(s) : s.includes(a))) { used.add(i); s = a instanceof RegExp ? s.replace(a, b) : s.split(a).join(b); } });
    fs.writeFileSync(to, s);
  }
  EDITS.forEach((e, i) => { if (e[0] === name && !used.has(i)) throw new Error(`edit not applied: ${name} ${e[2]}`); });
}
}

module.exports = { run };
if (require.main === module) run(...process.argv.slice(2), { APPS, DROP, EDITS });
