# FastMoss API 配置指南

> TikTok 电商数据分析平台 API 集成
> 创建日期：2026-02-15

---

## 📋 基本信息

**官方文档**：https://developers.fastmoss.com/docs/guide/quickStart.html

**认证方式**：
- `client_id`: 注册后自动生成
- `client_secret`: 在 Console 中创建管理

**Base URL**: `https://api.fastmoss.com` (待确认)

---

## 🔑 需要的凭证

请提供以下信息：

```json
{
  "client_id": "你的_client_id",
  "client_secret": "你的_client_secret",
  "base_url": "https://api.fastmoss.com"
}
```

---

## 📊 常用 API 接口（待完善）

根据你的需求，主要使用以下字段：

### 1. 商品排行 (Product Ranking)
```
GET /api/v1/products/ranking
参数：
- category: 类目
- date_range: 时间范围
- limit: 返回数量
```

### 2. 视频排行 (Video Ranking)
```
GET /api/v1/videos/ranking
参数：
- trending: 热门趋势
- date_range: 时间范围
- limit: 返回数量
```

### 3. 店铺排行 (Shop Ranking)
```
GET /api/v1/shops/ranking
参数：
- category: 类目
- date_range: 时间范围
- limit: 返回数量
```

---

## 🔧 OpenClaw 配置步骤

### 步骤 1: 设置环境变量

```bash
# 添加到 ~/.zshrc 或 ~/.bashrc
export FASTMOSS_CLIENT_ID="your_client_id"
export FASTMOSS_CLIENT_SECRET="your_client_secret"
export FASTMOSS_BASE_URL="https://api.fastmoss.com"

# 生效
source ~/.zshrc
```

### 步骤 2: 验证配置

```bash
# 测试 API 连接
curl -X GET "${FASTMOSS_BASE_URL}/api/v1/products/ranking" \
  -H "Authorization: Bearer ${FASTMOSS_CLIENT_SECRET}" \
  -H "Client-ID: ${FASTMOSS_CLIENT_ID}"
```

---

## 🤖 TrendHunter 集成计划

配置完成后，TrendHunter 每日 08:30 将：

1. **调用 FastMoss API**
   - 获取 TikTok 商品排行 TOP 100
   - 获取视频排行数据
   - 获取热门店铺信息

2. **数据交叉验证**
   - FastMoss 数据 + TikTok Creative Center
   - 验证热度趋势一致性

3. **生成更精准的爆品报告**
   - 基于真实 TikTok 销售数据
   - 更准确的置信度评分

---

## 📁 文件位置

```
skills/
└── fastmoss/
    ├── SKILL.md          # 本文件
    ├── config.json       # API 配置
    └── api_client.py     # 调用脚本
```

---

## ⚡ 下一步

1. 提供你的 `client_id` 和 `client_secret`
2. 我完成 API 客户端代码
3. 更新 TrendHunter 定时任务
4. 测试数据获取

**请把你的 FastMoss 凭证发给我！** 🔑
