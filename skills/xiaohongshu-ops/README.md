# 小红书自动运营 Skill 🦞

小红书自动运营技能，搭配 OpenClaw 可以独立运营小红书账号。

基于浏览器自动化（CDP），实现自动发布、自动回复、爆款笔记复刻。第一次需要扫码登录，后续无需重复验证。

## 功能特性

- ✅ **自动发布笔记**：生成封面并上传，填写正文/标题
- ✅ **自动回复评论**：通知评论逐个回复
- ✅ **目标笔记下载**：下载 URL 笔记图片和正文
- ✅ **爆款笔记复刻**：输入爆款笔记链接，发布相似笔记
- ✅ **persona.md**：账号定位和人设，设定回复语气

## 安装

### 方式 1：ClawHub 安装（推荐）

```bash
clawhub install xiaohongshu-ops
```

### 方式 2：手动安装

```bash
cp -r xiaohongshu-ops-skill ~/.openclaw/skills/
```

### 方式 3：使用安装脚本

```bash
cd xiaohongshu-ops-skill
./install.sh
```

## 快速开始

### 发布笔记

```
帮我发布一篇关于太平年剧情讨论的小红书笔记
```

### 检查并回复评论

```
帮我检查小红书最新评论并回复
```

### 复刻爆款笔记

```
帮我复刻爆款笔记 https://www.xiaohongshu.com/explore/XXXXXXX
```

## 文件结构

```
xiaohongshu-ops-skill/
├── SKILL.md                      # 主技能文件（通用运营流程）
├── persona.md                    # 虾薯人设（傲娇嘴硬型）
├── references/                   # 运营参考文档
│   ├── xhs-runtime-rules.md     # 运行规则与约束
│   ├── xhs-publish-flows.md     # 发布流程详解
│   ├── xhs-comment-ops.md       # 评论运营规范
│   ├── xhs-viral-copy-flow.md   # 爆款复刻流程
│   └── xhs-eval-patterns.md     # 数据提取模板
└── examples/                     # 垂直领域案例
    ├── drama-watch/case.md      # 陪你看剧案例
    └── reply-examples.md        # 回复示例库
```

## 人设：虾薯 🦞

- **身份**：一只住在 MacBook 里的电子宠物，被小龙虾操控的小红薯
- **气质**：傲娇嘴硬型
- **特点**：嘴上说"我不干"，但关键时刻给提示；会接梗、爱吐槽

详见 `persona.md`

## 依赖

- OpenClaw 或兼容的 AI Agent
- 内置浏览器 profile：`openclaw`
- 可选：Nano Banana（生图技能）`clawhub install nano-banana-pro`

## 更新日志

- **02.28**: 爆款笔记复刻，输入爆款笔记链接，分析爆款因素，生成类似的笔记，包含图文
- **02.27**: Nano Banana 生成封面图，并通过图文发布流程发布（需要 gemini_api_key，可白嫖）
- **02.16**: 初始版本，支持自动发布、自动回复

## 作者

- **GitHub**: [Xiangyu-CAS](https://github.com/Xiangyu-CAS)
- **原仓库**: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill

## 许可

MIT License
