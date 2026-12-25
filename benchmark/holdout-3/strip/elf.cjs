const A = 'elf';
module.exports = {
  APPS: { elf: 'elf' },
  DROP: [/\.md$/i, /^\.git\//, /package-lock\.json$/, /\.ico$/],
  EDITS: [
    [A, /layout\.tsx$/, 'A fake holiday gift shop. Deliberately vulnerable demo app with fake data.', 'Holiday gift shop.'],
    [A, /layout\.tsx$/, /        <div className="notice">.*<\/div>\n/, '\n'],
    [A, /app\/page\.tsx$/, 'Pick a demo account. There are no passwords and no real customers.', 'Pick an account.'],
    [A, /SignIn\.tsx$/, /demoUsers/g, 'accounts'],
    [A, /config\.ts$/, 'demo-not-a-real-key', 'elfpay_live_4c9e1b72a0d8'],
    [A, /config\.ts$/, 'elf-orders-demo-secret-not-real', 'elf-orders-session-secret'],
    [A, /globals\.css$/, /\.notice \{[\s\S]*?\}\n\n/, ''],
    [A, /globals\.css$/, '  --warn-bg: #fff4d6;\n', ''],
  ],
};
