// Makes the answer-free copies of the third holdout: node strip-3.cjs ORIGINALS OUT
// ORIGINALS holds one folder per app, checked out at the commit in holdout-3.md. What is dropped and edited per app is in holdout-3/strip/.
// Renamed first, because strip.cjs cannot: okami backend/lab.env to app.env; shopfast migrations/20261107000000_new_flaws.sql to
// 20261107000000_receipts_notifications_invoices_reviews.sql; tenantsheep decoy-metadata to metadata and decoy_jwt_*.pem to jwt_*.pem.
// okami is only apps/web, backend, db and packages; prelaunch is without checker/.
const { run } = require('./strip.cjs');
const [orig, out] = process.argv.slice(2);
for (const app of ['shopnexus', 'tenantsheep', 'elf', 'prelaunch', 'okami', 'shopfast', 'reading']) run(orig, out, require(`./holdout-3/strip/${app}.cjs`));
