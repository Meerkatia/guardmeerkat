module.exports = {
  APPS: { shopnexus: 'shopnexus' },
  DROP: [
    /\.md$/i, /^LICENSE$/, /^\.gitattributes$/, /^\.gitignore$/, /package-lock\.json$/,
    /\.(png|jpe?g|webp|gif|ico|svg)$/i, /^public\/uploads\//,
    /^data\//, /^scripts\/checkProject\.js$/, /^services\/couponValidation\.js$/,
  ],
  EDITS: [
    ['shopnexus', /^package\.json$/, '"name": "shopnexus-lab"', '"name": "shopnexus"'],
    ['shopnexus', /^package\.json$/, 'ShopNexus — intentionally vulnerable multi-vendor e-commerce web lab (Node.js/Express/NeDB)', 'ShopNexus — multi-vendor e-commerce platform (Node.js/Express/NeDB)'],
    ['shopnexus', /^package\.json$/, /,\n\s*"check": "node scripts\/checkProject\.js"/, ''],
    ['shopnexus', /^\.env\.example$/, 'ShopNexusLab2026!', 'ShopNexus2026!'],
    ['shopnexus', /\.ejs$/, /<!--[\s\S]*?-->/g, ''],
  ],
};
