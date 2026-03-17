#!/usr/bin/env python3
"""
FastMoss 商品搜索工具
用法: python3 search_products.py [关键词] [天数] [数量]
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

def search_products(keyword="", category_id=None, days=6, limit=10):
    """搜索商品"""
    token = get_token()
    if not token:
        print("❌ 获取 Token 失败")
        return []
    
    uri = "/product/v1/search"
    params = {
        "page": 1,
        "limit": limit,
        "sort": "sales",
        "days": days
    }
    
    if keyword:
        params["keyword"] = keyword
    if category_id:
        params["category_id"] = category_id
    
    post_data = json.dumps(params, ensure_ascii=False)
    
    # 生成签名
    sign_data = f"{CLIENT_SECRET}|{uri}|{post_data}|{CLIENT_SECRET}"
    signature = hashlib.sha256(sign_data.encode()).hexdigest()
    timestamp = int(time.time())
    
    # 构建请求URL
    url = f"{BASE_URL}{uri}?access_token={token}&sign={signature}&client_id={CLIENT_ID}&timestamp={timestamp}&signature_version=2"
    
    headers = {'Content-Type': 'application/json'}
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, data=post_data.encode(), headers=headers, method='POST')
    
    with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
        data = json.loads(response.read().decode())
        if data.get('code') == 0:
            return data.get('data', {}).get('list', [])
    return []

def print_report(products, keyword="", days=6, filter_toys=True):
    """打印报告，支持过滤玩具类目"""
    print(f"\n📊 FastMoss 商品搜索报告")
    print(f"关键词: {keyword or '全部'}")
    print(f"时间范围: 近{days}天")
    print(f"更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("="*70)
    
    toy_products = []
    for p in products:
        cat_l1 = p.get('category', {}).get('l1', {}).get('name', '').lower()
        cat_l2 = p.get('category', {}).get('l2', {}).get('name', '').lower()
        title = p.get('title', '').lower()
        
        # 检查是否为玩具类目
        is_toy = any([
            'toy' in cat_l1 or 'toy' in cat_l2,
            'game' in cat_l1 or 'game' in cat_l2,
            'hobby' in cat_l1 or 'hobby' in cat_l2,
            'toy' in title,
            'game' in title,
            '益智' in title,
            '玩具' in title
        ])
        
        if not filter_toys or is_toy:
            toy_products.append(p)
    
    if filter_toys and not toy_products:
        print("\n⚠️ 未找到玩具类目商品，显示全部商品:")
        toy_products = products
    
    for i, p in enumerate(toy_products[:10], 1):
        title = p.get('title', 'N/A')[:60]
        sold = p.get('total_units_sold', 0)
        gmv = p.get('total_gmv', 0)
        price = p.get('price', 'N/A')
        fastmoss_link = p.get('fastmoss_url', 'N/A')
        tiktok_link = p.get('tiktok_url', p.get('product_url', 'N/A'))
        category = p.get('category', {}).get('l1', {}).get('name', 'N/A')
        
        print(f"\n🥇 TOP {i}: {title}")
        print(f"   💰 总销量: {sold:,}")
        print(f"   💵 GMV: {gmv}")
        print(f"   💵 价格: {price}")
        print(f"   📂 类目: {category}")
        if tiktok_link and tiktok_link != '':
            print(f"   🔗 TikTok: {tiktok_link}")
        print(f"   🔗 FastMoss: {fastmoss_link}")
    
    print("\n" + "="*70)
    return toy_products[:10]

def search_and_format_for_feishu(keyword="toy", days=6, limit=10):
    """
    搜索商品并格式化为飞书消息格式
    
    Returns:
        格式化后的消息字符串
    """
    products = search_products(keyword=keyword, days=days, limit=limit)
    
    if not products:
        return "❌ FastMoss 搜索失败或未找到商品"
    
    # 过滤玩具类目
    toy_products = []
    for p in products:
        cat_l1 = p.get('category', {}).get('l1', {}).get('name', '').lower()
        cat_l2 = p.get('category', {}).get('l2', {}).get('name', '').lower()
        title = p.get('title', '').lower()
        
        is_toy = any([
            'toy' in cat_l1 or 'toy' in cat_l2,
            'game' in cat_l1 or 'game' in cat_l2,
            'hobby' in cat_l1 or 'hobby' in cat_l2,
            'toy' in title,
            'game' in title,
            '益智' in title,
            '玩具' in title
        ])
        
        if is_toy:
            toy_products.append(p)
    
    if not toy_products:
        toy_products = products  # 如果没有找到玩具，显示全部
    
    # 格式化飞书消息
    lines = []
    lines.append(f"📊 **FastMoss 玩具类目热销榜 | 近{days}天**")
    lines.append("=" * 60)
    
    for i, p in enumerate(toy_products[:10], 1):
        title = p.get('title', 'N/A')[:50]
        sold = p.get('total_units_sold', 0)
        gmv = p.get('total_gmv', 0)
        price = p.get('price', 'N/A')
        fastmoss_link = p.get('fastmoss_url', 'N/A')
        tiktok_link = p.get('tiktok_url', p.get('product_url', ''))
        category = p.get('category', {}).get('l1', {}).get('name', 'N/A')
        
        lines.append(f"\n🥇 **TOP {i}**: {title}")
        lines.append(f"   💰 总销量: {sold:,}")
        lines.append(f"   💵 GMV: {gmv}")
        lines.append(f"   💵 价格: {price}")
        lines.append(f"   📂 类目: {category}")
        if tiktok_link and tiktok_link.startswith('http'):
            lines.append(f"   🔗 TikTok: {tiktok_link}")
        lines.append(f"   🔗 FastMoss: {fastmoss_link}")
    
    lines.append("\n" + "=" * 60)
    lines.append(f"\n📈 数据时间: 近{days}天")
    lines.append(f"⏰ 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("🚀 数据来源: FastMoss API")
    
    return "\n".join(lines)


if __name__ == "__main__":
    # 解析命令行参数
    keyword = sys.argv[1] if len(sys.argv) > 1 else "toy"
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    
    print(f"🔍 正在搜索玩具类目: {keyword} (近{days}天)...")
    
    products = search_products(keyword=keyword, days=days, limit=limit)
    
    if products:
        toy_products = print_report(products, keyword, days, filter_toys=True)
        
        # 如果有 --feishu 参数，输出发送到飞书的格式
        if "--feishu" in sys.argv:
            feishu_msg = search_and_format_for_feishu(keyword, days, limit)
            print("\n\n📱 飞书消息格式:")
            print(feishu_msg)
    else:
        print("❌ 未找到商品或API调用失败")
