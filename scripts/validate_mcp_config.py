#!/usr/bin/env python3
r"""Zero-dependency static validator & security linter for claude_desktop_config.json.

Detects the most common causes of Claude Desktop MCP startup failures and security regressions:
1. UTF-8 BOM (EF BB BF) header that breaks strict JSON parsers
2. Trailing commas before '}' or ']'
3. Unescaped Windows backslashes inside quoted paths (e.g. "C:\\Users\\..." vs "C:\Users\...")
4. Schema issues (missing mcpServers object, missing command/args)
5. Hardcoded plaintext API keys / tokens instead of env var references
6. Overly broad filesystem grants (root '/', drive root 'C:\\', or raw home dir)

Usage:
    python scripts/validate_mcp_config.py path/to/claude_desktop_config.json
    python scripts/validate_mcp_config.py configs/ --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

UTF8_BOM = b"\xef\xbb\xbf"

TRAILING_COMMA_RE = re.compile(r",\s*([}\]])")
UNESCAPED_WIN_PATH_RE = re.compile(r'"[A-Za-z]:\\(?![\\/"bfnrtu])')

PLAINTEXT_SECRET_PATTERNS = (
    ("anthropic_key", re.compile(r"sk-ant-[A-Za-z0-9_-]{16,}")),
    ("openai_key", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{24,}")),
    ("github_pat", re.compile(r"(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}")),
    ("github_fine_grained", re.compile(r"github_pat_[A-Za-z0-9_]{24,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("slack_token", re.compile(r"xox[baprs]-[0-9A-Za-z-]{16,}")),
    ("postgres_password_literal", re.compile(r"postgres(?:ql)?://[^:\s/]+:(?!REPLACE_WITH_|YOUR_|\$\{)[^@\s]{6,}@", re.IGNORECASE)),
)

BROAD_PATH_PATTERNS = (
    re.compile(r"^/$"),
    re.compile(r"^[A-Za-z]:[/\\]?$"),
    re.compile(r"^~/?$"),
    re.compile(r"^/Users/[^/]+/?$"),
    re.compile(r"^/home/[^/]+/?$"),
    re.compile(r"^[A-Za-z]:[/\\]Users[/\\][^/\\]+[/\\]?$", re.IGNORECASE),
    re.compile(r"^(/etc|/var|/usr|C:/Windows|C:\\Windows)$", re.IGNORECASE),
)

PLACEHOLDER_HINTS = ("YOUR_", "REPLACE_", "${", "<", "EXAMPLE")


@dataclass
class Finding:
    severity: str  # "ERROR" or "WARN"
    code: str
    message: str
    file: str


def _is_placeholder(value: str) -> bool:
    upper = value.upper()
    return any(hint in upper for hint in PLACEHOLDER_HINTS)


def validate_file(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    file_label = str(path)

    if not path.exists():
        return [Finding("ERROR", "FILE_NOT_FOUND", f"Config file not found: {path}", file_label)]

    raw_bytes = path.read_bytes()
    if raw_bytes.startswith(UTF8_BOM):
        findings.append(
            Finding(
                "ERROR",
                "UTF8_BOM",
                "File starts with UTF-8 BOM (EF BB BF). Re-save as plain UTF-8 without BOM.",
                file_label,
            )
        )
        text = raw_bytes.decode("utf-8-sig", errors="replace")
    else:
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            return [Finding("ERROR", "INVALID_UTF8", f"File is not valid UTF-8: {exc}", file_label)]

    if TRAILING_COMMA_RE.search(text):
        findings.append(
            Finding(
                "ERROR",
                "TRAILING_COMMA",
                "Detected trailing comma before '}' or ']'. Standard JSON forbids trailing commas.",
                file_label,
            )
        )

    if UNESCAPED_WIN_PATH_RE.search(text):
        findings.append(
            Finding(
                "ERROR",
                "UNESCAPED_WINDOWS_PATH",
                "Detected unescaped Windows backslash in path string. Use forward slashes (C:/...) or double backslashes (C:\\\\...).",
                file_label,
            )
        )

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        findings.append(
            Finding(
                "ERROR",
                "JSON_SYNTAX",
                f"JSON parse error at line {exc.lineno}, column {exc.colno}: {exc.msg}",
                file_label,
            )
        )
        return findings

    if not isinstance(data, dict):
        findings.append(Finding("ERROR", "ROOT_NOT_OBJECT", "Top-level JSON value must be an object.", file_label))
        return findings

    servers = data.get("mcpServers")
    if not isinstance(servers, dict) or not servers:
        findings.append(
            Finding(
                "ERROR",
                "MISSING_MCP_SERVERS",
                "Top-level 'mcpServers' must be a non-empty object mapping server names to configs.",
                file_label,
            )
        )
        return findings

    for name, cfg in servers.items():
        if not isinstance(cfg, dict):
            findings.append(Finding("ERROR", "INVALID_SERVER_ENTRY", f"Server '{name}' must be a JSON object.", file_label))
            continue

        command = cfg.get("command")
        url = cfg.get("url")
        if not command and not url:
            findings.append(
                Finding(
                    "ERROR",
                    "MISSING_COMMAND_OR_URL",
                    f"Server '{name}' must specify either 'command' (stdio) or 'url' (remote HTTP/SSE).",
                    file_label,
                )
            )

        args = cfg.get("args", [])
        if args is not None and not isinstance(args, list):
            findings.append(Finding("ERROR", "INVALID_ARGS", f"Server '{name}' field 'args' must be a list of strings.", file_label))
            args = []

        # Inspect args for overly broad filesystem mounts and plaintext secrets
        for arg in args:
            if not isinstance(arg, str):
                findings.append(Finding("ERROR", "NON_STRING_ARG", f"Server '{name}' has non-string arg: {arg!r}", file_label))
                continue

            if not _is_placeholder(arg):
                for pat in BROAD_PATH_PATTERNS:
                    if pat.match(arg.strip()):
                        findings.append(
                            Finding(
                                "WARN",
                                "OVERBROAD_PATH_GRANT",
                                f"Server '{name}' grants overly broad path '{arg}'. Mount a dedicated subfolder instead.",
                                file_label,
                            )
                        )
                        break

            for secret_name, secret_re in PLAINTEXT_SECRET_PATTERNS:
                if secret_re.search(arg) and not _is_placeholder(arg):
                    findings.append(
                        Finding(
                            "ERROR",
                            "PLAINTEXT_SECRET",
                            f"Server '{name}' appears to contain a hardcoded secret ({secret_name}) in args.",
                            file_label,
                        )
                    )

        env = cfg.get("env", {})
        if env is not None:
            if not isinstance(env, dict):
                findings.append(Finding("ERROR", "INVALID_ENV", f"Server '{name}' field 'env' must be an object.", file_label))
            else:
                for env_k, env_v in env.items():
                    if not isinstance(env_v, str):
                        findings.append(
                            Finding("ERROR", "NON_STRING_ENV", f"Server '{name}' env '{env_k}' must be a string.", file_label)
                        )
                        continue
                    for secret_name, secret_re in PLAINTEXT_SECRET_PATTERNS:
                        if secret_re.search(env_v) and not _is_placeholder(env_v):
                            findings.append(
                                Finding(
                                    "ERROR",
                                    "PLAINTEXT_SECRET",
                                    f"Server '{name}' env '{env_k}' contains a live secret ({secret_name}). Use an env reference or secret manager.",
                                    file_label,
                                )
                            )

    return findings


def collect_targets(paths: list[str]) -> list[Path]:
    targets: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            targets.extend(sorted(p.glob("*.json")))
        else:
            targets.append(p)
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Claude Desktop MCP JSON config files.")
    parser.add_argument("targets", nargs="+", help="One or more JSON files or directories containing JSON configs.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON output.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as non-zero exit failures.")
    args = parser.parse_args(argv)

    files = collect_targets(args.targets)
    all_findings: list[Finding] = []
    for target in files:
        all_findings.extend(validate_file(target))

    errors = [f for f in all_findings if f.severity == "ERROR"]
    warns = [f for f in all_findings if f.severity == "WARN"]

    if args.as_json:
        print(
            json.dumps(
                {
                    "files_checked": len(files),
                    "errors": len(errors),
                    "warnings": len(warns),
                    "findings": [asdict(f) for f in all_findings],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(f"Checked {len(files)} file(s): {len(errors)} error(s), {len(warns)} warning(s)")
        for f in all_findings:
            print(f"  [{f.severity}] {f.code} ({f.file}): {f.message}")

    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
