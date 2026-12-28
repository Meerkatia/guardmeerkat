#!/usr/bin/env python3
"""Tell a pull request's reviewers when it changes the files that make an AI assistant or an editor run code.

Used by action.yml on pull requests. A hook in `.claude/settings.json` or `.gemini/settings.json`, an
MCP server in `.mcp.json`, a Cursor rule or a VS Code task that runs when the folder is opened: each
runs on the machine of everyone who opens the repository with that tool, so a change to one deserves
a look of its own. The AI Hulud worm (December 2026) spread by committing exactly these files.

It lists the changed files as warnings, runs skillscan on them, and fails only when skillscan
confirms a problem, or when MODE is `fail`. It reads files and never runs anything from the pull request.

  GH_TOKEN=... python3 tools/agent-settings.py PATH MODE [--base SHA] [--repo OWNER/REPO --pr N]

MODE: warn (default in the Action) | fail | off. Standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "guardmeerkat", "scripts"))
import skillscan  # noqa: E402

PATTERN = re.compile(r"(?i)(?:^|/)(?:\.claude/settings(?:\.local)?\.json|\.mcp\.json|\.cursor/mcp\.json|\.cursor/rules/[^/]+\.mdc|"
                     r"\.cursorrules|\.vscode/(?:mcp|settings|tasks)\.json|\.gemini/settings\.json|\.claude/hooks/[^/]+|hooks/hooks\.json)$")


def from_git(path, base):
    try:
        out = subprocess.run(["git", "-C", path, "diff", "--name-only", "--no-renames", f"{base}...HEAD"],
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.splitlines() if out.returncode == 0 else None


def from_api(repo, pr, token):
    api, names, page = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/"), [], 1
    try:
        while page <= 30:
            req = urllib.request.Request(f"{api}/repos/{repo}/pulls/{int(pr)}/files?per_page=100&page={page}", headers={
                "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "guardmeerkat-action"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                batch = json.loads(resp.read() or b"[]")
            if not batch:
                break
            for f in batch:
                names.append(f.get("filename", ""))
                if f.get("previous_filename"):
                    names.append(f["previous_filename"])
            page += 1
    except Exception:
        return None
    return names


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path")
    ap.add_argument("mode", nargs="?", default="warn")
    ap.add_argument("--base")
    ap.add_argument("--repo")
    ap.add_argument("--pr")
    a = ap.parse_args(argv)
    a.mode = a.mode.strip().lower()
    if a.mode in ("off", "false"):
        return 0
    if a.mode not in ("warn", "fail"):
        print(f"::warning::guardmeerkat: agent-settings should be warn, fail or off; using warn")
        a.mode = "warn"
    names = from_git(a.path, a.base) if a.base else None
    if names is None and a.repo and a.pr and os.environ.get("GH_TOKEN"):
        names = from_api(a.repo, a.pr, os.environ["GH_TOKEN"])
    if names is None:
        print("::warning::guardmeerkat: could not list the files this pull request changes, so AI assistant settings were not checked")
        return 0
    hits = sorted({n for n in names if PATTERN.search(n)})
    if not hits:
        print("guardmeerkat: this pull request changes no AI assistant or editor settings")
        return 0
    esc = lambda s: s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A").replace(":", "%3A").replace(",", "%2C")
    level = "error" if a.mode == "fail" else "warning"
    for n in hits:
        print(f"::{level} file={esc(n)}::This file decides what an AI assistant or editor runs by itself. Review its hooks, MCP servers, rules and tasks before merging.")
    present = [os.path.join(a.path, n) for n in hits if os.path.isfile(os.path.join(a.path, n))]
    findings = skillscan.scan_paths(present)[0] if present else []
    bad = [f for f in findings if f.confidence == "confirmed" and skillscan.SEV_ORDER[f.severity] >= 2]
    for f in findings:
        if skillscan.SEV_ORDER[f.severity] >= 1:
            rel = os.path.relpath(f.file, a.path)
            print(f"::{'error' if f in bad else 'warning'} file={esc(rel)},line={f.line}::{esc(f.rule + ' ' + f.title)}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("### AI assistant or editor settings changed\n\nThese files decide what an AI coding assistant or an editor runs by itself. "
                     "Check every hook, MCP server, rule and task in them before merging.\n\n")
            fh.write("".join(f"- `{n.replace('`', '')}`\n" for n in hits))
            fh.write("".join(f"- **{f.rule}** {f.title.replace('`', '')} (line {f.line})\n" for f in findings if skillscan.SEV_ORDER[f.severity] >= 1))
    return 1 if bad or a.mode == "fail" else 0


if __name__ == "__main__":
    sys.exit(main())
