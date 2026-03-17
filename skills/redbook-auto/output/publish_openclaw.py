#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布 OpenClaw 教程到小红书
"""
import requests
import json

# 发布数据
payload = {
    "title": "AI神器OpenClaw深度教程🔥效率翻倍",
    "content": """姐妹们！今天深度拆解一个超实用的AI自动化神器——OpenClaw！🎯

💡 一句话总结
OpenClaw = 你的24小时智能助手，用自然语言指挥AI搞定工作、学习、生活琐事！

🚀 核心功能一览

1️⃣ 浏览器自动化
自动登录、填表、抓取数据、截图...告别重复点击！

2️⃣ 文件智能处理
PDF合并/拆分、图片编辑、代码整理，一句话搞定

3️⃣ 消息自动发送
定时发送邮件、消息提醒、社媒发布，解放双手

4️⃣ 网页信息抓取
价格监控、资讯汇总、竞品分析，自动推送给你

✨ 实战案例

📌 场景1：每天早晨自动查天气→发穿衣建议
📌 场景2：自动整理下载文件夹→按类型归类
📌 场景3：监控商品降价→降价第一时间通知
📌 场景4：自动汇总日报→从各平台收集数据

🛠️ 入门三步走

Step 1：安装配置（5分钟）
一条命令安装，自带浏览器环境，零配置开箱即用

Step 2：说出你的需求（自然语言）
不用学代码！直接说"帮我每天早8点查天气并发给我"

Step 3：坐享其成
AI自动拆解任务→执行→反馈结果，全程透明可追溯

⚡ 高阶玩法

🔸 创建个人技能库：把常用操作封装成"技能"，复用率MAX
🔸 多Agent协作：复杂任务拆解给多个AI代理并行处理
🔸 定时Heartbeat：让AI定期主动检查、汇报、执行
🔸 跨平台联动：打通微信/飞书/邮件，消息自动流转

💬 适合谁用？

✅ 打工人：自动化报表/邮件/会议提醒
✅ 学生党：论文资料整理/翻译/笔记归档
✅ 创作者：内容多平台分发/数据监控
✅ 效率控：把一切重复工作交给AI！

🎯 使用Tips

• 越具体的需求，执行效果越好
• 从简单任务开始，逐步构建你的工作流
• 善用"记忆"功能，让AI越用越懂你
• 复杂任务先拆解，再交给AI执行

你们最想用AI自动化什么任务？评论区聊聊！👇""",
    "images": ["/Users/shiyi/.openclaw/workspace/skills/redbook-auto/output/openclaw_cover.png"],
    "tags": ["OpenClaw", "AI工具", "效率神器", "自动化办公", "打工人必备", "人工智能", "教程分享", "效率提升", "科技改变生活"]
}

# 发送请求
response = requests.post(
    "http://localhost:18060/api/v1/publish",
    json=payload,
    headers={"Content-Type": "application/json"}
)

print("状态码:", response.status_code)
print("响应:", response.text)

# 解析结果
try:
    result = response.json()
    if result.get("success"):
        print("\n✅ 发布成功！")
        print(f"📌 笔记ID: {result.get('post_id')}")
        print(f"🔗 链接: {result.get('url')}")
    else:
        print("\n❌ 发布失败:", result.get("message"))
except Exception as e:
    print(f"\n❌ 请求异常: {e}")
