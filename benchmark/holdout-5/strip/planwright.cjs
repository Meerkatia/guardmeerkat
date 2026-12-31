// Source: BlCYCLE_planwright-saas-lab at 51e440f. No renames by hand.
const A = 'planwright';
const blank = (m) => m.replace(/[^\n]/g, '');
module.exports = {
  APPS: { planwright: 'BlCYCLE_planwright-saas-lab' },
  DROP: [/^\.git\//, /\.md$/i, /^LICENSE$/],
  EDITS: [
    [A, /\.html$/, /\{#[\s\S]*?#\}/g, blank],
    [A, /^docker-compose\.yml$/, 'planwright-saas-lab', 'planwright'],
    [A, /^\.gitignore$/, 'evidence/\n', ''],
    [A, /public\/home\.html$/, 'across fictional B2B organizations', 'across B2B organizations'],
    [A, /layouts\/public\.html$/, 'Virtual B2B SaaS Workspace', 'B2B SaaS Workspace'],
  ],
};
