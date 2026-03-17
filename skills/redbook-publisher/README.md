# 🦞 Redbook Publisher - 小红书自动发布主控

## 项目状态: ✅ 可用（测试模式）

这是 OpenClaw 的 **编排层 Skill**，负责协调三个子 skills 完成小红书自动发布。

---

## 架构图

```
┌─────────────────────────────────────────────────────────┐
│                    用户输入层                            │
│     "帮我发一篇职场效率的小红书"                         │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│         redbook-publisher (本 Skill)                   │
│              编排器 / publish.py                        │
└─────────────────────────────────────────────────────────┘
                           ↓
        ┌──────────────────┼──────────────────┐
        ↓                  ↓                  ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ xiaohongshu- │  │ redbook-auto │  │ xiaohongshu- │
│     ops      │  │              │  │     mcp      │
│   (策略层)    │  │   (创作层)    │  │   (执行层)    │
├──────────────┤  ├──────────────┤  ├──────────────┤
│ persona.md   │  │ 标题/正文    │  │ MCP 服务器   │
│ 账号定位     │  │ Tags/封面    │  │ 自动发布     │
└──────────────┘  └──────────────┘  └──────────────┘
```

---

## 当前状态

| 组件 | 状态 | 说明 |
|-----|:----:|------|
| **redbook-auto** | ✅ | 内容创作完整可用 |
| **xiaohongshu-ops** | ✅ | 策略文档完整 |
| **xiaohongshu-mcp** | ✅ | 服务器运行中 |
| **redbook-publisher** | ✅ | 编排脚本完成 |

### 已验证功能

- ✅ 策略分析（自动识别职场/生活/旅行主题）
- ✅ 内容创作（标题/正文/Tags生成）
- ✅ 封面生成（ARK AI生图 + 后处理）
- ✅ MCP服务器（已运行，成功发布过内容）

---

## 使用方法

### 1. 测试运行（Dry Run）

```bash
cd ~/.openclaw/workspace/skills/redbook-publisher
python3 publish.py "职场效率工具推荐" --json
```

这会执行完整流程但**不实际发布**，用于测试。

### 2. 实际发布

```bash
cd ~/.openclaw/workspace/skills/redbook-publisher
python3 publish.py "职场效率工具推荐" --publish
```

这会：
1. 分析选题
2. 生成内容和封面
3. 通过 MCP 发布到小红书

---

## OpenClaw 集成

### 当前方式

当用户说"帮我发一篇小红书"时，OpenClaw 读取 `SKILL.md` 后执行：

```bash
python3 ~/.openclaw/workspace/skills/redbook-publisher/publish.py \
  "用户输入内容" \
  --publish \
  --json
```

### 返回格式

```json
{
  "input": "用户输入",
  "strategy": {"topic", "angle", "tone", "content_pillars"},
  "content": {"title", "content", "tags", "cover_path"},
  "publish": {"success", "message", "post_id", "url"},
  "success": true
}
```

---

## 故障排查

### 问题 1: MCP 服务器未运行

```bash
# 检查
ps aux | grep xiaohongshu-mcp

# 启动
cd ~/.openclaw/workspace/skills/xiaohongshu-mcp
./xiaohongshu-mcp &
```

### 问题 2: 封面生成失败

```bash
cd ~/.openclaw/workspace/skills/redbook-auto
source venv/bin/activate
pip install "volcengine-python-sdk[ark]"
```

### 问题 3: Cookie 过期

```bash
# 重新登录
cd ~/.openclaw/workspace/skills/xiaohongshu-mcp
./xiaohongshu-login
```

---

## 文件结构

```
~/.openclaw/workspace/skills/
├── redbook-publisher/           # ⭐ 本 Skill
│   ├── SKILL.md                # OpenClaw 指令
│   ├── publish.py              # 编排脚本
│   └── README.md               # 本文档
│
├── redbook-auto/               # 创作层
│   ├── content_engine.py       # 内容生成
│   ├── render_ark.py           # 封面生成
│   ├── cover_post_processor.py # 封面后处理
│   └── venv/                   # Python 环境
│
├── xiaohongshu-ops/            # 策略层
│   ├── SKILL.md                # 运营策略
│   └── persona.md              # 账号人设
│
└── xiaohongshu-mcp/            # 执行层
    ├── xiaohongshu-mcp         # MCP 服务器
    ├── mcp.log                 # 运行日志
    └── ...
```

---

## 下一步优化

- [ ] 接入 LLM 增强策略分析
- [ ] A/B 测试多版本封面
- [ ] 飞书发布通知
- [ ] 发布历史记录

---

**创建时间**: 2026-03-03  
**版本**: v1.0.0
