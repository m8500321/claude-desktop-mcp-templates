# claude-desktop-mcp-templates

Production-hardened **Claude Desktop (19.x)** & **Claude Code (2.1.x)** configuration templates, least-privilege `PreToolUse` security hooks, structured **Cowork** `TASK_BRIEF.md` playbooks, and a zero-dependency Python validator CLI.

> **中文导览**：本仓库整理了面向 **Claude Desktop 19.x** 与 **Claude Code 2.1.x** 的 6 套最小权限 `claude_desktop_config.json` 模板、防 `.env`/高危命令泄密的 `PreToolUse` 钩子脚本、4 套 Cowork 目录隔离任务书，以及零依赖 Python 配置静态校验工具（检测 UTF-8 BOM、尾随逗号、Windows 反斜杠转义、明文密钥与根目录越权挂载）。

---

## Why This Repo Exists

Most "Claude MCP config failed to start" issues come from four repeatable pitfalls:

1. **Silent JSON syntax errors**: UTF-8 BOM headers written by Windows Notepad, trailing commas, or unescaped Windows paths (`C:\Users\...` instead of `C:\\Users\\...` or `C:/Users/...`).
2. **Over-scoped filesystem access**: Mounting `C:\`, `/`, or `$HOME` directly instead of an isolated workspace subfolder.
3. **Plaintext credentials committed or leaked**: Hardcoding live API tokens directly inside `claude_desktop_config.json` or letting a shell tool read `.env` / `~/.ssh/`.
4. **Unstructured Cowork folders**: Mixing raw source documents and generated deliverables in one directory.

---

## What's Inside

| Path | Purpose | Highlights |
| --- | --- | --- |
| `configs/` | 6 least-privilege `claude_desktop_config.json` bundles | Filesystem isolated, SQLite + Filesystem, PostgreSQL read-only, GitHub + Fetch, Playwright Dev, Research Academic |
| `hooks/settings.json` | 5-layer Claude Code permission matrix | `PreToolUse` → `deny` → `ask` → `mode` → `allow` deterministic guardrails |
| `hooks/guard_secrets.py` | Runnable `PreToolUse` hook script (Python 3.9+) | Blocks `.env`, `~/.ssh`, cloud credentials, `rm -rf`, `git push --force`, `curl \| sh` (exit code `2`) |
| `cowork/` | 4 industry `TASK_BRIEF.md` playbooks | `01_Input/` (read-only) + `02_Deliverables/` isolation for Finance, Legal, Academic PDFs, and Weekly Ops |
| `scripts/validate_mcp_config.py` | Zero-dependency JSON & security linter CLI | Checks BOM, trailing commas, Windows backslashes, schema, plaintext secrets, and root/home path grants |
| `tests/test_validate_mcp_config.py` | Automated `pytest` regression suite | Validates all bundled configs, linter edge cases, and `guard_secrets.py` hook decisions |

---

## Quick Start

### 1. Validate your local `claude_desktop_config.json`

Requires only Python 3.9+ (standard library only, no `pip install`):

```bash
# macOS
python3 scripts/validate_mcp_config.py "$HOME/Library/Application Support/Claude/claude_desktop_config.json"

# Windows (PowerShell)
python scripts/validate_mcp_config.py "$env:APPDATA\Claude\claude_desktop_config.json"

# Validate all bundled templates in this repo
python scripts/validate_mcp_config.py configs/
```

Add `--json` for CI / automated editor integrations:

```bash
python scripts/validate_mcp_config.py configs/ --json
```

### 2. Enable deterministic `PreToolUse` secret protection in Claude Code

Copy `hooks/settings.json` and `hooks/guard_secrets.py` into your repository's `.claude/` directory:

```bash
mkdir -p .claude/hooks
cp hooks/settings.json .claude/settings.json
cp hooks/guard_secrets.py .claude/hooks/guard_secrets.py
```

Verify the hook blocks `.env` reads and dangerous commands (exit code `2`):

```bash
echo '{"tool_name":"Read","tool_input":{"file_path":".env.production"}}' | python3 .claude/hooks/guard_secrets.py
echo "exit=$?"   # expected: exit=2
```

### 3. Run the full test suite

```bash
pytest -q
```

---

## Bundled MCP Config Templates

| File | Servers Included | Recommended Use Case |
| --- | --- | --- |
| `configs/01-filesystem-isolated.json` | `filesystem` | General desktop drafting inside a single sandboxed workspace folder |
| `configs/02-sqlite-and-filesystem.json` | `sqlite`, `filesystem` | Local BI, CSV reconciliation, and ad-hoc SQLite analytics |
| `configs/03-postgres-readonly.json` | `postgres` (read-only URI) | Safe schema inspection & read-only query analysis against staging DBs |
| `configs/04-github-and-fetch.json` | `github`, `fetch` | Issue triage, PR summaries, and technical documentation lookup |
| `configs/05-playwright-dev.json` | `playwright`, `filesystem` | Local frontend UI verification, DOM inspection, and visual QA |
| `configs/06-research-academic.json` | `filesystem`, `fetch`, `memory` | Multi-PDF literature review with structured note persistence |

---

## Interactive Web Tools & Reference Guides

Prefer generating configs visually or triaging desktop MCP logs in the browser?

- **Visual MCP Config Generator**: [cchello.com/tools/mcp-config-generator](https://cchello.com/tools/mcp-config-generator/)
- **Cowork Task Brief Builder**: [cchello.com/tools/cowork-task-builder](https://cchello.com/tools/cowork-task-builder/)
- **Claude Code 5-Layer Permission & OS Sandbox Architecture Guide**: [open-claudecode.com/guides/claude-code-permissions-and-sandbox](https://open-claudecode.com/guides/claude-code-permissions-and-sandbox/)
- **Desktop MCP Log Triage & `.mcpb` Diagnostics**: [claudeu.com/tools/mcp-log-triage](https://claudeu.com/tools/mcp-log-triage/)

---

## License

Released under the [MIT License](LICENSE). Contributions and additional sanitized workflow templates are welcome via Pull Request.
