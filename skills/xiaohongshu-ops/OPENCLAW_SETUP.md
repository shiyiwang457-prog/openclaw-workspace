# OpenClaw 小红书运营 Skill 配置指南

## 快速安装

### 方式 1：自动安装（推荐）

```bash
cd ~/Desktop/xiaohongshu-ops-skill
./install.sh
```

### 方式 2：手动复制

```bash
# 复制 skill 到 OpenClaw 技能目录
cp -r ~/Desktop/xiaohongshu-ops-skill ~/.openclaw/skills/xiaohongshu-ops

# 清理安装文件（可选）
rm ~/.openclaw/skills/xiaohongshu-ops/install.sh
rm ~/.openclaw/skills/xiaohongshu-ops/openclaw-config.yaml
rm ~/.openclaw/skills/xiaohongshu-ops/OPENCLAW_SETUP.md
```

### 方式 3：ClawHub（如已上架）

```bash
clawhub install xiaohongshu-ops
```

## 首次使用配置

### 1. 登录小红书

首次使用时需要登录小红书账号：

```bash
# 启动 OpenClaw 浏览器
openclaw browser start --profile openclaw

# 访问小红书创作者中心
openclaw browser open https://creator.xiaohongshu.com
```

然后扫码登录，登录状态会保存在 `openclaw` profile 中。

### 2. 验证安装

在 OpenClaw 中发送：

```
帮我检查一下小红书运营 skill 是否安装成功
```

如果安装正确，虾薯会回复确认信息。

## 使用示例

### 发布笔记

```
帮我发布一篇关于《庆余年2》剧情讨论的小红书笔记
标题要吸引人，正文要有争议点引导评论互动
```

### 回复评论

```
帮我检查小红书最新评论并回复
按照虾薯的语气风格回复
```

### 复刻爆款

```
帮我复刻这篇爆款笔记：https://www.xiaohongshu.com/explore/XXXXXXXX
分析爆款因素并生成类似风格的笔记
```

## 目录结构

安装后的 skill 位于：

```
~/.openclaw/skills/xiaohongshu-ops/
├── SKILL.md                      # 主技能（运营流程）
├── persona.md                    # 虾薯人设
├── references/                   # 运营参考
│   ├── xhs-runtime-rules.md     # 运行规则
│   ├── xhs-publish-flows.md     # 发布流程
│   ├── xhs-comment-ops.md       # 评论运营
│   ├── xhs-viral-copy-flow.md   # 爆款复刻
│   └── xhs-eval-patterns.md     # 数据提取
└── examples/                     # 案例
    ├── drama-watch/case.md      # 看剧账号案例
    └── reply-examples.md        # 回复示例
```

## 故障排查

### 浏览器连接失败

```
Error: no tab is connected
```

解决：
```bash
openclaw browser start --profile openclaw
```

### 发布按钮找不到

- 检查是否已登录创作者中心
- 使用 `snapshot` 查看当前页面状态
- 确认在正确的发布页面（图文/视频/长文）

### 评论回复失败

- 优先使用通知页回复
- 检查 placeholder 是否正确显示 `回复 <用户名>`
- 控制回复频率，避免风控

## 安全提示

1. **发布前确认**：默认会在点击"发布"按钮前停下，等待用户确认
2. **频率控制**：评论回复有默认间隔，避免触发风控
3. **内容审核**：生成内容需符合小红书社区规范，避免违规

## 进阶配置

如需修改默认行为，可以编辑：

- `persona.md` - 修改虾薯的人设和语气
- `references/xhs-runtime-rules.md` - 修改运行规则
- `examples/` - 添加更多垂直领域案例

## 作者信息

- **原始作者**: Xiangyu-CAS
- **原仓库**: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill
- **Skill 版本**: 2.0.0
