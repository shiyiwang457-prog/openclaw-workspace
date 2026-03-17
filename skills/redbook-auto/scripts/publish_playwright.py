#!/usr/bin/env python3
"""
小红书笔记发布脚本 - Playwright浏览器自动化版
使用浏览器模拟人工发布流程
"""

import asyncio
import sys
import json
from pathlib import Path
from playwright.async_api import async_playwright

# 小红书创作者中心
CREATOR_URL = "https://creator.xiaohongshu.com"

def load_cookies():
    """从 cookies.json 加载"""
    cookie_path = Path.home() / ".config" / "xiaohongshu-mcp" / "cookies.json"
    if not cookie_path.exists():
        print(f"❌ Cookie文件不存在: {cookie_path}")
        sys.exit(1)
    
    with open(cookie_path) as f:
        cookies = json.load(f)
    
    # 转换为Playwright格式
    pw_cookies = []
    for c in cookies:
        pw_cookies.append({
            "name": c["name"],
            "value": c["value"],
            "domain": c.get("domain", ".xiaohongshu.com"),
            "path": c.get("path", "/"),
        })
    return pw_cookies

async def publish_note(title: str, content: str, image_paths: list):
    """发布笔记"""
    
    async with async_playwright() as p:
        # 启动浏览器
        browser = await p.chromium.launch(headless=False)  # 非无头模式方便调试
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        
        # 加载Cookie
        cookies = load_cookies()
        await context.add_cookies(cookies)
        
        page = await context.new_page()
        
        try:
            # 访问创作者中心
            print("🌐 打开创作者中心...")
            await page.goto(f"{CREATOR_URL}/publish/publish")
            await page.wait_for_timeout(3000)
            
            # 检查是否已登录
            if "login" in page.url:
                print("❌ Cookie已过期，请重新登录")
                await browser.close()
                return False
            
            print("✅ 已登录")
            
            # 等待页面加载
            await page.wait_for_selector('text=上传图文', timeout=10000)
            
            # 点击上传图文
            print("📤 点击上传图文...")
            await page.click('text=上传图文')
            await page.wait_for_timeout(2000)
            
            # 上传图片
            print(f"🖼️ 上传 {len(image_paths)} 张图片...")
            file_input = await page.wait_for_selector('input[type="file"]', state="attached")
            await file_input.set_input_files(image_paths)
            
            # 等待图片上传完成
            await page.wait_for_timeout(5000)
            
            # 填写标题
            print("📝 填写标题...")
            title_input = await page.wait_for_selector('textarea[placeholder*="标题"]')
            await title_input.fill(title)
            
            # 填写正文
            print("📄 填写正文...")
            content_input = await page.wait_for_selector('div[contenteditable="true"]')
            await content_input.fill(content)
            
            # 等待用户确认（不直接发布）
            print("\n" + "="*60)
            print("🛑 请检查内容，确认无误后：")
            print("   1. 在浏览器中点击'发布'按钮")
            print("   2. 或按 Ctrl+C 取消")
            print("="*60)
            
            # 等待一段时间让用户确认
            await asyncio.sleep(30)
            
            print("✅ 等待结束")
            
            await browser.close()
            return True
            
        except Exception as e:
            print(f"❌ 错误: {e}")
            await browser.close()
            return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True, help="标题")
    parser.add_argument("--content", required=True, help="正文内容")
    parser.add_argument("--images", nargs="+", required=True, help="图片路径")
    
    args = parser.parse_args()
    
    result = asyncio.run(publish_note(args.title, args.content, args.images))
    sys.exit(0 if result else 1)
