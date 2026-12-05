#!/usr/bin/env python3
"""Sync public, allowlisted Orbita source files into NexusMind's static RAG corpus.

This intentionally excludes .env files, secrets, user records, exports, and customer data.
Run: python scripts/sync_orbita.py [--ref main]
"""
from __future__ import annotations
import argparse
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "seifhaytham275-star"
REPO = "Orbita"
ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "knowledge_base" / "orbita"
ALLOWED_EXACT = {
    "README.md", "package.json", "docs/ASTRO_ENTERPRISE_PHASE_1.md",
    "src/lib/ai/provider.ts", "src/lib/ai/credentials.ts",
    "src/lib/ai/user-openrouter-key.ts", "src/app/api/astro/route.ts",
    "src/app/api/chat/route.ts", "src/app/api/settings/ai-key/route.ts",
}
ALLOWED_PREFIXES = ("docs/", "supabase/migrations/")

def fetch(url: str) -> bytes:
    headers = {"User-Agent": "NexusMind-Orbita-Knowledge-Sync"}
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()

def allowed(path: str) -> bool:
    if path in ALLOWED_EXACT:
        return True
    if path.startswith(ALLOWED_PREFIXES) and path.lower().endswith((".md", ".sql")):
        return True
    return False

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", default=os.getenv("ORBITA_GITHUB_REF", "main"))
    args = parser.parse_args()
    tree_url = f"https://api.github.com/repos/{OWNER}/{REPO}/git/trees/{args.ref}?recursive=1"
    tree = json.loads(fetch(tree_url))
    entries = [item["path"] for item in tree.get("tree", []) if item.get("type") == "blob" and allowed(item["path"])]
    if not entries:
        raise SystemExit("No allowlisted Orbita source files were found; refusing to clear the current corpus.")
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = []
    for source_path in sorted(entries):
        raw_url = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{args.ref}/{source_path}"
        content = fetch(raw_url).decode("utf-8", errors="replace")
        if re.search(r"(?im)^\\s*(?:OPENROUTER_API_KEY|SUPABASE_SERVICE_ROLE_KEY|GEMINI_API_KEY|CREDENTIALS_ENCRYPTION_KEY)\\s*=", content):
            print(f"Skipped possible secret-bearing source: {source_path}")
            continue
        target = DEST / (source_path.replace("/", "__") + ".md")
        header = (
            f"# Verified Orbita repository source\\n\\n"
            f"- Repository: https://github.com/{OWNER}/{REPO}\\n"
            f"- Ref: {args.ref}\\n- Source path: {source_path}\\n"
            f"- Retrieved by NexusMind allowlisted sync. This is repository content, not live customer data.\\n\\n"
            f"## Source content\\n\\n"
        )
        target.write_text(header + content, encoding="utf-8")
        manifest.append({"path": source_path, "file": str(target.relative_to(ROOT))})
    (DEST / "SYNC_MANIFEST.json").write_text(json.dumps({
        "repository": f"{OWNER}/{REPO}", "ref": args.ref, "files": manifest
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Synced {len(manifest)} allowlisted Orbita source files from {args.ref}.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
