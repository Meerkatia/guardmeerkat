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

    SRV = "const express = require('express'); const app = express();\n%sapp.post('/api/x', authenticate, (req, res) => {\n  const { type } = req.body;\n%s});\napp.listen(1);\n"

    def srv(self, body, before=""):
        return scan({"server.js": self.SRV % (before, body)})

    def test_command_and_code_from_the_request(self):
        self.assertIn(("PF033", "critical"), self.srv("  const cmd = 'report --type ' + type;\n  child_process.execSync(cmd);\n"))
        self.assertIn(("PF033", "critical"), self.srv("  res.json(ev" + "al(type));\n"))
        self.assertEqual(self.srv("  child_process.execFile('report', ['--type', type]);\n  const m = /x/.exec(type);\n"), set())

    def test_sql_glued_in_a_helper(self):
        h = "async function find(q) {\n  const sql = \"SELECT id FROM leads WHERE name = '\" + q + \"'\";\n  return db.query(sql);\n}\n"
        self.assertIn(("PF011", "high"), self.srv("  find(type).then(r => res.json(r));\n", h))
        safe = "async function find(q) {\n  return prisma.$queryRaw`SELECT id FROM leads WHERE name = ${q}`;\n}\n"
        self.assertEqual(self.srv("  find(type).then(r => res.json(r));\n", safe), set(), "a tagged template sends the value as a parameter")
        self.assertEqual(self.srv("  find('new').then(r => res.json(r));\n", h), set())

    def test_middleware_that_turns_nobody_away_is_no_guard(self):
        locale = "app.use((req, res, next) => { res.locals.isAdminTheme = false; req.lang = only('az'); next(); });\n"
        gate = "app.use((req, res, next) => { if (!req.user.isAdmin) return res.status(403).end(); next(); });\n"
        rt = {"server.js": "const express = require('express'); const app = express();\n%sapp.post('/login', login);\napp.post('/register', signUp);\napp.delete('/orders/:id', authenticate, async (req, res) => { await Order.deleteOne({ _id: req.params.id }); res.end(); });\napp.listen(1);\n"}
        self.assertIn(("PF029", "high"), scan({"server.js": rt["server.js"] % locale}))
        self.assertNotIn("PF029", {x for x, _ in scan({"server.js": rt["server.js"] % gate})})

    def test_open_redirect_and_leaked_config(self):
        self.assertEqual(self.srv("  const back = req.query.next || '/';\n  res.redirect(back);\n"), {("PF049", "low")})
        self.assertEqual(self.srv("  const back = req.query.next || '/';\n  if (!back.startsWith('/')) return;\n  res.redirect(back);\n"), set())
        self.assertEqual(self.srv("  res.json({ node: 1, jwt_secret: jwtConfig.secret });\n"), {("PF050", "high")})
        self.assertEqual(self.srv("  res.json({ hasSecret: true, token: jwt.sign({ id: 1 }, process.env.JWT_SECRET) });\n"), set())

    def test_django_lookup_that_forgets_the_owner(self):
        v = "from django.shortcuts import render, get_object_or_404\n@login_required\ndef library(request):\n    b = get_object_or_404(UserBook, id=request.POST.get('user_book_id')%s)\n    b.save()\n    x = UserBook.objects.filter(user=request.user)\n    return render(request, 'l.html')\n"
        self.assertIn(("PF029", "high"), scan({"a/views.py": v % ""}))
        self.assertNotIn("PF029", {x for x, _ in scan({"a/views.py": v % ", user=request.user"})})

    def test_server_action_with_the_service_key(self):
        a = "'use server'\nimport { supabaseAdmin } from '@/lib/a'\nexport async function updatePrice(id: string, price: number) {\n%s  await supabaseAdmin().from('products').update({ price }).eq('id', id)\n}\n"
        self.assertEqual(scan({"app/admin/menu/actions.ts": a % ""}), {("PF051", "high")})
        self.assertEqual(scan({"app/admin/menu/actions.ts": a % "  await requireAdmin()\n"}), set())

    def test_webhook_of_the_apps_own(self):
        w = "export async function POST(request) {\n  const event = await request.json()\n%s  if (event.type !== 'payment.succeeded') return ok()\n  await prisma.order.update({ where: { id: event.id }, data: { status: 'paid' } })\n}\n"
        self.assertEqual(scan({"app/api/payment-webhook/route.ts": w % ""}), {("PF044", "critical")})
        self.assertEqual(scan({"app/api/payment-webhook/route.ts": w % "  if (!verifySignature(request)) return no()\n"}), set())

    def test_price_of_each_line_from_the_browser(self):
        c = "  const { lines } = (await req.json()) as { lines: Line[] };\n  const total = lines.reduce((s, l) => s + l.price * l.quantity, 0);\n  await prisma.order.create({ data: { total, userId: session.user.id } });\n"
        self.assertIn(("PF026", "high"), scan(self.route(c, "checkout")))
        self.assertEqual(scan(self.route(c.replace("lines.reduce", "products.reduce"), "checkout")), set())

    def test_tenant_in_the_request_wins(self):
        c = "import { Controller, Post } from '@nestjs/common';\n@Controller('customers')\n@UseGuards(JwtAuthGuard)\nexport class C {\n  @Post()\n  create(@CurrentUser() user: U, @Body() dto: D) {\n    return this.customers.save({ name: dto.name, organizationId: %s });\n  }\n}\n"
        self.assertEqual(scan({"src/c.controller.ts": c % "dto.organizationId ?? user.organizationId"}), {("PF045", "high")})
        self.assertEqual(scan({"src/c.controller.ts": c % "user.organizationId"}), set())

    def test_dynamic_sql_in_a_database_function(self):
        f = "create function public.find(term text) returns setof public.orders\nlanguage plpgsql security definer set search_path = '' as $$\nbegin\n  return query execute 'select * from public.orders where name ilike ' || %s;\nend $$;\n"
        self.assertIn(("PF011", "high"), scan({"supabase/migrations/1.sql": f % "term"}))
        self.assertNotIn("PF011", {x for x, _ in scan({"supabase/migrations/1.sql": f % "quote_literal(term)"})})

    def test_keys_in_code_and_tokens(self):
        key = "pay_" + "85de8313263ee0a9" + "3736e9ba7c3b9b10"
        self.assertEqual(scan({"app.py": "PAYMENT_API_KEY = '%s'\n" % key}), {("PF001", "high")})
        self.assertEqual(scan({"app.py": "PAYMENT_API_KEY = os.environ['PAYMENT_API_KEY']\nTEST_API_KEY = '%s'\n" % key}), set())
        self.assertEqual(scan({"g.ts": "import * as jwt from 'jsonwebtoken';\njwt.verify(t, k, { ignoreExpiration: true });\n"}), {("PF021", "medium")})

    def test_ai_tool_in_a_switch(self):
        t = "const tools = [{ name: 'refund', input_schema: {} }];\nswitch (name) {\n  case 'refund': {\n    await db.query(\"update orders set s = 1 where id = $1%s\", [input.order_id%s]);\n  }\n  default: return 1;\n}\n"
        self.assertEqual(scan({"src/tools.ts": t % ("", "")}), {("PF047", "high")})
        self.assertEqual(scan({"src/tools.ts": t % (" and customer_id = $2", ", user.id")}), set())

    def test_nosql_injection(self):
        m = "import mongo from 'mongodb';\n"
        h = m + "export default async function handler(req, res) {\n  const { email, password } = req.body;\n  const user = await users.findOne({ email, password%s });\n  res.json(user);\n}\n"
        self.assertIn(("PF052", "high"), scan({"pages/api/enter.js": h % ""}))
        self.assertNotIn("PF052", {x for x, _ in scan({"pages/api/enter.js": h % ": String(password)"})})
        self.assertNotIn("PF052", {x for x, _ in scan({"pages/api/enter.js": (h % "").replace("  const user", "  if (typeof password !== 'string') return res.end();\n  const user")})})
        w = m + "export default async function handler(req, res) {\n  res.json(await posts.find(%s).toArray());\n}\n"
        self.assertIn(("PF052", "high"), scan({"pages/api/find.js": w % "req.body"}))
        self.assertIn(("PF052", "high"), scan({"pages/api/find.js": w % "JSON.parse(req.query.filter)"}))
        self.assertNotIn("PF052", {x for x, _ in scan({"pages/api/find.js": w % "{ tag: 'news' }"})})

    def test_cookie_a_script_can_read(self):
        c = "import express from 'express';\nconst app = express();\napp.post('/enter', (req, res) => {\n  res.cookie('session_token', make()%s);\n  res.end();\n});\n"
        self.assertEqual(scan({"src/a.js": c % ""}), {("PF053", "medium")})
        self.assertEqual(scan({"src/a.js": c % ", { httpOnly: false }"}), {("PF053", "medium")})
        for ok in (", { httpOnly: true, secure: true }", ", cookieOptions", ", { ...base, maxAge: 9 }", ", options()"):
            self.assertEqual(scan({"src/a.js": c % ok}), set(), ok)
        self.assertEqual(scan({"src/a.js": (c % "").replace("session_token", "csrf_token")}), set())

    def test_fast_password_hash_and_predictable_token(self):
        h = "import crypto from 'crypto';\nexport const h = (password) => crypto.createHash('%s').update(%s).digest('hex');\n"
        self.assertEqual(scan({"src/h.js": h % ("md5", "password")}), {("PF054", "medium")})
        self.assertEqual(scan({"src/h.js": h % ("sha256", "fileBody")}), set())
        self.assertEqual(scan({"src/t.js": "const resetToken = Math.random().toString(36);\n"}), {("PF054", "medium")})
        self.assertEqual(scan({"src/t.js": "const color = Math.random();\nconst resetToken = crypto.randomUUID();\n"}), set())

    def test_page_that_fetches_or_redirects_on_the_server(self):
        p = "export default function P() { return null }\nexport async function getServerSideProps({ query }) {\n  const to = typeof query.to === 'string' ? query.to : '/';\n  %s\n}\n"
        self.assertEqual(scan({"pages/go.js": p % "return { redirect: { destination: to, permanent: false } };"}), {("PF049", "low")})
        self.assertEqual(scan({"pages/go.js": p % "return { redirect: { destination: '/home', permanent: false } };"}), set())
        self.assertEqual(scan({"pages/go.js": p.replace("to", "url") % "return { props: { a: await (await fetch(url)).text() } };"}), {("PF035", "high")})

    def test_sql_quotes_around_a_value_and_exec_of_a_database(self):
        self.assertEqual(scan({"src/s.js": "export const f = (db, q) => db.prepare(`SELECT id FROM p WHERE name LIKE '%${q}%'`).all();\n"}), {("PF011", "high")})
        self.assertEqual(scan({"src/s.js": "export const f = (db, q) => db.prepare(`SELECT id FROM p WHERE name LIKE ?`).all(q);\n"}), set())
        e = "export default async function handler(req, res) {\n  const { body } = req.body;\n  await db.exec(`INSERT INTO n VALUES ('${body}')`);\n  res.end();\n}\n"
        self.assertNotIn("PF033", {x for x, _ in scan({"pages/api/n.js": e})})
        self.assertIn("PF011", {x for x, _ in scan({"pages/api/n.js": e})})

    def test_unpacking_what_the_client_sends(self):
        y = "import yaml\nfrom flask import Flask, request\napp = Flask(__name__)\n@app.route('/import', methods=['POST'])\ndef imp():\n    return str(yaml.load(request.data, Loader=yaml.%s))\n"
        self.assertEqual(scan({"app.py": y % "Loader"}), {("PF033", "critical")})
        self.assertEqual(scan({"app.py": y % "SafeLoader"}), set())

    def test_ai_tool_by_an_id_the_model_fills_in(self):
        tool = "import { tool } from 'ai';\nexport const t = tool({ inputSchema: z.object({ orderId: z.string() }), execute: async ({ orderId }) => prisma.order.update({ where: { id: orderId%s }, data: { s: 1 } }) });\n"
        self.assertEqual(scan({"lib/tools.ts": tool % ""}), {("PF047", "high")})
        self.assertEqual(scan({"lib/tools.ts": tool % ", userId: session.user.id"}), set())


if __name__ == "__main__":
    unittest.main()
