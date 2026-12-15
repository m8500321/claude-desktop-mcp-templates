from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "hooks"))

import guard_secrets  # noqa: E402
import validate_mcp_config  # noqa: E402


def test_all_bundled_configs_pass_cleanly() -> None:
    config_files = sorted((ROOT / "configs").glob("*.json"))
    assert len(config_files) == 6
    for cfg in config_files:
        findings = validate_mcp_config.validate_file(cfg)
        assert findings == [], f"Unexpected findings in {cfg.name}: {findings}"


def test_detects_utf8_bom_and_trailing_comma(tmp_path: Path) -> None:
    bad = tmp_path / "bom_trailing.json"
    bad.write_bytes(
        b'\xef\xbb\xbf{"mcpServers": {"fs": {"command": "npx", "args": ["-y", "pkg",],}}}'
    )
    findings = validate_mcp_config.validate_file(bad)
    codes = {f.code for f in findings}
    assert "UTF8_BOM" in codes
    assert "TRAILING_COMMA" in codes


def test_detects_unescaped_windows_path(tmp_path: Path) -> None:
    bad = tmp_path / "win_path.json"
    bad.write_text(
        '{"mcpServers": {"fs": {"command": "npx", "args": ["C:\\Users\\alice\\work"]}}}',
        encoding="utf-8",
    )
    findings = validate_mcp_config.validate_file(bad)
    codes = {f.code for f in findings}
    assert "UNESCAPED_WINDOWS_PATH" in codes


def test_detects_plaintext_secret_and_overbroad_path(tmp_path: Path) -> None:
    risky = tmp_path / "risky.json"
    risky.write_text(
        json.dumps(
            {
                "mcpServers": {
                    "fs": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/"]},
                    "gh": {
                        "command": "npx",
                        "args": ["-y", "@modelcontextprotocol/server-github"],
                        "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_1234567890abcdefghij123456"},
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    findings = validate_mcp_config.validate_file(risky)
    codes = {f.code for f in findings}
    assert "OVERBROAD_PATH_GRANT" in codes
    assert "PLAINTEXT_SECRET" in codes


def test_guard_secrets_hook_blocks_env_and_force_push() -> None:
    assert guard_secrets.inspect_tool_payload({"tool_name": "Read", "tool_input": {"file_path": ".env.production"}})
    assert guard_secrets.inspect_tool_payload({"tool_name": "Read", "tool_input": {"file_path": "~/.ssh/id_ed25519"}})
    assert guard_secrets.inspect_tool_payload({"tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}})
    assert guard_secrets.inspect_tool_payload({"tool_name": "Bash", "tool_input": {"command": "rm -rf /tmp/build"}})
    assert guard_secrets.inspect_tool_payload({"tool_name": "Read", "tool_input": {"file_path": ".env.example"}}) is None
    assert guard_secrets.inspect_tool_payload({"tool_name": "Bash", "tool_input": {"command": "pytest -q"}}) is None


def test_guard_secrets_cli_exit_code_2() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "hooks" / "guard_secrets.py")],
        input='{"tool_name":"Read","tool_input":{"file_path":".env"}}',
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 2
    assert "Blocked access to sensitive path" in proc.stderr
