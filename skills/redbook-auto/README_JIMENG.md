# Redbook Auto Skill v2.0 - 即梦API版

## 🎉 重大更新

已接入即梦API，替代原有的Playwright渲染方式！

### 新特性
- ✅ AI生成高质量封面图
- ✅ 支持9大氛围风格
- ✅ 更快的生成速度
- ✅ 无需Chrome浏览器
- ✅ 完整的提示词模板系统

## 快速开始

### 1. 配置API Key

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的即梦API Key
```

### 2. 生成封面

```bash
# 激活虚拟环境
source venv/bin/activate

# 生成封面
python render_jimeng.py "5个效率神器" --subtitle "让工作更轻松"

# 指定风格
python render_jimeng.py "标题" --style playful
```

### 3. 完整工作流

```bash
# 1. 生成内容
# ... 使用提示词模板生成文案 ...

# 2. 生成封面
python render_jimeng.py "标题" --output ./output

# 3. 发布（可选）
python scripts/publish_xhs.py --title "标题" --images ./output/cover.png
```

## 项目结构

```
redbook-auto/
├── config/prompts/          # 提示词模板
│   ├── universal/           # 通用版
│   ├── shortvideo/          # 短视频版
│   └── vaccine/             # 医疗版
├── jimeng_api.py            # 即梦API模块
├── render_jimeng.py         # 即梦渲染脚本
├── scripts/                 # 原有脚本
├── SKILL.md                 # 技能文档
└── .env.example             # 环境变量示例
```

## 风格预览

| 风格 | 描述 | 适用场景 |
|------|------|----------|
| default | 小红书风格，简洁清新 | 日常笔记 |
| playful | 活泼可爱，孟菲斯 | 生活分享 |
| professional | 专业商务，极简 | 职场干货 |
| retro | 复古怀旧，温暖 | 情感故事 |
| minimal | 极简主义，高级 | 产品展示 |

## 从旧版迁移

如果之前使用过Playwright版本：

1. 备份原有配置
2. 更新代码：`git pull` 或重新克隆
3. 配置即梦API Key
4. 使用新命令：`render_jimeng.py` 替代 `render_xhs.py`

## 依赖安装

```bash
pip install -r requirements.txt
```

新增依赖：
- requests（API调用）

移除依赖：
- playwright（不再需要浏览器）

## 注意事项

1. **API配额**: 即梦API可能有调用限制，请注意配额使用
2. **网络要求**: 需要能访问即梦API服务
3. **提示词调优**: 可以修改 `config/prompts/` 下的模板来优化生成效果

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| API Key错误 | 检查 `.env` 文件配置 |
| 生成超时 | 检查网络连接，稍后重试 |
| 图片质量差 | 调整提示词模板或更换风格 |
| 配额不足 | 联系即梦官方升级配额 |

## 许可证

MIT
