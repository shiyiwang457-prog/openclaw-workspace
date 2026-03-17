# Errors Log

<!--
This file tracks command failures, exceptions, and unexpected errors.
Format: ## [ERR-YYYYMMDD-XXX] skill_or_command_name
-->

## Template

```markdown
## [ERR-YYYYMMDD-XXX] skill_or_command_name
**Logged**: ISO-8601 timestamp
**Priority**: high
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config

### Summary
Brief description of what failed

### Error
```
Actual error message or output
```

### Context
- Command/operation attempted
- Input or parameters used
- Environment details if relevant

### Suggested Fix
If identifiable, what might resolve this

### Metadata
- Reproducible: yes | no | unknown
- Related Files: path/to/file.ext
- See Also: ERR-20250110-001 (if recurring)

---
```

## Entries

## [ERR-20260303-001] xiaohongshu-mcp
**Logged**: 2026-03-03T23:35:00+08:00
**Priority**: medium
**Status**: workaround_found
**Area**: infra

### Summary
MCP 协议 tools/call 调用失败，返回 "method 'tools/call' is invalid during session initialization"

### Error
```
{
  "jsonrpc": "2.0",
  "id": 2,
  "error": {
    "code": 0,
    "message": "method \"tools/call\" is invalid during session initialization"
  }
}
```

### Context
- 按照 MCP 2024-11-05 协议标准调用
- Initialize 成功
- notifications/initialized 已发送
- 但 tools/call 始终返回在 initialization 状态

### Suggested Fix
使用 HTTP REST API 替代 MCP 协议：
```
POST http://localhost:18060/api/v1/publish
```

### Metadata
- Reproducible: yes
- Related Files: xiaohongshu-mcp v2.0.0
- See Also: LRN-20260303-001

---

<!-- Add new entries above this line -->
