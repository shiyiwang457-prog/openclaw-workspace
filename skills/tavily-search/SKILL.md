---
name: tavily-search
description: "Tavily AI Search MCP - 智能搜索与信息检索。使用场景：需要搜索网络信息、研究某个主题、获取最新资讯、深度调研时使用。"
metadata:
  author: Tavily
  version: 1.0.0
  endpoint: https://mcp.tavily.com/mcp/
---

# Tavily Search MCP

使用 Tavily AI Search API 进行智能网络搜索。

## 配置

API Key: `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`

MCP Endpoint: `https://mcp.tavily.com/mcp/?tavilyApiKey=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`

## 使用方式

### 方式1: 使用 npx @modelcontextprotocol/inspector 测试
```bash
npx @modelcontextprotocol/inspector
# 在浏览器中配置 MCP URL
```

### 方式2: HTTP 直接调用
```bash
curl -X POST "https://mcp.tavily.com/mcp/?tavilyApiKey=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" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "tavily_search",
      "arguments": {
        "query": "搜索内容"
      }
    },
    "id": 1
  }'
```

### 方式3: OpenClaw 配置
添加 MCP 配置到 OpenClaw：
```yaml
# ~/.openclaw/mcp.yaml 或项目 mcp.yaml
mcpServers:
  tavily-search:
    url: https://mcp.tavily.com/mcp/?tavilyApiKey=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
    type: http
```

## 功能

- 智能网络搜索
- AI 摘要搜索结果
- 可信来源引用
- 支持深度搜索

## 与现有搜索工具对比

| 工具 | 类型 | 特点 |
|------|------|------|
| brave-search | API | 快速、隐私保护 |
| web_search | 内置 | OpenClaw 内置 |
| tavily-search | MCP | AI 增强、深度分析 |

## 状态

- MCP Endpoint: ✅ 已配置
- API Key: ✅ 已提供
- MCP连接: ✅ 已验证 (tavily-mcp v3.0.2)
- 搜索功能: ✅ 已测试

## 测试结果

**Initialize**: ✅ 成功
- Server: tavily-mcp v3.0.2
- Protocol: 2024-11-05

**List Tools**: ✅ 成功
- `tavily_search`: 搜索网络信息
  - query: 搜索查询
  - max_results: 最大结果数 (默认5)
  - search_depth: 搜索深度 (basic/advanced/fast/ultra-fast)

**Search Test**: ✅ 成功
- Query: "OpenClaw AI assistant"
- Response time: 0.87s
- Results: 包含 YouTube、GitHub 等相关结果

## 示例响应

```json
{
  "query": "搜索内容",
  "response_time": 0.87,
  "results": [
    {
      "url": "https://...",
      "title": "结果标题",
      "content": "结果摘要",
      "score": 0.9999
    }
  ]
}
```
