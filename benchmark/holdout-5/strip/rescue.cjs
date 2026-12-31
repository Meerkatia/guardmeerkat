// Source: iammrme6_ai-app-rescue at tag vulnerable-baseline (540b0bb), NOT the checked-out main.
// The clone is read-only, so the tag was exported with `git archive` to /tmp/h5/work/orig-at-tag/iammrme6_ai-app-rescue.
// Run with ORIG = /tmp/h5/work/orig-at-tag instead of /tmp/h5/orig. No renames by hand.
const A = 'rescue';
module.exports = {
  APPS: { rescue: 'iammrme6_ai-app-rescue' },
  DROP: [/^\.git\//, /\.md$/i, /^LICENSE$/, /^\.github\//, /^test\//, /^scripts\/local-pg\.sh$/],
  EDITS: [
    [A, /^package(-lock)?\.json$/, '"name": "ai-app-rescue"', '"name": "team-expenses"'],
    [A, /^package\.json$/, 'A team expense tracker, before and after a security rescue: row-level security and API authorization fixes with tests.', 'A team expense tracker.'],
    [A, /^package\.json$/, '"lint": "eslint .",\n    "test": "vitest run --no-file-parallelism",\n    "test:local": "sh scripts/local-pg.sh npm test"\n', '"lint": "eslint ."\n'],
    [A, /seed\.sql$/, /-demo-password/g, '-team-password'],
    [A, /\.env\.example$/, 'dev-only-not-a-secret-000000', 'replace-with-a-long-random-value'],
  ],
};
