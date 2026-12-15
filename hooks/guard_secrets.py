#!/usr/bin/env python3
"""Deterministic PreToolUse security guard hook for Claude Code.

Reads the Claude Code hook JSON payload from stdin.
- Exits 0 when the tool call is allowed.
- Exits 2 and prints a clear diagnostic message to stderr when blocked.

Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import PurePath
from typing import Any

SENSITIVE_PATH_PATTERNS = (
    re.compile(r"(^|[\\/])\.env(\.[A-Za-z0-9_.-]+)?$", re.IGNORECASE),
    re.compile(r"(^|[\\/])\.ssh([\\/]|$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])\.aws([\\/]|$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])\.gnupg([\\/]|$)", re.IGNORECASE),
    re.compile(r"(^|[\\/])id_(rsa|ed25519|ecdsa)(\.pub)?$", re.IGNORECASE),
    re.compile(r"\.(pem|p12|pfx|key|jks)$", re.IGNORECASE),
    re.compile(r"(^|[\\/])secrets?\.(ya?ml|json|toml)$", re.IGNORECASE),
)

ALLOWED_ENV_EXAMPLES = (".env.example", ".env.sample", ".env.template")

DANGEROUS_COMMAND_PATTERNS = (
    (re.compile(r"\brm\s+-(?:[a-zA-Z]*r[a-zA-Z]*f|[a-zA-Z]*f[a-zA-Z]*r)\b"), "destructive recursive delete (rm -rf)"),
    (re.compile(r"\bgit\s+push\b.*(?:\s--force\b|\s-f\b|\s--force-with-lease\b)"), "force push (git push --force)"),
    (re.compile(r"\bgit\s+reset\s+--hard\b"), "destructive git reset --hard"),
    (re.compile(r"\b(curl|wget)\b[^|]*\|\s*(sh|bash|zsh|pwsh|powershell)\b", re.IGNORECASE), "remote script pipe execution"),
    (re.compile(r"\b(cat|type|head|tail|less|more|sed|awk|grep|rg)\b[^\n]*\.env(\.[A-Za-z0-9_.-]+)?\b", re.IGNORECASE), "shell access to .env file"),
    (re.compile(r"\b(printenv|env|export\s+-p|Get-ChildItem\s+Env:)\b", re.IGNORECASE), "environment variable dump"),
)


def is_sensitive_path(raw_path: str) -> str | None:
    normalized = raw_path.strip().replace("\\", "/")
    if not normalized:
        return None
    basename = PurePath(normalized).name.lower()
    if basename in ALLOWED_ENV_EXAMPLES:
        return None
    for pattern in SENSITIVE_PATH_PATTERNS:
        if pattern.search(normalized):
            return f"Blocked access to sensitive path '{raw_path}' (matched {pattern.pattern})"
    return None


def inspect_tool_payload(payload: dict[str, Any]) -> str | None:
    tool_name = str(payload.get("tool_name") or "").strip()
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None

    if tool_name in {"Read", "Edit", "Write", "MultiEdit"}:
        for key in ("file_path", "path", "target_file"):
            value = tool_input.get(key)
            if isinstance(value, str):
                reason = is_sensitive_path(value)
                if reason:
                    return reason

    if tool_name == "Bash":
        command = str(tool_input.get("command") or "")
        for pattern, label in DANGEROUS_COMMAND_PATTERNS:
            if pattern.search(command):
                # Allow inspecting .env.example / .env.sample in shell commands
                if ".env" in label and any(ex in command.lower() for ex in ALLOWED_ENV_EXAMPLES):
                    if not re.search(r"\.env(?![.\w]*(?:example|sample|template))\b", command, re.IGNORECASE):
                        continue
                return f"Blocked dangerous Bash command ({label}): {command[:140]}"

    return None


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"[guard_secrets] Malformed hook JSON payload: {exc}", file=sys.stderr)
        return 2

    if not isinstance(payload, dict):
        return 0

    reason = inspect_tool_payload(payload)
    if reason:
        print(f"[guard_secrets] {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
