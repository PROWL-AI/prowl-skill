#!/usr/bin/env python3
"""Refuse markers of a private environment in this public repository.

This repository is public. A daily gate scans it for text that belongs to the maintainer's private environment and
must never be published: absolute home paths, private host names, ports and addresses, account ids, internal tool
names and secret slot names. This file is the CI copy of that gate, so a new marker fails before it is published.

It is safe to publish: a marker whose text would itself disclose a private value is kept as a generic shape plus the
SHA-256 digests of the exact values that shape must equal; only generic markers (a secret slot path, a hosted app
name with its hash suffix) are kept as plain patterns. Findings print the file, the line and the marker's kind,
never the matched text, so the CI log discloses nothing either.

    python3 scripts/public_surface_check.py [ROOT] [--json]

ROOT defaults to the current directory. In a Git checkout it scans the tracked files (submodule contents excluded:
each member repository runs its own copy); elsewhere it walks the tree. Exit 0: clean. 1: a finding. 2: the tree
could not be read, so nothing was proven.

Fix a finding by replacing the private value with a neutral placeholder (`~/projects/<repo>`, `<forge-host>`,
`<secret-name>`), keeping the sentence meaningful. The rules are generated from the private list; do not edit them
here by hand.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

RULES = json.loads(r'''{
 "max_file_bytes": 5000000,
 "skip_dirs": [
  ".git",
  "node_modules"
 ],
 "rules": [
  {
   "kind": "home-path",
   "re": "(?=/Users/(\\w+))",
   "mode": "exact",
   "sha256": [
    "68c0e7b7eb6c28a868320aadc80fb6fd0829449db319a51dd6877ff37f2f3c33"
   ]
  },
  {
   "kind": "data-path",
   "re": "(?=~/([A-Za-z]+)/(?!<))",
   "mode": "exact",
   "sha256": [
    "c97c29c7a71b392b437ee03fd17f09bb10b75e879466fc0eb757b2c4a78ac938"
   ]
  },
  {
   "kind": "forgejo-host",
   "re": "(?=127\\.0\\.0\\.1:(\\d{4}))",
   "mode": "exact",
   "sha256": [
    "d3b63363e3c4234a3fa5ad9e7dac9449c7fc9a4b3c28236247d3bace953f9de7",
    "edee29f882543b956620b26d0ee0e7e950399b1c4222f5de05e06425b4c995e9"
   ]
  },
  {
   "kind": "studio-host",
   "re": "\\b(?=([a-z]+-[a-z]+)\\b)",
   "mode": "exact",
   "sha256": [
    "a5b59942b48689952c376e75ed0973f1b2513ef49079ec32615662d368c15d54",
    "c3774ee7253d0013d00cb672a7b453de8bf08d7bc02e4896fcb58bb5dbdb923c",
    "d22a8151a85909890e588a728a5a6986001a9dd2f4e3454ef86e18651b42b599"
   ]
  },
  {
   "kind": "studio-host",
   "re": "\\b(?=([a-z]+\\d+)\\b)",
   "mode": "exact",
   "sha256": [
    "7f3175ca000104d16efb7740c9c5e4c45e9ad35fc361c41f007c476cbd028499"
   ]
  },
  {
   "kind": "tailnet-ip",
   "re": "\\b(?=100\\.(\\d+)\\.\\d+\\.\\d+\\b)",
   "mode": "exact",
   "sha256": [
    "48449a14a4ff7d79bb7a1b6f3d488eba397c36ef25634c111b49baf362511afc",
    "c75cb66ae28d8ebc6eded002c28a8ba0d06d3a78c6b5cbf9b2ade051f0775ac4"
   ]
  },
  {
   "kind": "heroku-app",
   "re": "(?<![A-Za-z0-9-])[a-z0-9-]+-[0-9a-f]{12}\\.herokuapp\\.com",
   "mode": "match",
   "sha256": null
  },
  {
   "kind": "workers-dev",
   "re": "(?<![A-Za-z0-9])(?=([A-Za-z0-9]+)\\.workers\\.dev)",
   "mode": "suffix",
   "sha256": [
    "6c6dd15ea5d989a1e8bd83aa6103e6350a7fa32d54fcfba748b04ef6ca897133"
   ]
  },
  {
   "kind": "openrouter-org",
   "re": "(?=org_([A-Za-z0-9]{7}))",
   "mode": "exact",
   "sha256": [
    "07683f18072d628eb44968db92dc3e6e0efefedb58ea49c56d91e0db8f5f2961"
   ]
  },
  {
   "kind": "observatory-secret-tool",
   "re": "(?<![A-Za-z0-9_])(?=([A-Za-z0-9_]+)\\.py)",
   "mode": "suffix",
   "sha256": [
    "cba649af5cae4682916aa2751eb8b3049d3273be7bc1b7f9969b78bd1f70d041"
   ]
  },
  {
   "kind": "observatory-secret-tool",
   "re": "(?<![a-z-])(?=([a-z-]+) full-path)",
   "mode": "suffix",
   "sha256": [
    "b924ff7dd838182363f6e85853c6253f5ad6e577d61a305fce8c2533104c5402"
   ]
  },
  {
   "kind": "fabric-db",
   "re": "(?=supabase_db_([a-z]{6}))",
   "mode": "exact",
   "sha256": [
    "ad2a542c84c7060f1f2ec92f6f7d2d675cf1fc8b47e0c75071d86380efabbb53"
   ]
  },
  {
   "kind": "fabric-desktop-src",
   "re": "(?<![a-z])(?=([a-z]+/[a-z]+/src/[a-z]+)/)",
   "mode": "suffix",
   "sha256": [
    "9a834bd46e5990ecf92958c01387a9538bc931aba3cdba8a540c57d0677a92f7",
    "f685cbe1f6e36d893e7f79f301f09baee0cc96eccdc51dfd85d545b8893ad06b"
   ]
  },
  {
   "kind": "claude-tmp",
   "re": "(?=/private/tmp/claude-(\\d{3}))",
   "mode": "exact",
   "sha256": [
    "1158e7e12c5e7362318e5e3c2e1f2f1ab49578ab1d1691e9818a7c3f6b30b528"
   ]
  },
  {
   "kind": "operator-law",
   "re": "(?<![a-z-])(?=([a-z-]+/\\d{4}-\\d{2}-\\d{2}))",
   "mode": "suffix",
   "sha256": [
    "fc846355e2ea68bb9bcf98bdb52c92748c2139717c8a1cac621675188e49690e"
   ]
  },
  {
   "kind": "operator-law",
   "re": "(?=Operator rules \\(([^)\\n]{0,40})\\))",
   "mode": "exact",
   "sha256": [
    "68c0e7b7eb6c28a868320aadc80fb6fd0829449db319a51dd6877ff37f2f3c33"
   ]
  },
  {
   "kind": "vault-slot",
   "re": "(?<![A-Za-z0-9_-])(?!example-|acme-|alpha-|demo-|my-|your-)[a-z0-9-]+/(?:prod|staging|local)/[A-Z][A-Z0-9_]{6,}\\b",
   "mode": "match",
   "sha256": null
  }
 ]
}''')


class Unreadable(Exception):
    pass


def compiled():
    out = []
    for r in RULES["rules"]:
        out.append((r["kind"], re.compile(r["re"].encode()), r["mode"], set(r["sha256"] or ())))
    return out


def sha(b):
    return hashlib.sha256(b).hexdigest()


def hit(m, mode, digests):
    if mode == "match":
        return True
    g = m.group(1)
    if mode == "exact":
        return sha(g) in digests
    return any(sha(g[i:]) in digests for i in range(max(0, len(g) - 64), len(g)))


def tracked(root):
    """Tracked regular files of a Git checkout (gitlinks skipped), or None when ROOT is not a checkout's top."""
    if not os.path.exists(os.path.join(root, ".git")):
        return None
    try:
        r = subprocess.run(["git", "-C", root, "ls-files", "-s", "-z"], capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unreadable("git ls-files: %s" % e)
    if r.returncode:
        raise Unreadable("git ls-files: exit %d" % r.returncode)
    out = []
    for rec in r.stdout.split(b"\0"):
        if not rec:
            continue
        meta, _, path = rec.partition(b"\t")
        if meta.split(b" ")[0] == b"160000":
            continue
        out.append(os.fsdecode(path))
    return out


def walked(root, skip):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [x for x in dns if x not in skip]
        for fn in fns:
            out.append(os.path.relpath(os.path.join(dp, fn), root))
    return out


def scan(root):
    rules, cap = compiled(), int(RULES["max_file_bytes"])
    files = tracked(root)
    if files is None:
        files = walked(root, set(RULES["skip_dirs"]))
    found = []
    for rel in sorted(files):
        p = os.path.join(root, rel)
        if rel.endswith(".map"):
            found.append({"file": rel, "line": 0, "kind": "source-map"})
            continue
        try:
            if os.path.islink(p) or not os.path.isfile(p) or os.path.getsize(p) > cap:
                continue
            with open(p, "rb") as f:
                body = f.read()
        except OSError as e:
            raise Unreadable("%s: %s" % (rel, e))
        for kind, rx, mode, digests in rules:
            for m in rx.finditer(body):
                if hit(m, mode, digests):
                    at = m.start(1) if mode != "match" else m.start()
                    found.append({"file": rel, "line": body.count(b"\n", 0, at) + 1, "kind": kind})
    return found


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    root = args[0] if args else "."
    try:
        found = scan(root)
    except Unreadable as e:
        print("public-surface: nothing proven: %s" % e, file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps({"findings": found}, indent=1))
    else:
        for f in found:
            print("%s:%d\t%s" % (f["file"], f["line"], f["kind"]))
        print("%d finding(s): replace each private value with a neutral placeholder" % len(found) if found else "clean")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
