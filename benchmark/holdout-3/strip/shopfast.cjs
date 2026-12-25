// next to the config: orig3/shopfast has the second migration renamed (the original file name gives the app away)
module.exports = {
  APPS: { shopfast: 'shopfast' },
  DROP: [/^\.git(\/|$)/, /\.md$/i, /^LICENSE$/, /^\.mailmap$/, /^\.github\//, /package-lock\.json$/, /^docs\//, /^poc\//, /^next-env\.d\.ts$/],
  EDITS: [
    ['shopfast', /^\.gitignore$/, 'poc/out\n', ''],
    ['shopfast', /^tsconfig\.json$/, '["node_modules", "poc"]', '["node_modules"]'],
    ['shopfast', /^package\.json$/, 'shopfast-demo', 'shopfast'],
    ['shopfast', /^package\.json$/, /  "description": .*\n/, ''],
    ['shopfast', /^package\.json$/, /,\n    "poc": .*\n/, '\n'],
    ['shopfast', /layout\.tsx$/, 'ShopFast (vulnerable demo)', 'ShopFast'],
    ['shopfast', /layout\.tsx$/, /        <p style=\{\{ background[^\n]*\n[^\n]*\n        <\/p>\n/, ''],
    ['shopfast', /\.sql$/, 'products are public', 'read products'],
    ['shopfast', /\.sql$/, 'reviews are public', 'read reviews'],
    ['shopfast', /\.sql$/, 'receipts are readable by signed-in users', 'read receipts'],
    ['shopfast', /\.sql$/, 'notifications readable by any signed-in user', 'read notifications'],
    ['shopfast', /\.sql$/, 'invoices are owner-only', 'read invoices'],
  ],
};
