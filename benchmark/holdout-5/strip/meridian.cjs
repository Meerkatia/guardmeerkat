// Source: aghs8055_meridian at e17e97a (HEAD). No renames by hand.
const A = 'meridian';
module.exports = {
  APPS: { meridian: 'aghs8055_meridian' },
  DROP: [/^\.git\//, /\.md$/i, /^LICENSE$/, /^selftest\.py$/],
  EDITS: [
    [A, /app\.py$/, /mallory/g, 'marina'],
    [A, /app\.py$/, /Mallory/g, 'Marina'],
    [A, /app\.py$/, /MALLORY/g, 'MARINA'],
  ],
};
