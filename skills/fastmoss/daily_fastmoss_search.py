#!/usr/bin/env python3
"""
FastMoss 每日自动搜索并发送到飞书群
用法: python3 daily_fastmoss_search.py
"""

import sys
import json
import urllib.request
import ssl
import hashlib
import time
from datetime import datetime

# 配置
CLIENT_ID = "ifkfFp8cgtow9TPy"
CLIENT_SECRET = "vqtzelyakeqflrfulsgiuldhhxhdxcbx"
BASE_URL = "https://openapi.fastmoss.com"

def get_token():
    """获取访问令牌"""
    url = f"{BASE_URL}/v1/token"
    payload = json.dumps({"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET}).encode()
    headers = {"Content-Type": "application/json"}
    
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, data=payload, headers=headers, method='POST')
    
    with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
        result = json.loads(response.read().decode())
        if result.get("code") == 0:
            return result["data"]["access_token"]
    return None

def search_top_products(days=6, limit=10):
    """搜索热销商品"""
    token = get_token()
    if not token:
        return None
    
    uri = "/product/v1/search"
    params = {
        "page": 1,
        "limit": limit,
        "sort": "sales",  # 按销量排序
        "days": days,
        "keyword": "toy"  # 搜索玩具相关
    }
    
    post_data = json.dumps(params, ensure_ascii=False)
    sign_data = f"{CLIENT_SECRET}|{uri}|{post_data}|{CLIENT_SECRET}"
    signature = hashlib.sha256(sign_data.encode()).hexdigest()
    timestamp = int(time.time())
    
    url = f"{BASE_URL}{uri}?access_token={token}&sign={signature}&client_id={CLIENT_ID}&timestamp={timestamp}&signature_version=2"
    
    headers = {'Content-Type': 'application/json'}
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, data=post_data.encode(), headers=headers, method='POST')
    
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
            data = json.loads(response.read().decode())
            if data.get('code') == 0:
                return data.get('data', {}).get('list', [])
    except Exception as e:
        print(f"❌ 搜索失败: {e}")
    
    return None

def format_feishu_message(products, days=6):
    """格式化为飞书消息"""
    if not products:
        return "❌ FastMoss 搜索失败或未找到商品"
    
    lines = []
    lines.append(f"📊 **FastMoss 热销商品榜 | 近{days}天**")
    lines.append("=" * 60)
    lines.append(f"\n🔍 搜索关键词: toy（玩具相关）")
    lines.append(f"📅 数据时间: 近{days}天")
    
    for i, p in enumerate(products[:10], 1):
        title = p.get('title', 'N/A')[:50]
        sold = p.get('total_units_sold', 0)
        gmv = p.get('total_gmv', 0)
        price = p.get('price', 'N/A')
        fastmoss_link = p.get('fastmoss_url', 'N/A')
        tiktok_link = p.get('tiktok_url', p.get('product_url', ''))
        category = p.get('category', {}).get('l1', {}).get('name', 'N/A')
        
        lines.append(f"\n🥇 **TOP {i}**: {title}")
        lines.append(f"   💰 总销量: {sold:,}")
        if gmv:
            lines.append(f"   💵 GMV: {gmv}")
        lines.append(f"   💵 价格: {price}")
        lines.append(f"   📂 类目: {category}")
        if tiktok_link and tiktok_link.startswith('http'):
            lines.append(f"   🔗 TikTok: {tiktok_link}")
        lines.append(f"   🔗 FastMoss: {fastmoss_link}")
    
    lines.append("\n" + "=" * 60)
    lines.append(f"\n⏰ 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("🚀 数据来源: FastMoss API")
    lines.append("\n💡 提示: 点击 TikTok 链接可直接查看商品详情")
    
    return "\n".join(lines)

def save_report(message):
    """保存报告到文件"""
    date_str = datetime.now().strftime('%Y-%m-%d')
    output_file = f"/Users/cuiqq/Desktop/跨境选品/原始数据/fastmoss_daily_{date_str}.txt"
    
    import os
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(message)
    
    return output_file

if __name__ == "__main__":
    print("🔍 FastMoss 每日自动搜索启动...")
    print(f"⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 搜索商品
    products = search_top_products(days=6, limit=10)
    
    if products:
        # 格式化消息
        message = format_feishu_message(products, days=6)
        
        # 保存报告
        output_file = save_report(message)
        print(f"\n✅ 报告已保存: {output_file}")
        
        # 输出到控制台（用于飞书发送）
        print("\n" + "="*60)
        print("📱 飞书消息内容:")
        print("="*60)
        print(message)
        print("="*60)
    else:
        print("❌ 搜索失败")
        sys.exit(1)
