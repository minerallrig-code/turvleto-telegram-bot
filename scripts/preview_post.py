#!/usr/bin/env python3
"""Validate and preview an approved Telegram post. Never sends messages."""
import argparse
import hashlib
import json
import sys
from pathlib import Path


def load_allowlist(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    aliases = data.get("destinations")
    if not isinstance(aliases, list) or not all(isinstance(x, str) and x.strip() for x in aliases):
        raise ValueError("destinations must be a list of non-empty aliases")
    if len(set(aliases)) != len(aliases):
        raise ValueError("destination aliases must be unique")
    return set(aliases)


def build_preview(draft, destination, allowlist):
    if draft.get("status") != "approved":
        raise ValueError("draft status must be exactly 'approved'")
    text = draft.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("draft text must be non-empty")
    if len(text) > 4096:
        raise ValueError("draft text exceeds 4096 characters")
    if any(ord(ch) < 32 and ch not in "\n\r\t" for ch in text):
        raise ValueError("draft contains unsupported control characters")
    if destination not in allowlist:
        raise ValueError("destination alias is not allowlisted")
    key = hashlib.sha256((destination + "\0" + text).encode("utf-8")).hexdigest()
    return {"mode": "dry_run", "send_performed": False, "destination_alias": destination,
            "text": text, "character_count": len(text), "idempotency_key": key,
            "approval_status": "approved"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--allowlist", type=Path, default=Path("config/destinations.json"))
    args = parser.parse_args()
    try:
        draft = json.loads(args.draft.read_text(encoding="utf-8"))
        if not isinstance(draft, dict):
            raise ValueError("draft root must be a JSON object")
        result = build_preview(draft, args.destination, load_allowlist(args.allowlist))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
