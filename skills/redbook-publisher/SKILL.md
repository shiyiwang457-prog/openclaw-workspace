---
name: redbook-publisher
description: "小红书自动发布主控技能。协调三层架构完成从策略到发布的全流程：1) 策略层(xiaohongshu-ops)分析选题和定位, 2) 创作层(redbook-auto)生成标题/正文/封面, 3) 执行层(xiaohongshu-mcp)完成自动发布。使用场景：用户说'帮我发一篇小红书''发布笔记''创作内容'等。"
metadata:
  author: redbook-auto
  version: 1.0.0
  capabilities: [content-creation, image-generation, social-media-publish]
  requires:
    - redbook-auto
    - xiaohongshu-ops
    - xiaohongshu-mcp
---

# 🦞 小红书自动发布主控 (Redbook Publisher)

协调三个子 skills 完成小红书内容的策略分析、创作生成和自动发布。

## 架构流程

```
用户输入: "帮我发一篇职场效率的小红书"
           ↓
┌─────────────────────────────────────────────────────────┐
│  Step 1: 策略层 (xiaohongshu-ops)                        │
│  - 读取 persona.md 获取账号定位                          │
│  - 分析选题角度（干货/情绪/猎奇）                        │
│  - 确定内容调性和风格                                    │
│  输出: {topic, angle, tone, content_pillars}             │
└─────────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────────┐
│  Step 2: 创作层 (redbook-auto)                           │
│  - 生成爆款标题                                          │
│  - 撰写小红书正文（含emoji、分段）                       │
│  - 提取推荐 Tags                                         │
│  - AI生成封面图 + 后处理装饰                             │
│  输出: {title, content, tags, cover_path}                │
└─────────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────────┐
│  Step 3: 执行层 (xiaohongshu-mcp)                        │
│  - 调用 MCP 发布接口                                     │
│  - 上传封面图                                            │
│  - 填写标题/正文/标签                                    │
│  输出: {success, post_id, url}                           │
└─────────────────────────────────────────────────────────┘
           ↓
反馈用户: "发布成功！链接: ..."
```

## 使用方式

当用户说以下任意一种表达时，执行本 skill：
- "帮我发一篇小红书"
- "发布小红书笔记"
- "创作小红书内容"
- "写一篇关于...的小红书"
- "在小红书发..."

## 快速使用

### 方式 1: 使用编排脚本（推荐）

```bash
cd ~/.openclaw/workspace/skills/redbook-publisher

# 测试运行（不实际发布）
python3 publish.py "帮我发一篇职场效率的小红书" --json

# 实际发布
python3 publish.py "帮我发一篇职场效率的小红书" --publish
```

### 方式 2: 分步手动执行

#### Step 1: 策略分析

```bash
# 读取运营策略文档
cat ~/.openclaw/workspace/skills/xiaohongshu-ops/persona.md

# 分析用户输入确定风格
# - 职场/效率 → professional
# - 生活/美食 → playful
# - 旅行/摄影 → cinematic
```

#### Step 2: 内容创作

```bash
cd ~/.openclaw/workspace/skills/redbook-auto
source venv/bin/activate

# 生成内容 + 封面
python content_engine.py "职场效率工具" \
  --angle 干货 \
  --style professional \
  --tone professional \
  --generate-cover \
  --template pro \
  --output ./output \
  --json
```

#### Step 3: 自动发布

```bash
# 检查 MCP 服务器
curl -s http://localhost:18060/mcp

# 发布（替换实际路径）
curl -X POST http://localhost:18060/api/v1/publish \
  -H "Content-Type: application/json" \
  -d '{
    "title": "标题",
    "content": "正文",
    "images": ["/path/to/cover.png"],
    "tags": ["标签1", "标签2"]
  }'
```

## 故障处理

### 如果 MCP 服务器未运行
```bash
cd ~/.openclaw/workspace/skills/xiaohongshu-mcp
./xiaohongshu-mcp &
sleep 3
curl -s http://localhost:18060/mcp
```

### 如果封面生成失败
- 检查 ARK_API_KEY 是否有效
- 使用备用方案：本地渲染

### 如果发布失败
- 检查 XHS_COOKIE 是否过期
- 检查图片路径是否正确
- 查看 MCP 日志：`cat ~/.openclaw/workspace/skills/xiaohongshu-mcp/mcp.log`

## 输出格式

成功发布后，向用户报告：
```
✅ 小红书笔记发布成功！

📌 标题: {title}
🏷️ 标签: {tags}
🖼️ 封面: {cover_path}

笔记正在审核中，通常几分钟内可见。
```

## 数据流格式

### StrategyPackage (策略层 → 创作层)
```json
{
  "topic": "职场效率工具",
  "angle": "干货",
  "tone": "professional",
  "target_audience": "25-35岁职场人群",
  "content_pillars": ["效率提升", "工具推荐"]
}
```

### ContentPackage (创作层 → 执行层)
```json
{
  "title": "5个效率神器推荐",
  "content": "姐妹们！今天分享5个让我效率翻倍的工具...",
  "tags": ["干货分享", "职场", "效率工具"],
  "cover_path": "./output/cover_professional.png",
  "style": "professional"
}
```

### PublishResult (执行层 → 用户)
```json
{
  "success": true,
  "post_id": "...",
  "url": "https://www.xiaohongshu.com/explore/...",
  "message": "发布成功"
}
```

## 安全与限制

1. **Cookie 有效期**: 通常 7-30 天，过期需重新登录
2. **发布频率**: 避免短时间内连续发布多篇
3. **内容审核**: 发布后可能需要平台审核
4. **人工确认**: 重要内容建议先生成预览，确认后再发布

## 版本历史

- v1.0.0 (2026-03-03): 初始版本，集成三层架构
