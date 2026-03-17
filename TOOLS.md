# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

## Search Tools (搜索工具)

### Web Search Options (可用搜索工具)

| 工具 | 命令/方法 | 特点 | 速度 | 适用场景 |
|------|----------|------|------|----------|
| **brave-search** | `web_search` | 内置，隐私保护 | 快 | 日常快速搜索 |
| **tavily-search** | MCP 调用 | AI增强，带评分 | ~0.87s | 深度研究、需要AI分析 |

### Tavily Search MCP

**Endpoint**: `https://mcp.tavily.com/mcp/?tavilyApiKey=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`

**使用方式**:
```python
# MCP调用
{
  "method": "tools/call",
  "params": {
    "name": "tavily_search",
    "arguments": {
      "query": "搜索内容",
      "max_results": 5,
      "search_depth": "advanced"  # basic/advanced/fast/ultra-fast
    }
  }
}
```

**深度模式选择**:
- `basic` - 基础搜索（默认）
- `advanced` - 深度搜索，更全面的结果
- `fast` - 快速低延迟
- `ultra-fast` - 极速模式

---

## HR Tools (人力资源工具)

### BambooHR Automation
**Skill**: `bamboohr-automation`
**依赖**: Rube MCP (https://rube.app/mcp)
**状态**: 已安装，待授权

**功能**:
- 员工目录查询
- 休假管理
- 员工信息更新
- 家属与福利管理

**使用前提**:
1. Rube MCP 授权
2. BambooHR 账号连接

### Rube MCP
**Endpoint**: https://rube.app/mcp
**用途**: 第三方服务集成（BambooHR、GitHub、Linear等）
**状态**: 已配置，401未授权

---

## Legal Tools (法务工具)

### 合同审查
**Skills**: `contract-analyzer`, `contract-review`
**功能**: 智能合同分析，风险识别

**工作流程**:
1. 识别合同类型
2. 提取关键条款（财务、期限、IP、责任）
3. 标记风险条款 🚨⚠️
4. 对比行业标准
5. 提供谈判建议

**使用场景**:
- 雇佣合同审查
- NDA分析
- 服务协议评估
- SaaS供应商合同

### 法律思维框架
**Skill**: `legal`
**框架**: IRAC (Issue-Rule-Application-Conclusion)

**步骤**:
1. Jurisdiction (确定管辖地)
2. Facts (事实收集)
3. Issues (问题识别)
4. Law (法律适用)
5. Application (应用到事实)
6. Risk (风险评估)
7. Action (行动建议)

**⚠️ 免责声明**: 提供法律信息分析，不构成法律建议

### PDF处理
**Skills**: `pdf`, `document-pdf`
**功能**: PDF创建、提取、合并、表单填写

**工具选择**:
| 任务 | 工具 | 语言 |
|------|------|------|
| 创建PDF | pdfkit | Node.js |
| 创建PDF | ReportLab | Python |
| 提取文本 | pdfplumber | Python |
| OCR扫描 | PyMuPDF + Tesseract | Python |
| 提取表格 | Camelot | Python |
| 合并分割 | pypdf | Python |
| 填写表单 | pdf-lib | Node.js |
| HTML转PDF | Puppeteer | Node.js |

---

## E-commerce Tools (电商工具)

### FastMoss TikTok选品
**Skill**: `fastmoss`
**功能**: TikTok电商数据分析、智能选品
**API**: https://openapi.fastmoss.com
**状态**: 已安装，已配置API凭证

**核心模块**:
- `api_client.py` - FastMoss API客户端
- `product_analyzer.py` - 智能五维评分
- `report_generator.py` - 可视化报告
- `daily_workflow.py` - 每日定时工作流

**评分维度**:
1. 趋势强度 (25%) - 销量/GMV趋势
2. 市场潜力 (20%) - 增长空间
3. 竞争环境 (20%) - 竞争程度
4. 盈利模型 (20%) - 利润率
5. 内容适配 (15%) - 短视频适配度

**使用场景**:
- TikTok商品排行分析
- 视频排行趋势追踪
- 店铺排行监控
- 1688供应链对接

---

Add whatever helps you do your job. This is your cheat sheet.
