# GitHub 发布与 Awesome Lists 投稿即用包

> 推送前请将 `m8500321` 替换为你的实际 GitHub 账号或组织名。

## 1. 一键初始化并推送到 GitHub

```powershell
cd D:\projects\CCHelloMarketContent\outputs\20261216-github-linkable-assets\claude-desktop-mcp-templates
git init -b main
git add .
git commit -m "feat: initial release of Claude Desktop MCP templates, PreToolUse guard hook, and validator CLI"
gh repo create m8500321/claude-desktop-mcp-templates --public --source=. --remote=origin --push --description "Production-hardened Claude Desktop MCP configs, PreToolUse secret guard hooks, Cowork briefs, and zero-dependency JSON validator CLI"
gh repo edit m8500321/claude-desktop-mcp-templates --add-topic claude,claude-desktop,claude-code,mcp,model-context-protocol,ai-security,developer-tools
```

## 2. Awesome Lists Pull Request 条目（复制即用）

### A. `awesome-mcp-servers` / `awesome-mcp-clients`（Utilities / Developer Tools 分区）

```markdown
- [claude-desktop-mcp-templates](https://github.com/m8500321/claude-desktop-mcp-templates) - Least-privilege `claude_desktop_config.json` bundles, a zero-dependency Python validator CLI (BOM, trailing commas, Windows path escaping, secret leak detection), and Cowork folder-isolation templates.
```

### B. `awesome-claude-code`（Hooks / Security / Tooling 分区）

```markdown
- [claude-desktop-mcp-templates](https://github.com/m8500321/claude-desktop-mcp-templates) - 5-layer `.claude/settings.json` security baseline, runnable `PreToolUse` secret-guard Python hook (`guard_secrets.py`), and MCP config static linter.
```

### C. PR 说明模板（克制、技术导向）

```markdown
### Summary
Adds `claude-desktop-mcp-templates` (MIT licensed):
- 6 least-privilege `claude_desktop_config.json` templates (isolated filesystem, SQLite, read-only PostgreSQL, GitHub + Fetch, Playwright, Academic Research)
- Zero-dependency Python CLI (`scripts/validate_mcp_config.py`) catching UTF-8 BOM, trailing commas, unescaped Windows backslashes, plaintext token leaks, and overly broad filesystem mounts
- Runnable Claude Code `PreToolUse` hook (`hooks/guard_secrets.py`) with automated pytest coverage

### Checklist
- [x] MIT licensed & open source
- [x] Zero third-party dependencies for CLI & hooks
- [x] Verified with automated unit tests (`pytest -q`)
```
