"""Tests for infra.py: Dockerfile, Compose, GitHub Actions, Terraform and Kubernetes checks, run through scan.py."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts", "scan.py")
E = "$" + "{{ "          # a GitHub expression opener, split so this file is not read as a workflow


def scan(files):
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "app")
        for rel, text in files.items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(text)
        out = os.path.join(d, "report.json")
        proc = subprocess.run([sys.executable, "-I", SCAN, root, "--json", out, "--quiet"], capture_output=True, text=True)
        with open(out) as fh:
            rep = json.load(fh)
        return proc.returncode, rep["verdict"], {(f["rule"], f["severity"]) for f in rep["findings"]}, rep["findings"]


def rules(found):
    return {r for r, _ in found}


class DockerfileTests(unittest.TestCase):
    def test_secret_in_env_and_copied_env_file(self):
        code, verdict, found, _ = scan({"Dockerfile": "FROM node:20\nENV NODE_ENV=production PORT=3000\nENV JWT_SECRET=s3cr3t-value-zzz9\nCOPY .env.production .env\nUSER node\nCMD [\"node\", \"x.js\"]\n"})
        self.assertEqual(found, {("IC001", "high")})
        self.assertEqual((code, verdict), (0, "CHECK"), "a lead asks for a look; it never gives NO-GO by itself")

    def test_copy_everything_without_dockerignore(self):
        files = {"Dockerfile": "FROM python:3.12\nCOPY . .\nUSER app\nCMD [\"python\", \"main.py\"]\n", ".env": "A=b\n"}
        self.assertEqual(scan(files)[2], {("IC002", "medium")})
        self.assertEqual(scan(dict(files, **{".dockerignore": ".git\n.env*\n"}))[2], set())
        self.assertEqual(scan(dict(files, **{".dockerignore": "node_modules\n"}))[2], {("IC002", "medium")})

    def test_root_is_a_note_and_named_users_are_quiet(self):
        self.assertEqual(scan({"Dockerfile": "FROM node:20 AS build\nRUN npm ci\nFROM node:20-slim\nCOPY --from=build /app /app\nCMD [\"node\", \"x.js\"]\n"})[2], {("IC003", "low")})
        self.assertEqual(scan({"Dockerfile": "FROM node:20\nCOPY package.json .\nUSER node\nCMD [\"node\", \"x.js\"]\n"})[2], set())
        self.assertEqual(scan({"Dockerfile": "FROM gcr.io/distroless/nodejs20:nonroot\nCOPY package.json .\nCMD [\"x.js\"]\n"})[2], set())

    def test_build_args_placeholders_and_public_names_are_quiet(self):
        text = "FROM node:20\nARG NPM_TOKEN\nENV API_KEY=${API_KEY}\nENV NEXT_PUBLIC_SUPABASE_ANON_KEY=abcdefghijklmnop\nENV SECRET_KEY=changeme\nENV TOKEN_EXPIRY_SECONDS=360000000\nCOPY package.json .env.example ./\nUSER node\nCMD [\"node\", \"x.js\"]\n"
        self.assertEqual(scan({"Dockerfile": text})[2], set())


COMPOSE = """services:
  web:
    build: .
    ports:
      - "3000:3000"
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: %s
    ports:
      - "%s"
volumes:
  data: {}
"""


class ComposeTests(unittest.TestCase):
    def test_database_published_with_default_password(self):
        found = scan({"docker-compose.yml": COMPOSE % ("postgres", "5432:5432")})[2]
        self.assertEqual(found, {("IC004", "high")})

    def test_database_published_with_a_real_password_is_medium(self):
        self.assertEqual(scan({"docker-compose.yml": COMPOSE % ("${DB_PASSWORD}", "5432:5432")})[2], {("IC004", "medium")})

    def test_published_to_the_machine_only_leaves_the_password_note(self):
        self.assertEqual(scan({"docker-compose.yml": COMPOSE % ("postgres", "127.0.0.1:5432:5432")})[2], {("IC005", "low")})
        self.assertEqual(scan({"compose.yaml": COMPOSE % ("${DB_PASSWORD:?set it}", "127.0.0.1:5432:5432")})[2], set())

    def test_docker_socket_and_privileged(self):
        text = "services:\n  app:\n    image: myapp\n    privileged: true\n  proxy:\n    image: traefik:v3\n    volumes:\n      - /var/run/docker.sock:/var/run/docker.sock:ro\n"
        self.assertEqual(scan({"docker-compose.prod.yml": text})[2], {("IC006", "medium"), ("IC006", "low")})

    def test_redis_without_a_password_on_every_interface(self):
        text = "services:\n  cache:\n    image: redis:7\n    ports: [\"6379:6379\"]\n"
        self.assertEqual(scan({"docker-compose.prod.yml": text})[2], {("IC004", "high")})
        self.assertEqual(scan({"docker-compose.yml": text})[2], {("IC004", "low")}, "a file with only a database is a helper for the developer's machine")


def wf(on, steps, top=""):
    return "name: x\non:\n" + on + top + "jobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n" + steps


class WorkflowTests(unittest.TestCase):
    P = ".github/workflows/pr.yml"

    def test_pull_request_target_running_the_head(self):
        steps = "      - uses: actions/checkout@v4\n        with:\n          ref: " + E + "github.event.pull_request.head.sha }}\n      - run: npm ci && npm test\n"
        self.assertEqual(scan({self.P: wf("  pull_request_target:\n", steps)})[2], {("IC007", "high")})
        self.assertEqual(scan({self.P: wf("  pull_request:\n", steps)})[2], set(), "pull_request has no secrets for a fork")
        guarded = steps.replace("      - run:", "      - if: github.event.pull_request.head.repo.full_name == github.repository\n        run:")
        self.assertEqual(scan({self.P: wf("  pull_request_target:\n", guarded)})[2], {("IC007", "low")})
        self.assertEqual(scan({self.P: wf("  pull_request_target:\n", "      - uses: actions/labeler@v5\n")})[2], set())

    def test_stranger_text_in_a_script(self):
        bad = "      - run: |\n          echo \"" + E + "github.event.issue.title }}\"\n"
        self.assertEqual(scan({self.P: wf("  issues:\n", bad)})[2], {("IC008", "high")})
        good = "      - env:\n          TITLE: " + E + "github.event.issue.title }}\n        run: echo \"$TITLE\"\n      - if: contains(github.event.issue.title, 'bug')\n        run: echo " + E + "github.event.issue.number }} " + E + "contains(github.event.issue.title, 'x') }}\n"
        self.assertEqual(scan({self.P: wf("  issues:\n", good)})[2], set())
        self.assertEqual(scan({self.P: wf("  pull_request:\n", "      - run: git checkout " + E + "github.head_ref }}\n")})[2], {("IC008", "high")})

    def test_printed_secret_and_write_all(self):
        steps = "      - run: echo " + E + "secrets.DEPLOY_KEY }}\n      - run: echo \"" + E + "secrets.KEY }}\" > key.pem\n      - run: echo " + E + "secrets.NPM }} | docker login --password-stdin\n"
        got = scan({self.P: wf("  pull_request:\n", steps, "permissions: write-all\n")})
        self.assertEqual(got[2], {("IC009", "medium"), ("IC009", "low")})
        self.assertEqual(sum(1 for f in got[3] if f["severity"] == "medium"), 1, "writing a secret to a file or a pipe is not printing it")


TF = """resource "aws_security_group" "db" {
  ingress {
    from_port   = %s
    to_port     = %s
    protocol    = "tcp"
    cidr_blocks = ["%s"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
"""


class TerraformAndKubernetesTests(unittest.TestCase):
    def test_open_ports(self):
        self.assertEqual(scan({"infra/main.tf": TF % (5432, 5432, "0.0.0.0/0")})[2], {("IC010", "high")})
        self.assertEqual(scan({"infra/main.tf": TF % (22, 22, "0.0.0.0/0")})[2], {("IC010", "medium")})
        self.assertEqual(scan({"infra/main.tf": TF % (0, 65535, "0.0.0.0/0")})[2], {("IC010", "high")})
        self.assertEqual(scan({"infra/main.tf": TF % (443, 443, "0.0.0.0/0")})[2], set(), "a web port open to the world is the point")
        self.assertEqual(scan({"infra/main.tf": TF % (5432, 5432, "10.0.0.0/16")})[2], set())

    def test_public_database_bucket_and_state(self):
        tf = 'resource "aws_db_instance" "x" {\n  publicly_accessible = true\n}\nresource "aws_s3_bucket_acl" "uploads" {\n  acl = "public-read"\n}\n'
        self.assertEqual(scan({"main.tf": tf})[2], {("IC011", "high"), ("IC011", "low")})
        self.assertEqual(scan({"main.tf": 'resource "google_cloud_run_service_iam_member" "x" {\n  role = "roles/run.invoker"\n  member = "allUsers"\n}\n'})[2], set())
        self.assertEqual(scan({"terraform.tfstate": "{}", "main.tf": "# nothing\n"})[2], {("IC012", "high")})

    def test_kubernetes_secret(self):
        real = "apiVersion: v1\nkind: Secret\nmetadata:\n  name: x\ndata:\n  password: c3VwZXItczNjcmV0LXZhbHVlLTEyMw==\n"
        self.assertEqual(scan({"k8s/secret.yaml": real})[2], {("IC012", "high")})
        self.assertEqual(scan({"k8s/secret.yaml": real.replace("c3VwZXItczNjcmV0LXZhbHVlLTEyMw==", "Y2hhbmdlbWU=")})[2], set(), "changeme is a placeholder")
        self.assertEqual(scan({"chart/templates/secret.yaml": real.replace("c3VwZXItczNjcmV0LXZhbHVlLTEyMw==", "{{ .Values.password | b64enc }}")})[2], set())

    def test_encrypted_secret_file_is_quiet(self):
        self.assertEqual(scan({"k8s/secrets.sops.yaml": "apiVersion: v1\nkind: Secret\nstringData:\n  PASSWORD: ENC[AES256_GCM,data:bPXXUP2IF0vxO7Qeu5Np,type:str]\n"})[2], set())

    def test_examples_and_tests_are_skipped(self):
        self.assertEqual(scan({"examples/demo/docker-compose.yml": COMPOSE % ("postgres", "5432:5432")})[2], set())


if __name__ == "__main__":
    unittest.main()
