---
name: rube-mcp-connector
description: "Rube MCP 连接器配置。用于连接 BambooHR、GitHub、Linear 等第三方服务。作为 bamboohr-automation 的前置依赖。"
metadata:
  endpoint: https://rube.app/mcp
---

# Rube MCP 配置

Rube MCP 提供第三方服务集成，无需自己管理API密钥。

## MCP Endpoint

```
https://rube.app/mcp
```

## 使用方法

### 1. 添加 MCP Server

**OpenClaw 配置**:
```yaml
# mcp.yaml
mcpServers:
  rube:
    url: https://rube.app/mcp
    type: http
```

**直接 HTTP 调用**:
```bash
curl -X POST https://rube.app/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "initialize",
    "params": {"protocolVersion": "2024-11-05", ...},
    "id": 1
  }'
```

### 2. 关键工具

| 工具 | 说明 |
|------|------|
| `RUBE_SEARCH_TOOLS` | 搜索可用工具 |
| `RUBE_MANAGE_CONNECTIONS` | 管理连接（添加/删除/认证） |

### 3. BambooHR 连接流程

```
1. 调用 RUBE_SEARCH_TOOLS
   → 查看可用的 BambooHR 工具
   
2. 调用 RUBE_MANAGE_CONNECTIONS
   {
     "toolkit": "bamboohr",
     "action": "connect"
   }
   → 返回认证链接
   
3. 用户访问认证链接完成 OAuth
   
4. 再次调用 RUBE_MANAGE_CONNECTIONS
   → 确认状态为 ACTIVE
   
5. 开始调用 BambooHR 工具
   - BAMBOOHR_GET_ALL_EMPLOYEES
   - BAMBOOHR_GET_EMPLOYEE
   - ...
```

## BambooHR 可用工具

连接成功后，Rube MCP 会暴露以下工具：

| 工具名 | 功能 |
|--------|------|
| BAMBOOHR_GET_ALL_EMPLOYEES | 获取员工目录 |
| BAMBOOHR_GET_EMPLOYEE | 获取员工详情 |
| BAMBOOHR_EMPLOYEE_GET_CHANGED | 检测变更 |
| BAMBOOHR_GET_META_TIME_OFF_TYPES | 休假类型 |
| BAMBOOHR_GET_TIME_OFF_BALANCES | 休假余额 |
| BAMBOOHR_GET_TIME_OFF_REQUESTS | 休假申请列表 |
| BAMBOOHR_CREATE_TIME_OFF_REQUEST | 创建休假申请 |
| BAMBOOHR_UPDATE_TIME_OFF_REQUEST | 更新休假申请 |
| BAMBOOHR_UPDATE_EMPLOYEE | 更新员工信息 |
| BAMBOOHR_DEPENDENTS_GET_ALL | 家属列表 |
| BAMBOOHR_BENEFIT_GET_COVERAGES | 福利覆盖 |

## 状态

- MCP Endpoint: ✅ 已配置 (https://rube.app/mcp)
- 连接测试: ⚠️ 需要授权 (401 invalid_token)
- 连接认证: ⏳ 待完成（需要Rube账号和BambooHR账号）
- 工具可用性: ⏳ 待测试

## 授权说明

Rube MCP 需要授权token。根据官方文档：

1. 访问 https://rube.app 注册账号
2. 获取 API Key 或配置 OAuth
3. 在 MCP 请求中包含授权信息

**当前状态**: 等待用户提供Rube MCP授权信息

## 前置要求

需要有效的 BambooHR 账号才能完成认证流程。
