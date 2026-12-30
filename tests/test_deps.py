"""Tests for deps.py: lockfile readers, and the report against a local stand-in for the OSV API. No real network."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts")
DEPS = os.path.join(SCRIPTS, "deps.py")
sys.path.insert(0, SCRIPTS)
import deps  # noqa: E402

# Shaped like the records osv.dev returns (ids and ranges shortened).
ADVISORIES = {
    "GHSA-aaaa-bbbb-cccc": {"id": "GHSA-aaaa-bbbb-cccc", "aliases": ["CVE-2021-23337"], "summary": "Command Injection in lodash",
                            "database_specific": {"severity": "HIGH"},
                            "affected": [{"package": {"name": "lodash", "ecosystem": "npm"}, "ranges": [{"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "4.17.21"}]}]}]},
    "CVE-2021-23337": {"id": "CVE-2021-23337", "aliases": ["GHSA-aaaa-bbbb-cccc"], "summary": "the same one under its CVE name"},
    "GHSA-dddd-eeee-ffff": {"id": "GHSA-dddd-eeee-ffff", "summary": "Prototype Pollution in minimist", "severity": [{"type": "CVSS_V3", "score": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"}],
                            "affected": [{"package": {"name": "minimist", "ecosystem": "npm"}, "ranges": [{"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "0.2.4"}, {"introduced": "1.0.0"}, {"fixed": "1.2.6"}]}]}]},
    "MAL-2025-1": {"id": "MAL-2025-1", "summary": "Malicious code in flatmap-stream (npm)", "affected": [{"package": {"name": "flatmap-stream", "ecosystem": "npm"}}]},
    "PYSEC-2021-1": {"id": "PYSEC-2021-1", "summary": "", "affected": [{"package": {"name": "Django", "ecosystem": "PyPI"}, "ranges": [{"type": "ECOSYSTEM", "events": [{"introduced": "3.2"}, {"fixed": "3.2.5"}]}]}]},
}
VULNERABLE = {("npm", "lodash", "4.17.15"): ["GHSA-aaaa-bbbb-cccc", "CVE-2021-23337"], ("npm", "minimist", "1.2.0"): ["GHSA-dddd-eeee-ffff"],
              ("npm", "flatmap-stream", "0.1.1"): ["MAL-2025-1"], ("PyPI", "django", "3.2.0"): ["PYSEC-2021-1"]}


class Osv(http.server.BaseHTTPRequestHandler):
    asked = []

    def log_message(self, *a):
        pass

    def _send(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Osv.asked.append(body)
        out = []
        for q in body["queries"]:
            ids = VULNERABLE.get((q["package"]["ecosystem"], q["package"]["name"], q["version"]))
            out.append({"vulns": [{"id": i} for i in ids]} if ids else {})
        self._send({"results": out})

    def do_GET(self):
        self._send(ADVISORIES[self.path.rsplit("/", 1)[-1]])


def write(root, files):
    for rel, text in files.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))


NPM = {"package.json": {"dependencies": {"lodash": "^4.17.15"}, "devDependencies": {"minimist": "1.2.0"}},
       "package-lock.json": {"lockfileVersion": 3, "packages": {"": {"name": "app"}, "node_modules/lodash": {"version": "4.17.15"},
                                                                "node_modules/minimist": {"version": "1.2.0", "dev": True},
                                                                "node_modules/a/node_modules/left-pad": {"version": "1.3.0"},
                                                                "node_modules/linked": {"link": True}}}}


class LockfileTests(unittest.TestCase):
    def names(self, files):
        with tempfile.TemporaryDirectory() as d:
            write(d, files)
            pkgs, read, floating = deps.collect(d)
            return {(p.eco, p.name, p.version): p for p in pkgs}, read, floating

    def test_npm_lock_v3_direct_and_dev(self):
        got, _, _ = self.names(NPM)
        self.assertEqual(set(got), {("npm", "lodash", "4.17.15"), ("npm", "minimist", "1.2.0"), ("npm", "left-pad", "1.3.0")})
        self.assertTrue(got[("npm", "lodash", "4.17.15")].direct and not got[("npm", "lodash", "4.17.15")].dev)
        self.assertTrue(got[("npm", "minimist", "1.2.0")].dev)
        self.assertFalse(got[("npm", "left-pad", "1.3.0")].direct)

    def test_npm_workspace_packages_are_asked_for_by_name(self):
        lock = {"lockfileVersion": 3, "packages": {"": {"workspaces": ["apps/*"]}, "apps/web": {"dependencies": {"a": "1"}, "devDependencies": {"b": "1"}},
                                                   "node_modules/a": {"version": "1.0.0"}, "node_modules/b": {"version": "1.0.0", "dev": True}, "node_modules/c": {"version": "1.0.0"}}}
        got, _, _ = self.names({"package-lock.json": lock})
        self.assertEqual([(n, bool(p.direct), bool(p.dev)) for (_, n, _), p in sorted(got.items())], [("a", True, False), ("b", True, True), ("c", False, False)])

    def test_npm_lock_v1(self):
        got, _, _ = self.names({"package-lock.json": {"lockfileVersion": 1, "dependencies": {"a": {"version": "1.0.0", "dependencies": {"b": {"version": "2.0.0"}}}, "c": {"version": "file:../c"}}}})
        self.assertEqual(set(got), {("npm", "a", "1.0.0"), ("npm", "b", "2.0.0")})

    def test_pnpm_three_generations(self):
        text = "lockfileVersion: '9.0'\npackages:\n\n  '@next/env@14.1.0':\n    resolution: {x: y}\n\n  lodash@4.17.15:\n    resolution: {x: y}\n\n  /minimist/1.2.0:\n    dev: true\n\n  /react-dom@18.2.0(react@18.2.0):\n    dev: false\n"
        got, _, _ = self.names({"pnpm-lock.yaml": text})
        self.assertEqual(set(got), {("npm", "@next/env", "14.1.0"), ("npm", "lodash", "4.17.15"), ("npm", "minimist", "1.2.0"), ("npm", "react-dom", "18.2.0")})

    def test_yarn_classic_and_berry(self):
        classic = '# yarn lockfile v1\n\n"@babel/core@^7.0.0", "@babel/core@^7.1.0":\n  version "7.24.0"\n  resolved "x"\n\nlodash@^4.17.15:\n  version "4.17.15"\n'
        berry = '__metadata:\n  version: 8\n\n"lodash@npm:^4.17.15":\n  version: 4.17.15\n  resolution: "lodash@npm:4.17.15"\n'
        self.assertEqual(set(self.names({"yarn.lock": classic})[0]), {("npm", "@babel/core", "7.24.0"), ("npm", "lodash", "4.17.15")})
        self.assertEqual(set(self.names({"yarn.lock": berry})[0]), {("npm", "lodash", "4.17.15")})

    def test_python_files(self):
        got, read, _ = self.names({
            "requirements.txt": "Django==3.2.0\nrequests[socks]==2.25.0 ; python_version > '3'\nflask>=2\n-r other.txt\n# comment\n",
            "pyproject.toml": "[project]\ndependencies = [\"httpx>=0.20\"]\n",
            "uv.lock": 'version = 1\n\n[[package]]\nname = "httpx"\nversion = "0.23.0"\nsource = { registry = "https://pypi.org/simple" }\n\n[[package]]\nname = "h11"\nversion = "0.14.0"\n\n[[package]]\nname = "myapp"\nversion = "0.1.0"\nsource = { editable = "." }\n',
            "Pipfile.lock": {"default": {"flask": {"version": "==2.0.1"}}, "develop": {"pytest": {"version": "==7.0.0"}}}})
        self.assertEqual(set(got), {("PyPI", "django", "3.2.0"), ("PyPI", "requests", "2.25.0"), ("PyPI", "httpx", "0.23.0"), ("PyPI", "h11", "0.14.0"),
                                    ("PyPI", "flask", "2.0.1"), ("PyPI", "pytest", "7.0.0")})
        self.assertTrue(got[("PyPI", "httpx", "0.23.0")].direct)
        self.assertFalse(got[("PyPI", "h11", "0.14.0")].direct)
        self.assertTrue(got[("PyPI", "pytest", "7.0.0")].dev)
        self.assertEqual(len(read), 3)

    def test_go_cargo_gem_composer_pub(self):
        got, _, _ = self.names({
            "go.mod": "module x\n\ngo 1.21\n\nrequire (\n\tgithub.com/gin-gonic/gin v1.7.0\n\tgolang.org/x/crypto v0.1.0 // indirect\n)\nrequire github.com/a/b v0.0.1\n",
            "Cargo.lock": '[[package]]\nname = "mine"\nversion = "0.1.0"\n\n[[package]]\nname = "regex"\nversion = "1.5.4"\nsource = "registry+https://github.com/rust-lang/crates.io-index"\n',
            "Gemfile.lock": "GEM\n  remote: https://rubygems.org/\n  specs:\n    rails (7.0.3.1)\n      actionpack (= 7.0.3.1)\n    nokogiri (1.13.8-x86_64-linux)\n\nPLATFORMS\n  ruby\n\nDEPENDENCIES\n  rails (~> 7.0)\n",
            "composer.lock": {"packages": [{"name": "laravel/framework", "version": "v8.0.0"}], "packages-dev": [{"name": "phpunit/phpunit", "version": "9.5.0"}, {"name": "x/y", "version": "dev-main"}]},
            "pubspec.lock": 'packages:\n  http:\n    dependency: "direct main"\n    description:\n      name: http\n    source: hosted\n    version: "0.13.0"\n  flutter:\n    dependency: "direct main"\n    source: sdk\n    version: "0.0.0"\n'})
        self.assertEqual(set(got), {("Go", "github.com/gin-gonic/gin", "1.7.0"), ("Go", "golang.org/x/crypto", "0.1.0"), ("Go", "github.com/a/b", "0.0.1"),
                                    ("crates.io", "regex", "1.5.4"), ("RubyGems", "rails", "7.0.3.1"), ("RubyGems", "nokogiri", "1.13.8"),
                                    ("Packagist", "laravel/framework", "8.0.0"), ("Packagist", "phpunit/phpunit", "9.5.0"), ("Pub", "http", "0.13.0")})
        self.assertFalse(got[("Go", "golang.org/x/crypto", "0.1.0")].direct)
        self.assertTrue(got[("RubyGems", "rails", "7.0.3.1")].direct)

    def test_package_json_without_lockfile_is_noted_but_a_workspace_member_is_not(self):
        _, _, floating = self.names({"package.json": {"dependencies": {"a": "1"}}})
        self.assertEqual(floating, ["."])
        _, _, floating = self.names({"package.json": {"workspaces": ["apps/*"], "dependencies": {"a": "1"}}, "package-lock.json": NPM["package-lock.json"],
                                     "apps/web/package.json": {"dependencies": {"b": "1"}}})
        self.assertEqual(floating, [])

    def test_installed_folders_are_not_read(self):
        got, _, _ = self.names({"node_modules/x/package-lock.json": NPM["package-lock.json"]})
        self.assertEqual(got, {})

    def test_cvss_and_versions(self):
        self.assertEqual(deps.cvss3_score("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"), 9.8)
        self.assertEqual(deps.cvss3_score("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N"), 6.1)
        self.assertIsNone(deps.cvss3_score("CVSS:4.0/AV:N"))
        self.assertLess(deps.vkey("1.2.9"), deps.vkey("1.2.10"))
        self.assertLess(deps.vkey("2.0.0-rc.1"), deps.vkey("2.0.0"))


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Osv)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = "http://127.0.0.1:%d" % cls.srv.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def run_deps(self, files, *args, url=None):
        with tempfile.TemporaryDirectory() as d:
            write(d, files)
            env = dict(os.environ, GUARDMEERKAT_OSV_URL=url or self.url, NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
            report = os.path.join(d, "out.json")
            p = subprocess.run([sys.executable, DEPS, d, "--json", report, *args], capture_output=True, text=True, env=env)
            data = None
            if os.path.exists(report):
                with open(report, encoding="utf-8") as fh:
                    data = json.load(fh)
            return p, data

    def test_direct_high_is_check_and_dev_tools_are_notes(self):
        p, data = self.run_deps(NPM)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(data["verdict"], "CHECK")
        rows = {r["name"]: r for r in data["affected"]}
        self.assertEqual(rows["lodash"]["severity"], "high")
        self.assertEqual(rows["lodash"]["fix"], "4.17.21")
        self.assertEqual(len(rows["lodash"]["advisories"]), 1, "an advisory and its CVE alias are one entry")
        self.assertEqual(rows["minimist"]["severity"], "critical")
        self.assertEqual(rows["minimist"]["fix"], "1.2.6")
        self.assertIn("update to 4.17.21", p.stdout)
        self.assertIn("dev tools and in dependencies of dependencies: 1 package", p.stdout)
        self.assertEqual(self.run_deps(NPM, "--fail-on", "check")[0].returncode, 1)

    def test_only_a_dev_tool_affected_is_go(self):
        files = {"package.json": {"devDependencies": {"minimist": "1.2.0"}},
                 "package-lock.json": {"lockfileVersion": 3, "packages": {"node_modules/minimist": {"version": "1.2.0", "dev": True}}}}
        p, data = self.run_deps(files)
        self.assertEqual((p.returncode, data["verdict"]), (0, "GO"))

    def test_malware_is_no_go_even_deep_in_the_tree(self):
        files = {"package.json": {"dependencies": {"event-stream": "3.3.6"}},
                 "package-lock.json": {"lockfileVersion": 3, "packages": {"node_modules/event-stream": {"version": "3.3.6"}, "node_modules/flatmap-stream": {"version": "0.1.1"}}}}
        p, data = self.run_deps(files)
        self.assertEqual((p.returncode, data["verdict"]), (1, "NO-GO"))
        self.assertIn("MALWARE  flatmap-stream 0.1.1", p.stdout)

    def test_python_name_is_matched_whatever_its_spelling(self):
        p, data = self.run_deps({"requirements.txt": "Django==3.2.0\n"})
        self.assertEqual(data["affected"][0]["fix"], "3.2.5")
        self.assertEqual(data["affected"][0]["severity"], "medium", "no level in the record means medium, not nothing")

    def test_only_names_and_versions_are_sent(self):
        Osv.asked.clear()
        self.run_deps(dict(NPM, **{"src/secret.ts": "const password = 'hunter2'"}))
        sent = json.dumps(Osv.asked)
        self.assertNotIn("hunter2", sent)
        self.assertNotIn("package-lock", sent)
        for q in Osv.asked[0]["queries"]:
            self.assertEqual(set(q), {"package", "version"})

    def test_list_sends_nothing(self):
        Osv.asked.clear()
        p, _ = self.run_deps(NPM, "--list")
        self.assertEqual(Osv.asked, [])
        self.assertIn("npm\tlodash\t4.17.15", p.stdout)

    def test_unreachable_database_is_an_error_not_a_go(self):
        p, data = self.run_deps(NPM, url="http://127.0.0.1:9")
        self.assertEqual(p.returncode, 2)
        self.assertIsNone(data)
        self.assertIn("not a GO", p.stderr)

    def test_no_lockfile(self):
        p, _ = self.run_deps({"README.md": "x"})
        self.assertEqual(p.returncode, 0)
        self.assertIn("Nothing was checked", p.stdout)


if __name__ == "__main__":
    unittest.main()
