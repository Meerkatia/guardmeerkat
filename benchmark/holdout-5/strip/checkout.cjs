const A = 'checkout';
module.exports = {
  APPS: { checkout: 'ArifinLabs_checkout-api-review' },
  DROP: [/^\.git\//, /\.md$/i, /^LICENSE$/, /^report\//, /^scripts\/build-report/, /^test\/findings\//],
  EDITS: [
    [A, /\.gitignore$/, 'ANSWERS.md\n', ''],
    [A, /\.dockerignore$/, 'report\n', ''],
    [A, /package\.json$/, '    "test:findings": "vitest run test/findings",\n    "test:all": "vitest run",\n    "report": "node scripts/build-report.mjs"\n', '    "test:all": "vitest run"\n'],
    [A, /seed\.ts$/, /mk_demo_/g, 'mk_'],
    [A, /(server\.ts|compose\.yml)$/, /DUPLICATE_DELIVERY/g, 'RESEND'],
    [A, /provider-mock\/src\/server\.ts$/, /duplicateDelivery/g, 'resend'],
    [A, /context\.ts$/, /export function sendWebhook\([\s\S]*?\n\}\n/, `export function sendWebhook(ctx: TestContext, event: object) {
  const payload = JSON.stringify(event)
  const headers = { 'content-type': 'application/json', 'provider-signature': signPayload(ctx.config.webhookSecret, payload) }
  return ctx.app.inject({ method: 'POST', url: '/webhooks/provider', payload, headers })
}
`],
    [A, /context\.ts$/, /\n*export async function warmPool[\s\S]*$/, '\n'],
  ],
};
