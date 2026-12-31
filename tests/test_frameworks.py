"""Tests for the route readers of SvelteKit, Nuxt, Remix, NestJS and Django: each app holds holes and their safe look-alikes."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "scan.py")

SVELTEKIT = {
    'package.json': '''{"dependencies": {"@sveltejs/kit": "2", "drizzle-orm": "1"}}''',
    'src/routes/api/admin/orders/+server.ts': '''import { json } from '@sveltejs/kit';
export async function GET({ locals }) {
  const all = await db.select().from(orders);
  return json(all);
}
''',
    'src/routes/api/invoices/[id]/+server.ts': '''import { json, error } from '@sveltejs/kit';
import { db } from '$lib/db';
export const GET = async ({ params, locals }) => {
  if (!locals.user) throw error(401);
  const invoice = await db.query.invoices.findFirst({ where: eq(invoices.id, params.id) });
  return json(invoice);
};
export const DELETE = async ({ params, locals }) => {
  if (!locals.user) throw error(401);
  await db.delete(invoices).where(and(eq(invoices.id, params.id), eq(invoices.userId, locals.user.id)));
  return json({ ok: true });
};
''',
    'src/routes/login/+page.server.ts': '''export const actions = {
  default: async ({ request, cookies }) => {
    const f = await request.formData();
    return signIn(f.get('email'))
  }
};
''',
    'src/routes/orders/[id]/+page.server.ts': '''export const actions = {
  cancel: async ({ params, locals }) => {
    const session = await locals.auth();
    if (!session) return fail(401);
    await db.update(orders).set({ status: 'cancelled' }).where(eq(orders.id, params.id));
  },
  rename: async ({ params, locals, request }) => {
    const session = await locals.auth();
    if (!session) return fail(401);
    await db.update(orders).set({ name: 'x' }).where(and(eq(orders.id, params.id), eq(orders.userId, session.user.id)));
  }
};
''',
    'src/routes/register/+page.server.ts': '''export const actions = { default: async ({ request }) => { await signUp(request) } };
''',
}
NUXT = {
    'package.json': '''{"dependencies": {"nuxt": "4", "@prisma/client": "6"}}''',
    'prisma/schema.prisma': '''model User {
 id String @id
 role String
}
''',
    'server/api/auth/login.post.ts': '''export default defineEventHandler(async (event) => { const b = await readBody(event); return login(b) })
''',
    'server/api/auth/register.post.ts': '''export default defineEventHandler(async (event) => { const b = await readBody(event); return register(b) })
''',
    'server/api/customers/[id].patch.ts': '''export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  const body = await readBody(event)
  return prisma.customer.update({ where: { id }, data: { name: body.name } })
})
''',
    'server/api/messages/[id].delete.ts': '''export default defineEventHandler(async (event) => {
  const { user } = await requireUserSession(event)
  const id = getRouterParam(event, 'id')
  return prisma.message.deleteMany({ where: { id, userId: user.id } })
})
''',
    'server/api/messages/[id].get.ts': '''export default defineEventHandler(async (event) => {
  const { user } = await requireUserSession(event)
  const id = getRouterParam(event, 'id')
  return prisma.message.findUnique({ where: { id } })
})
''',
    'server/api/profile.put.ts': '''export default defineEventHandler(async (event) => {
  const { user } = await requireUserSession(event)
  const body = await readBody(event)
  return prisma.user.update({ where: { id: user.id }, data: body })
})
''',
}
REMIX = {
    'app/routes/join.tsx': '''import { json } from '@remix-run/node';
export async function action({ request }) { return createUser(request) }
''',
    'app/routes/login.tsx': '''import { json } from '@remix-run/node';
export async function action({ request }) { return login(request) }
''',
    'app/routes/notes.$noteId.tsx': '''import { json } from '@remix-run/node';
export async function loader({ request, params }) {
  const userId = await requireUserId(request);
  const note = await prisma.note.findFirst({ where: { id: params.noteId, userId } });
  return json({ note });
}
export async function action({ request, params }) {
  await requireUserId(request);
  await prisma.note.delete({ where: { id: params.noteId } });
  return redirect('/notes');
}
''',
    'package.json': '''{"dependencies": {"@remix-run/node": "2", "@prisma/client": "6"}}''',
}
NEST = {
    'package.json': '''{"dependencies": {"@nestjs/core": "11", "typeorm": "1"}}''',
    'src/admin/admin.controller.ts': '''import { Controller, Get } from '@nestjs/common';
@Controller('admin')
export class AdminController {
  constructor(private readonly users: UsersService) {}
  @Get('payments')
  async list() {
    return this.repo.find({});
  }
}
''',
    'src/auth/auth.controller.ts': '''import { Controller, Post } from '@nestjs/common';
@Controller('auth')
export class AuthController {
  constructor(private readonly auth: AuthService) {}
  @Post('login')
  login(@Body() dto: LoginDto) { return this.auth.login(dto); }
  @Post('register')
  register(@Body() dto: LoginDto) { return this.auth.register(dto); }
}
''',
    'src/orders/orders.controller.ts': '''import { Controller, Get, Delete, Param, UseGuards } from '@nestjs/common';
@UseGuards(JwtAuthGuard)
@Controller('orders')
export class OrdersController {
  constructor(private readonly ordersService: OrdersService) {}

  @Get(':id')
  async findOne(@Param('id') id: string) {
    return this.ordersService.findOne(id);
  }

  @Get('mine/:id')
  async findMine(@Param('id') id: string, @CurrentUser() user: User) {
    return this.ordersService.findMine(id, user.id);
  }

  @Delete(':id')
  @Roles('admin')
  async remove(@Param('id') id: string) {
    return this.ordersService.remove(id);
  }
}
''',
    'src/orders/orders.service.ts': '''export class OrdersService {
  constructor(private repo: Repository<Order>) {}
  async findOne(id: string) {
    return this.repo.findOne({ where: { id } });
  }
  async findMine(id: string, userId: string) {
    return this.repo.findOne({ where: { id, userId } });
  }
  async remove(id: string) {
    return this.repo.delete(id);
  }
}
''',
}
DJANGO = {
    'manage.py': '''import django
''',
    'requirements.txt': '''django==5
''',
    'shop/views.py': '''from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Order, Invoice

def login_view(request):
    return render(request, 'login.html')

def signup(request):
    return render(request, 'signup.html')

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'order.html', {'order': order})

@login_required
def my_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'order.html', {'order': order})

@login_required
def delete_order(request, order_id):
    if request.method == 'POST':
        Order.objects.filter(id=order_id).delete()
    return redirect('/')

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

class MyInvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)
''',
}


def scan(files):
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "app")
        for rel, text in files.items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(text)
        report = os.path.join(d, "report.json")
        subprocess.run([sys.executable, "-I", SCAN, root, "--json", report, "--quiet"], capture_output=True, text=True)
        with open(report) as fh:
            rep = json.load(fh)
        return {(f["rule"], f["severity"], f["evidence"]) for f in rep["findings"]}


class FrameworkRouteTests(unittest.TestCase):
    maxDiff = None

    def test_sveltekit_endpoints_and_form_actions(self):
        self.assertEqual(scan(SVELTEKIT), {
            ("PF030", "critical", "GET /api/admin/orders"),
            ("PF029", "high", "GET /api/invoices/[id]"),
            ("PF029", "high", "POST /orders/[id]?/cancel")})

    def test_sveltekit_hook_that_turns_strangers_away(self):
        hook = "export const handle = async ({ event, resolve }) => {\n  if (!event.locals.user) return new Response('no', { status: 401 });\n  return resolve(event);\n};\n"
        self.assertNotIn("PF030", {r for r, _, _ in scan(dict(SVELTEKIT, **{"src/hooks.server.ts": hook}))})

    def test_nuxt_server_routes(self):
        self.assertEqual(scan(NUXT), {
            ("PF031", "high", "PATCH /api/customers/[id]"),
            ("PF029", "high", "GET /api/messages/[id]"),
            ("PF032", "high", "PUT /api/profile")})

    def test_remix_loader_and_action(self):
        self.assertEqual(scan(REMIX), {("PF029", "high", "POST /notes/[noteId]")})

    def test_nest_controllers_through_their_services(self):
        self.assertEqual(scan(NEST), {
            ("PF030", "critical", "GET /admin/payments"),
            ("PF029", "high", "GET /orders/:id")})

    def test_nest_global_guard(self):
        mod = "import { APP_GUARD } from '@nestjs/core';\nexport const p = [{ provide: APP_GUARD, useClass: JwtAuthGuard }];\n"
        got = scan(dict(NEST, **{"src/app.module.ts": mod}))
        self.assertNotIn(("PF030", "critical", "GET /admin/payments"), got)
        self.assertIn(("PF030", "high", "GET /admin/payments"), got, "signed in, but nobody asks for a role")

    def test_nest_guard_decorator_of_the_app_itself(self):
        c = NEST["src/admin/admin.controller.ts"].replace("@Controller(", "@RequireAdmin()\n@Controller(")
        self.assertNotIn("PF030", {x for x, _, _ in scan(dict(NEST, **{"src/admin/admin.controller.ts": c}))})

    def test_flask_number_in_the_path_and_fixed_table_list_are_not_sql_injection(self):
        app = """from flask import Flask
@app.route('/del/<int:id>', methods=['POST'])
def delete(id):
    cur.execute(f'DELETE FROM todo WHERE id={id}')
@app.route('/ref/<entity>')
def ref(entity):
    ent = ENTITIES.get(entity) or abort(404)
    return db.execute(f"SELECT * FROM {entity} WHERE x=1")
"""
        self.assertNotIn("PF011", {x for x, _, e in scan({"app.py": app}) if "/" in e})
        self.assertIn("PF011", {x for x, _, e in scan({"app.py": app.replace("<int:id>", "<id>")})})

    def test_django_views_and_viewsets(self):
        self.assertEqual(scan(DJANGO), {
            ("PF029", "high", "GET /order/:pk"),
            ("PF029", "high", "POST /delete-order/:order_id; PUT /invoices/:pk")})


if __name__ == "__main__":
    unittest.main()
