#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布 OpenLaw 介绍到小红书
"""
import requests
import json

# 发布数据
payload = {
    "title": "OpenLaw法律AI神器⚖️普通人也能秒懂法律",
    "content": """姐妹们！发现一个超实用的法律神器——OpenLaw！遇到法律问题再也不慌了！⚖️✨

💡 一句话总结
OpenLaw = 你的24小时随身法律顾问，用大白话帮你解决各种法律问题！

🚀 核心功能一览

1️⃣ 智能法律咨询
合同纠纷、劳动仲裁、消费维权...输入问题，AI秒给专业建议！

2️⃣ 合同审查助手
租房合同、劳动合同、服务协议...自动识别风险条款，标注坑点！

3️⃣ 法律文书生成
起诉状、律师函、催款通知...模板+智能填充，小白也能写！

4️⃣ 法律条文速查
民法典、劳动法、消保法...说人话解读，不用啃法条！

✨ 真实使用场景

📌 场景1：租房被坑→AI分析合同，指出霸王条款
📌 场景2：公司拖欠工资→指导仲裁流程，算清赔偿金
📌 场景3：网购退货难→引用消保法，一键生成维权话术
📌 场景4：被裁员→判断N+1补偿，准备谈判要点

🛠️ 三步轻松用法

Step 1：描述你的情况
不用背法条！直接说"公司没签合同把我辞了怎么办"

Step 2：获取专业分析
AI自动匹配相关法律，给出 actionable 建议

Step 3：落地执行
提供文书模板、流程指引、注意事项，全程陪伴

⚡ 进阶用法

🔸 合同对比：新旧版本差异一键高亮
🔸 案例检索：类似判例胜诉率分析
🔸 费用计算：诉讼费、赔偿金自动算清
🔸 流程指引：仲裁/诉讼全流程时间线

💬 谁最需要？

✅ 职场人：劳动纠纷、竞业协议、离职谈判
✅ 租房党：合同审查、押金纠纷、房东扯皮
✅ 消费者：退款维权、虚假宣传、三包问题
✅ 创业者：股权协议、商务合同、知识产权
✅ 所有人：遇到不公，先问AI，心里有底！

🎯 使用Tips

• 描述越具体，建议越精准（时间、金额、关键细节）
• 保留证据链，AI帮你分析证明力
• 复杂案件AI初筛后，再找律师更省钱
• 定期查看新法速递，权益保护不掉队

⚠️ 重要提醒
AI法律助手是「辅助工具」，不是律师！
重大案件建议咨询专业律师，AI帮你做好前期准备～

你遇到过哪些法律坑？评论区聊聊！👇""",
    "images": ["/Users/shiyi/.openclaw/workspace/skills/redbook-auto/output/openlaw_cover.png"],
    "tags": ["OpenLaw", "法律AI", "法律咨询", "合同审查", "劳动仲裁", "消费者维权", "法律常识", "自我保护", "打工人必备", "生活技巧"]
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
        print(f"📌 笔记标题: {result.get('data', {}).get('title')}")
        print(f"📊 状态: {result.get('data', {}).get('status')}")
    else:
        print("\n❌ 发布失败:", result.get("message"))
except Exception as e:
    print(f"\n❌ 请求异常: {e}")
