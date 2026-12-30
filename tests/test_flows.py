"""Tests for stored XSS (PF043), webhooks (PF044), logic leads (PF045, PF046, PF048) and AI tools (PF047), run through scan.py."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "scan.py")
SINK = "dangerouslySet" + "InnerHTML"
BASE = {"package.json": '{"dependencies":{"next":"15","@prisma/client":"6"}}',
        "app/api/login/route.ts": "export async function POST(req){ return login(req) }\n",
        "app/api/register/route.ts": "export async function POST(req){ return signUp(req) }\n"}
SIGNED = "  const session = await getServerSession();\n  if (!session) return new Response('no', { status: 401 });\n"


def scan(files):
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "app")
        for rel, text in dict(BASE, **files).items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(text)
        out = os.path.join(d, "r.json")
        subprocess.run([sys.executable, "-I", SCAN, root, "--json", out, "--quiet"], capture_output=True)
        with open(out) as fh:
            return {(f["rule"], f["severity"]) for f in json.load(fh)["findings"]}


class StoredXssTests(unittest.TestCase):
    API = {"app/api/comments/route.ts": "export async function POST(req) {\n" + SIGNED + "  const { comment } = await req.json();\n  await prisma.comment.create({ data: { comment: comment, userId: session.user.id } });\n}\n"}

    def page(self, expr):
        return {"app/p/page.tsx": "export default function P({ c }) { return <div " + SINK + "={{ __html: " + expr + " }} /> }\n"}

    def test_saved_text_shown_as_html(self):
        self.assertEqual(scan(dict(self.API, **self.page("c.comment"))), {("PF043", "high")})

    def test_nobody_saves_it_is_a_note(self):
        self.assertEqual(scan(self.page("c.comment")), {("PF043", "low")})

    def test_cleaned_or_the_apps_own_html_is_quiet(self):
        for e in ("DOMPurify.sanitize(c.comment)", "JSON.stringify(jsonLd)", "highlighted.html", "err.message"):
            self.assertEqual(scan(dict(self.API, **self.page(e))), set(), e)

    def test_other_templates(self):
        for rel, text in (("src/A.vue", '<template><p v-html="c.comment"></p></template>\n'), ("src/A.svelte", "<p>{@html c.comment}</p>\n"), ("views/a.ejs", "<p><%- c.comment %></p>\n"),
                          ("templates/a.html", "<p>{{ c.comment|safe }}</p>\n"), ("src/a.js", "el.inner" + "HTML = `<b>${c.comment}</b>`;\n")):
            self.assertIn(("PF043", "high"), scan(dict(self.API, **{rel: text})), rel)
        self.assertEqual(scan(dict(self.API, **{"views/a.ejs": "<%- include('head') %><p><%= c.comment %></p>\n", "src/a.js": "el.inner" + "HTML = `<b>${escapeHtml(c.comment)}</b>`;\n"})), set())

    def test_reflected(self):
        self.assertIn(("PF043", "high"), scan({"server.js": "app.get('/s', (req, res) => { res.send(`<h1>${req.query.q}</h1>`) })\n"}))
        self.assertEqual(scan({"server.js": "app.get('/s', (req, res) => { res.send(`<h1>${escapeHtml(req.query.q)}</h1>`) })\n"}), set())


class WebhookTests(unittest.TestCase):
    P = "app/api/webhooks/lemonsqueezy/route.ts"
    BAD = "export async function POST(req) {\n  const body = await req.json();\n  if (body.meta.event_name === 'order_created') await prisma.user.update({ where: { id: 1 }, data: { plan: 'pro' } });\n}\n"

    def test_unchecked_and_checked(self):
        self.assertEqual(scan({self.P: self.BAD}), {("PF044", "critical")})
        self.assertEqual(scan({self.P: self.BAD.replace("const body", "const h = createHmac('sha256', s);\n  const body")}), set())

    def test_toss_payment_must_be_asked_for_again(self):
        bad = "// webhook\nexport async function POST(req) {\n  const e = await req.json();\n  if (e.eventType === 'PAYMENT_STATUS_CHANGED') await prisma.order.update({ where: { id: e.data.orderId }, data: { paid: true } });\n}\n"
        self.assertEqual(scan({"app/api/webhooks/tosspayments/route.ts": bad}), {("PF044", "high")})
        good = bad.replace("  if (e", "  const p = await fetch(`https://api.tosspayments.com/v1/payments/${e.data.paymentKey}`);\n  if (e")
        self.assertEqual(scan({"app/api/webhooks/tosspayments/route.ts": good}), set())


class LogicTests(unittest.TestCase):
    def route(self, body, name="transfer"):
        return {"app/api/%s/route.ts" % name: "export async function POST(req) {\n" + SIGNED + body + "}\n"}

    def test_sender_taken_from_the_request(self):
        bad = "  const { fromUserId, toUserId } = await req.json();\n  await prisma.wallet.update({ where: { userId: fromUserId }, data: { to: toUserId } });\n"
        self.assertEqual(scan(self.route(bad)), {("PF045", "high")})
        self.assertEqual(scan(self.route(bad.replace("userId: fromUserId", "userId: session.user.id"))), set())
        self.assertEqual(scan(self.route("  const { fromUserId } = await req.json();\n  if (fromUserId !== session.user.id) return bad();\n  await prisma.wallet.update({ where: { userId: fromUserId }, data: {} });\n")), set())

    def test_amount_without_a_lower_bound(self):
        bad = "  const { amount } = await req.json();\n  await prisma.wallet.update({ where: { userId: session.user.id }, data: { balance: { decrement: amount } } });\n"
        self.assertEqual(scan(self.route(bad)), {("PF046", "high")})
        self.assertEqual(scan(self.route(bad.replace("  await", "  if (amount <= 0) return bad();\n  await", 1))), set())
        self.assertEqual(scan(dict(self.route(bad), **{"lib/schema.ts": "export const s = z.object({ amount: z.number().positive() })\n"})), set())

    def test_check_then_spend(self):
        bad = "  const c = await prisma.coupon.findUnique({ where: { code: 'x' } });\n  if (c.used) return bad();\n  await prisma.coupon.update({ where: { id: c.id }, data: { used: true, by: session.user.id } });\n"
        self.assertEqual(scan(self.route(bad, "redeem")), {("PF048", "low")})
        self.assertEqual(scan(self.route(bad.replace("  const c", "  // held\n  await prisma.$transaction(f);\n  const c"), "redeem")), set())

    def test_ai_tool_by_an_id_the_model_fills_in(self):
        tool = "import { tool } from 'ai';\nexport const t = tool({ inputSchema: z.object({ orderId: z.string() }), execute: async ({ orderId }) => prisma.order.update({ where: { id: orderId%s }, data: { s: 1 } }) });\n"
        self.assertEqual(scan({"lib/tools.ts": tool % ""}), {("PF047", "high")})
        self.assertEqual(scan({"lib/tools.ts": tool % ", userId: session.user.id"}), set())


if __name__ == "__main__":
    unittest.main()
