module.exports = {
  APPS: { prelaunch: 'prelaunch' },
  DROP: [/^\.git(\/|$)/, /\.md$/i, /^LICENSE$/, /^\.github\//, /package-lock\.json$/, /^(docs|tests|e2e|demo|assets|review|checker)\//,
    /^(playwright\.config\.ts|vitest\.config\.mts)$/, /^scripts\/bench-webhook\.mjs$/, /\.(svg|png|gif)$/],
  EDITS: [
    ['prelaunch', /^\.dockerignore$/, /^(coverage|playwright-report|test-results|docs|e2e|demo|assets|playwright\.config\.ts|vitest\.config\.mts|tests|checker|review|review-output)\n/gm, ''],
    ['prelaunch', /^\.gitignore$/, /^(coverage\/|playwright-report\/|test-results\/|blob-report\/|docs\/results\/raw\/|__pycache__\/|\.pytest_cache\/|\.ruff_cache\/|\*\.egg-info\/|build\/|review-output\/)\n/gm, ''],
    ['prelaunch', /^package\.json$/, /    "(test|test:unit|test:integration|test:security|test:coverage|e2e)": .*\n/g, ''],
    ['prelaunch', /^package\.json$/, ' && npm run test:unit', ''],
    ['prelaunch', /^package\.json$/, /    "(@playwright\/test|@vitest\/coverage-v8|@types\/pg|pg)": .*\n/g, ''],
    ['prelaunch', /^package\.json$/, /,\n    "vitest": .*\n/, '\n'],
    ['prelaunch', /^eslint\.config\.mjs$/, '"coverage/**", "playwright-report/**", "test-results/**", ', ''],
    ['prelaunch', /^compose\.yaml$/, /  toolbox:\n[\s\S]*?\nvolumes:\n(?=  db-data)/, 'volumes:\n'],
    ['prelaunch', /page\.tsx$/, 'Demo project: payments run', 'Payments run'],
    ['prelaunch', /migrate\.sh$/, /^# .*$/gm, ''],
    ['prelaunch', /default\.conf\.template$/, /^[ \t]*#.*$/gm, ''],
    // strip.cjs loses count of the quotes at the apostrophe in a policy name, so some comments are left
    ['prelaunch', /tenancy\.sql$/, /^[ \t]*--.*$/gm, ''],
    ['prelaunch', /tenancy\.sql$/, 'plans are public', 'read plans'],
    ['prelaunch', /features\.sql$/, 'Public profiles are viewable by everyone.', 'read profiles'],
    ['prelaunch', /features\.sql$/, 'Users can update their own profile.', 'update profiles'],
    ['prelaunch', /features\.sql$/, 'Attachments are listable', 'read attachments'],
  ],
};
