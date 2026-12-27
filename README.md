# claude-desktop-mcp-templates

[![CI](https://github.com/m8500321/claude-desktop-mcp-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/m8500321/claude-desktop-mcp-templates/actions/workflows/ci.yml)
[![Live Validator](https://img.shields.io/badge/Live_Validator-GitHub_Pages-38bdf8.svg)](https://m8500321.github.io/claude-desktop-mcp-templates/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Production-hardened **Claude Desktop (`20.3155.1` / `19.x`)** & **Claude Code (`2.1.358+`)** configuration templates (Claude Opus 5.6 / Sonnet 5.6 ready), least-privilege `PreToolUse` security hooks, structured **Cowork** `TASK_BRIEF.md` playbooks, an **[offline browser validator](https://m8500321.github.io/claude-desktop-mcp-templates/)**, and a zero-dependency Python CLI.

> **中文导览**：本仓库整理了面向 **Claude Desktop 20.x（20.3155.1）** 与 **Claude Code 2.1.358+（支持 Opus 5.6 / Sonnet 5.6）** 的 7 套最小权限 `claude_desktop_config.json` 模板、防 `.env`/高危命令泄密的 `PreToolUse` 钩子脚本、4 套 Cowork 目录隔离任务书，以及 **[在线浏览器校验台](https://m8500321.github.io/claude-desktop-mcp-templates/)** 与零依赖 Python 静态校验 CLI。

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
| `configs/07-claude-56-code-dev.json` | `filesystem`, `fetch` | Minimal-surface Claude Opus 5.6 / Sonnet 5.6 project coding workspace |

---

## Interactive Web Tools, 5.6 Guides & Sister MIT Repos

- **Offline Browser MCP Validator (GitHub Pages)**: [m8500321.github.io/claude-desktop-mcp-templates](https://m8500321.github.io/claude-desktop-mcp-templates/)
- **Visual MCP Config Generator**: [cchello.com/tools/mcp-config-generator](https://cchello.com/tools/mcp-config-generator/?utm_source=github&utm_medium=oss&utm_campaign=mcp_templates&utm_content=readme_mcp_gen)
- **Cowork Task Brief Builder**: [cchello.com/tools/cowork-task-builder](https://cchello.com/tools/cowork-task-builder/?utm_source=github&utm_medium=oss&utm_campaign=mcp_templates&utm_content=readme_cowork)
- **Claude Opus 5.6 & Sonnet 5.6 + Desktop 20.3155.1 Guide**: [cchello.com/docs/claude-opus-5-6-sonnet-5-6](https://cchello.com/docs/claude-opus-5-6-sonnet-5-6?utm_source=github&utm_medium=oss&utm_campaign=mcp_templates&utm_content=readme_56_guide)
- **Claude Code 5-Layer Permission & OS Sandbox Architecture Guide**: [open-claudecode.com/guides/claude-code-permissions-and-sandbox](https://open-claudecode.com/guides/claude-code-permissions-and-sandbox/?utm_source=github&utm_medium=oss&utm_campaign=mcp_templates&utm_content=readme_sandbox)
- **Desktop MCP Log Triage & `.mcpb` Diagnostics**: [claudeu.com/tools/mcp-log-triage](https://claudeu.com/tools/mcp-log-triage/?utm_source=github&utm_medium=oss&utm_campaign=mcp_templates&utm_content=readme_triage)
- **Sister MIT Repos**: [`claude-5-6-toolkit`](https://github.com/m8500321/claude-5-6-toolkit) · [`agent-skills-zh`](https://github.com/m8500321/agent-skills-zh) · [`claude-desktop-cn-toolkit`](https://github.com/m8500321/claude-desktop-cn-toolkit)

---

## License

Released under the [MIT License](LICENSE). Contributions and additional sanitized workflow templates are welcome via Pull Request.
