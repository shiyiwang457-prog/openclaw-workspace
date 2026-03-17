# xiaohongshu-mcp Skill 适配

## 说明

这是 xpzouying/xiaohongshu-mcp 的 OpenClaw 适配层。

## 架构

```
OpenClaw → redbook-publisher → xiaohongshu-mcp (MCP服务器)
                                     ↓
                                小红书API
```

## 启动 MCP 服务器

```bash
cd ~/.openclaw/workspace/skills/xiaohongshu-mcp
./xiaohongshu-mcp-darwin-arm64
```

服务将运行在: http://localhost:18060/mcp

## 首次使用

1. 运行登录工具扫码登录:
```bash
cd ~/.openclaw/workspace/skills/xiaohongshu-mcp
./xiaohongshu-login-darwin-arm64
```

2. 启动 MCP 服务器:
```bash
./xiaohongshu-mcp-darwin-arm64
```

## API 接口

- POST http://localhost:18060/mcp - MCP 协议端点

## 功能

- 发布图文/视频
- 搜索内容
- 获取推荐列表
- 评论/点赞/收藏
- 获取用户主页

## 依赖

- 已安装: xiaohongshu-mcp-darwin-arm64
- 已安装: xiaohongshu-login-darwin-arm64
- Cookie 存储: ~/.config/xiaohongshu-mcp/

## 状态

- MCP 服务器: ✅ 已安装
- 登录状态: ❌ 待扫码登录
- 服务运行: ❌ 待启动
