# Learnings Log

<!-- 
This file tracks corrections, knowledge gaps, best practices, and general learnings.
Format: ## [LRN-YYYYMMDD-XXX] category
-->

## Template

```markdown
## [LRN-YYYYMMDD-XXX] correction|knowledge_gap|best_practice
**Logged**: ISO-8601 timestamp
**Priority**: low | medium | high | critical
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config

### Summary
One-line description of what was learned

### Details
Full context: what happened, what was wrong, what's correct

### Suggested Action
Specific fix or improvement to make

### Metadata
- Source: conversation | error | user_feedback
- Related Files: path/to/file.ext
- Tags: tag1, tag2
- See Also: LRN-20250110-001 (if related to existing entry)

---
```

## Entries

## [LRN-20260303-001] best_practice
**Logged**: 2026-03-03T23:42:00+08:00
**Priority**: high
**Status**: resolved
**Area**: infra

### Summary
xiaohongshu-mcp 服务需要在启动目录放置 cookies.json 文件，而不是在 ~/.config/ 目录

### Details
尝试使用 xiaohongshu-mcp 发布小红书时，服务报告 "failed to load cookies: failed to read cookies from tmp file: open cookies.json: no such file or directory"。

发现 MCP 服务器在启动工作目录查找 cookies.json，而不是在 ~/.config/xiaohongshu-mcp/。

解决：将 cookies.json 复制到 ~/.openclaw/workspace/skills/xiaohongshu-mcp/ 目录下

### Suggested Action
- 启动 MCP 服务前，确保 cookies.json 在正确的位置
- 或使用符号链接: ln -s ~/.config/xiaohongshu-mcp/cookies.json ~/.openclaw/workspace/skills/xiaohongshu-mcp/

### Metadata
- Source: error
- Related Files: ~/.openclaw/workspace/skills/xiaohongshu-mcp/cookies.json
- Tags: xiaohongshu-mcp, cookie, deployment
- See Also: ERR-20260303-001

---

## [LRN-20260303-002] best_practice
**Logged**: 2026-03-03T23:45:00+08:00
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
xiaohongshu-mcp HTTP REST API 发布需要设置较长的超时时间（300秒以上）

### Details
使用 HTTP API POST /api/v1/publish 发布时，默认30秒超时不够用。实际发布流程包括：
1. 浏览器初始化
2. 页面加载
3. 图片上传（多张）
4. 填写标题和正文
5. 添加标签
6. 点击发布按钮

整个过程耗时约28秒，建议设置300秒超时

### Suggested Action
- curl 使用 --max-time 300
- Python requests 使用 timeout=300

### Metadata
- Source: error
- Related Files: xiaohongshu-mcp 发布脚本
- Tags: xiaohongshu-mcp, api, timeout

---

## [LRN-20260304-001] best_practice
**Logged**: 2026-03-04T00:02:00+08:00
**Priority**: medium
**Status**: active
**Area**: infra

### Summary
Tavily MCP 远程服务器配置成功，提供 AI 增强搜索能力

### Details
配置了 Tavily MCP (tavily-mcp v3.0.2)，支持智能网络搜索：
- MCP Endpoint: https://mcp.tavily.com/mcp/
- 响应时间: ~0.87秒
- 支持参数: query, max_results, search_depth (basic/advanced/fast/ultra-fast)
- 返回结果包含: url, title, content, score

相比内置 web_search，Tavily 提供 AI 增强的搜索结果和评分。

### Suggested Action
- 需要深度研究时使用 search_depth=advanced
- 需要快速答案时使用 search_depth=fast
- 已创建 skill: ~/.openclaw/workspace/skills/tavily-search/

### Metadata
- Source: user_request
- Related Files: ~/.openclaw/workspace/skills/tavily-search/SKILL.md
- Tags: tavily, mcp, search, remote
- See Also: LRN-20260303-001 (xiaohongshu-mcp)

---

## [LRN-20260317-001] correction
**Logged**: 2026-03-17T20:35:00+08:00
**Priority**: high
**Status**: active
**Area**: docs

### Summary
用户强调需要理解清楚再行动，不能假设

### Details
在讨论 AI 工作流架构时，用户问"acpx 和 OpenViking 有什么区别"，我一开始没确认用户电脑里是否已有相关 skill，直接假设需要全新安装。

实际上用户电脑里已有 `self-improving-agent` skill，我应该先检查现有环境，而不是直接安装新的。

### Suggested Action
- 每次用户问"能不能做 X"，先检查现有环境
- 使用 `memory_search` 和 `exec` 检查已有 skills
- 确认现状后再给出方案

### Metadata
- Source: user_feedback
- Related Files: ~/.openclaw/workspace/skills/self-improving-agent/SKILL.md
- Tags: assumption, verification, best_practice

---

<!-- Add new entries above this line -->
