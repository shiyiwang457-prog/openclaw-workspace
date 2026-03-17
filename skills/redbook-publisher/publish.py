#!/usr/bin/env python3
"""
小红书自动发布编排脚本
协调三层: ops → redbook-auto → mcp
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

# 基础路径
SKILLS_BASE = Path.home() / ".openclaw" / "workspace" / "skills"
REDBOOK_AUTO = SKILLS_BASE / "redbook-auto"
XIAOHONGSHU_OPS = SKILLS_BASE / "xiaohongshu-ops"
XIAOHONGSHU_MCP = SKILLS_BASE / "xiaohongshu-mcp"

MCP_URL = "http://localhost:18060"


@dataclass
class StrategyPackage:
    topic: str
    angle: str
    tone: str
    target_audience: str = "25-35岁职场人群"
    content_pillars: List[str] = None
    
    def __post_init__(self):
        if self.content_pillars is None:
            self.content_pillars = []


@dataclass
class ContentPackage:
    title: str
    content: str
    tags: List[str]
    cover_path: str
    style: str


@dataclass
class PublishResult:
    success: bool
    message: str
    post_id: Optional[str] = None
    url: Optional[str] = None


class RedbookPublisher:
    """小红书发布主控"""
    
    def __init__(self):
        self.session_id = None
    
    # ==================== Step 1: 策略层 ====================
    
    def analyze_strategy(self, user_input: str) -> StrategyPackage:
        """分析用户输入，生成策略"""
        print("🔍 [Step 1/3] 策略分析...")
        
        # 读取 persona.md 获取账号定位
        persona_path = XIAOHONGSHU_OPS / "persona.md"
        persona_content = ""
        if persona_path.exists():
            persona_content = persona_path.read_text(encoding="utf-8")
        
        # 简单规则判断（实际可以接入 LLM）
        if "职场" in user_input or "工作" in user_input or "效率" in user_input:
            angle = "干货"
            tone = "professional"
            pillars = ["效率提升", "职场技巧"]
            style = "professional"
        elif "生活" in user_input or "日常" in user_input or "美食" in user_input:
            angle = "情绪"
            tone = "friendly"
            pillars = ["生活分享", "情绪价值"]
            style = "playful"
        elif "旅行" in user_input or "摄影" in user_input:
            angle = "视觉"
            tone = "friendly"
            pillars = ["旅行分享", "摄影技巧"]
            style = "cinematic"
        else:
            angle = "干货"
            tone = "friendly"
            pillars = ["知识分享"]
            style = "default"
        
        strategy = StrategyPackage(
            topic=user_input,
            angle=angle,
            tone=tone,
            content_pillars=pillars
        )
        
        print(f"   选题: {strategy.topic}")
        print(f"   角度: {strategy.angle}")
        print(f"   语气: {strategy.tone}")
        print(f"   风格: {style}\n")
        
        return strategy, style
    
    # ==================== Step 2: 创作层 ====================
    
    def create_content(self, strategy: StrategyPackage, style: str) -> ContentPackage:
        """调用 redbook-auto 生成内容 + Playwright 渲染封面"""
        print("✍️  [Step 2/3] 内容创作...")
        
        # 调用 content_engine.py (使用 venv 中的 Python)
        venv_python = REDBOOK_AUTO / "venv" / "bin" / "python"
        if not venv_python.exists():
            venv_python = Path(sys.executable)
        
        cmd = [
            str(venv_python),
            str(REDBOOK_AUTO / "content_engine.py"),
            strategy.topic,
            "--angle", strategy.angle,
            "--style", style,
            "--tone", strategy.tone,
            "--json"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=REDBOOK_AUTO
            )
            
            if result.returncode != 0:
                print(f"   ⚠️  创作引擎错误: {result.stderr}")
                return self._mock_content(strategy)
            
            # 解析 JSON 输出
            output_lines = result.stdout.strip().split('\n')
            json_str = None
            for line in reversed(output_lines):
                line = line.strip()
                if line.startswith('{') and line.endswith('}'):
                    json_str = line
                    break
            
            if json_str:
                data = json.loads(json_str)
                content = ContentPackage(
                    title=data["title"],
                    content=data["content"],
                    tags=data["tags"],
                    cover_path="",
                    style=style
                )
            else:
                content = self._mock_content(strategy)
            
            # 使用 Playwright 生成封面
            print("   🎨 使用 Playwright 生成封面...")
            cover_path = self._generate_cover_with_playwright(content.title, style)
            if cover_path:
                content.cover_path = cover_path
                print(f"   ✅ 封面生成: {cover_path}")
            
            print(f"   ✅ 标题: {content.title[:40]}...")
            print(f"   ✅ Tags: {', '.join(content.tags[:3])}\n")
            
            return content
            
        except Exception as e:
            print(f"   ❌ 创作失败: {e}")
            return self._mock_content(strategy)
    
    def _generate_cover_with_playwright(self, title: str, style: str) -> str:
        """使用 Playwright 渲染封面"""
        import subprocess
        import tempfile
        
        venv_python = REDBOOK_AUTO / "venv" / "bin" / "python"
        if not venv_python.exists():
            print("   ⚠️  未找到 venv Python")
            return ""
        
        # 动态调整标题字体大小
        title_len = len(title)
        if title_len <= 6:
            title_size = 150
        elif title_len <= 10:
            title_size = 130
        elif title_len <= 18:
            title_size = 100
        elif title_len <= 30:
            title_size = 80
        else:
            title_size = 60
        
        # 样式配置
        styles = {
            "professional": {
                "cover_bg": "linear-gradient(180deg, #2563EB 0%, #3B82F6 100%)",
                "inner_bg": "#F3F3F3",
                "title_gradient": "linear-gradient(180deg, #1E3A8A 0%, #2563EB 100%)"
            },
            "playful": {
                "cover_bg": "linear-gradient(180deg, #8B5CF6 0%, #F472B6 100%)",
                "inner_bg": "#F3F3F3",
                "title_gradient": "linear-gradient(180deg, #7C3AED 0%, #F472B6 100%)"
            },
            "default": {
                "cover_bg": "linear-gradient(180deg, #3450E4 0%, #D266DA 100%)",
                "inner_bg": "#F3F3F3",
                "title_gradient": "linear-gradient(180deg, #2E67B1 0%, #4C4C4C 100%)"
            }
        }
        
        s = styles.get(style, styles["default"])
        
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1080, height=1440">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap');
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Noto Sans SC', 'Source Han Sans CN', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            width: 1080px; height: 1440px; overflow: hidden;
        }}
        .cover-container {{
            width: 1080px; height: 1440px;
            background: {s['cover_bg']};
            position: relative; overflow: hidden;
        }}
        .cover-inner {{
            position: absolute; width: 950px; height: 1310px;
            left: 65px; top: 65px;
            background: {s['inner_bg']};
            border-radius: 25px;
            display: flex; flex-direction: column;
            padding: 80px 85px;
        }}
        .cover-emoji {{ font-size: 180px; line-height: 1.2; margin-bottom: 50px; }}
        .cover-title {{
            font-weight: 900; font-size: {title_size}px; line-height: 1.4;
            background: {s['title_gradient']};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            flex: 1;
            display: flex; align-items: flex-start;
            word-break: normal;
            overflow-wrap: break-word;
        }}
    </style>
</head>
<body>
    <div class="cover-container">
        <div class="cover-inner">
            <div class="cover-emoji">📝</div>
            <div class="cover-title">{title}</div>
        </div>
    </div>
</body>
</html>'''
        
        # 创建临时渲染脚本
        output_dir = REDBOOK_AUTO / "output"
        output_dir.mkdir(exist_ok=True)
        cover_path = output_dir / "cover_playwright.png"
        
        render_script = f'''
import asyncio
from playwright.async_api import async_playwright

async def render():
    html = """{html}"""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={{'width': 1080, 'height': 1440}})
        
        await page.set_content(html)
        await page.wait_for_timeout(500)
        
        await page.screenshot(
            path="{cover_path}",
            clip={{'x': 0, 'y': 0, 'width': 1080, 'height': 1440}},
            type='png'
        )
        
        await browser.close()

asyncio.run(render())
'''
        
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(render_script)
                script_path = f.name
            
            result = subprocess.run(
                [str(venv_python), script_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            import os
            os.unlink(script_path)
            
            if result.returncode == 0 and cover_path.exists():
                return str(cover_path)
            else:
                print(f"   ⚠️  渲染失败: {result.stderr}")
                return ""
                
        except Exception as e:
            print(f"   ⚠️  封面生成失败: {e}")
            return ""
    
    def _old_generate_cover_with_playwright(self, title: str, style: str) -> str:
        """使用 Playwright 渲染封面 (旧版 - 保留备用)"""
        import asyncio
        
        async def render():
            from playwright.async_api import async_playwright
            
            output_dir = REDBOOK_AUTO / "output"
            output_dir.mkdir(exist_ok=True)
            cover_path = output_dir / "cover_playwright.png"
            
            # 动态调整标题字体大小
            title_len = len(title)
            if title_len <= 6:
                title_size = 150
            elif title_len <= 10:
                title_size = 130
            elif title_len <= 18:
                title_size = 100
            elif title_len <= 30:
                title_size = 80
            else:
                title_size = 60
            
            # 样式配置
            styles = {
                "professional": {
                    "cover_bg": "linear-gradient(180deg, #2563EB 0%, #3B82F6 100%)",
                    "inner_bg": "#F3F3F3",
                    "title_gradient": "linear-gradient(180deg, #1E3A8A 0%, #2563EB 100%)"
                },
                "playful": {
                    "cover_bg": "linear-gradient(180deg, #8B5CF6 0%, #F472B6 100%)",
                    "inner_bg": "#F3F3F3",
                    "title_gradient": "linear-gradient(180deg, #7C3AED 0%, #F472B6 100%)"
                },
                "default": {
                    "cover_bg": "linear-gradient(180deg, #3450E4 0%, #D266DA 100%)",
                    "inner_bg": "#F3F3F3",
                    "title_gradient": "linear-gradient(180deg, #2E67B1 0%, #4C4C4C 100%)"
                }
            }
            
            s = styles.get(style, styles["default"])
            
            html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1080, height=1440">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap');
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Noto Sans SC', 'Source Han Sans CN', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            width: 1080px; height: 1440px; overflow: hidden;
        }}
        .cover-container {{
            width: 1080px; height: 1440px;
            background: {s['cover_bg']};
            position: relative; overflow: hidden;
        }}
        .cover-inner {{
            position: absolute; width: 950px; height: 1310px;
            left: 65px; top: 65px;
            background: {s['inner_bg']};
            border-radius: 25px;
            display: flex; flex-direction: column;
            padding: 80px 85px;
        }}
        .cover-emoji {{ font-size: 180px; line-height: 1.2; margin-bottom: 50px; }}
        .cover-title {{
            font-weight: 900; font-size: {title_size}px; line-height: 1.4;
            background: {s['title_gradient']};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            flex: 1;
            display: flex; align-items: flex-start;
            word-break: normal;
            overflow-wrap: break-word;
        }}
    </style>
</head>
<body>
    <div class="cover-container">
        <div class="cover-inner">
            <div class="cover-emoji">📝</div>
            <div class="cover-title">{title}</div>
        </div>
    </div>
</body>
</html>'''
            
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page(viewport={'width': 1080, 'height': 1440})
                
                await page.set_content(html)
                await page.wait_for_timeout(500)  # 等待字体加载
                
                await page.screenshot(
                    path=str(cover_path),
                    clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1440},
                    type='png'
                )
                
                await browser.close()
            
            return str(cover_path)
        
        try:
            return asyncio.run(render())
        except Exception as e:
            print(f"   ⚠️  封面生成失败: {e}")
            return ""
    
    def _mock_content(self, strategy: StrategyPackage) -> ContentPackage:
        """降级 Mock 内容"""
        return ContentPackage(
            title=f"关于{strategy.topic}的分享",
            content=f"今天想和大家聊聊{strategy.topic}...\n\n1. 第一点\n2. 第二点\n3. 第三点\n\n希望对你有帮助！",
            tags=["干货分享", "经验"],
            cover_path="",
            style="default"
        )
    
    # ==================== Step 3: 执行层 ====================
    
    def check_mcp_server(self) -> bool:
        """检查 MCP 服务器是否运行"""
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex(('localhost', 18060))
            sock.close()
            return result == 0
        except:
            return False
    
    def start_mcp_server(self) -> bool:
        """启动 MCP 服务器"""
        print("🚀 启动 MCP 服务器...")
        try:
            # 查找正确的可执行文件
            mcp_binary = XIAOHONGSHU_MCP / "xiaohongshu-mcp-darwin-arm64"
            if not mcp_binary.exists():
                # 尝试其他可能的名称
                for name in ["xiaohongshu-mcp", "mcp-server"]:
                    alt = XIAOHONGSHU_MCP / name
                    if alt.exists():
                        mcp_binary = alt
                        break
            
            subprocess.Popen(
                [str(mcp_binary)],
                cwd=XIAOHONGSHU_MCP,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            import time
            time.sleep(3)
            return self.check_mcp_server()
        except Exception as e:
            print(f"   ❌ 启动失败: {e}")
            return False
    
    def publish(self, content: ContentPackage, dry_run: bool = True) -> PublishResult:
        """发布到小红书"""
        print("📤 [Step 3/3] 发布执行...")
        
        if dry_run:
            print("   🧪 [Dry Run] 模拟发布...")
            print(f"   标题: {content.title}")
            print(f"   封面: {content.cover_path}")
            print(f"   Tags: {', '.join(content.tags)}")
            return PublishResult(
                success=True,
                message="Dry run 成功（未实际发布）"
            )
        
        # 检查 MCP 服务器
        if not self.check_mcp_server():
            print("   MCP 服务器未运行，尝试启动...")
            if not self.start_mcp_server():
                return PublishResult(
                    success=False,
                    message="MCP 服务器启动失败"
                )
        
        # 准备发布数据
        # 将标签加入正文底部（MCP标签输入有问题，暂时放正文里）
        tags_text = " ".join([f"#{tag}" for tag in content.tags[:5]])
        full_content = content.content + "\n\n" + tags_text
        
        publish_data = {
            "title": content.title,
            "content": full_content,
            "images": [content.cover_path] if content.cover_path else []
            # 标签暂时不放，避免MCP标签输入失败
        }
        
        print(f"   发布数据: {json.dumps(publish_data, ensure_ascii=False)[:200]}...")
        
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{MCP_URL}/api/v1/publish",
                data=json.dumps(publish_data).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if result.get("success"):
                    return PublishResult(
                        success=True,
                        message="发布成功",
                        post_id=result.get("post_id"),
                        url=result.get("url")
                    )
                else:
                    return PublishResult(
                        success=False,
                        message=result.get("error", "发布失败")
                    )
                    
        except Exception as e:
            return PublishResult(
                success=False,
                message=f"发布异常: {e}"
            )
    
    # ==================== 主流程 ====================
    
    def run(self, user_input: str, dry_run: bool = True) -> Dict:
        """执行完整发布流程"""
        print("=" * 60)
        print("🦞 小红书自动发布")
        print("=" * 60)
        print(f"📝 用户输入: {user_input}\n")
        
        # Step 1: 策略
        strategy, style = self.analyze_strategy(user_input)
        
        # Step 2: 创作
        content = self.create_content(strategy, style)
        
        # Step 3: 发布
        result = self.publish(content, dry_run)
        
        # 组装结果
        output = {
            "input": user_input,
            "strategy": asdict(strategy),
            "content": asdict(content),
            "publish": asdict(result),
            "success": result.success
        }
        
        print("\n" + "=" * 60)
        if result.success:
            print("✅ 流程完成")
        else:
            print("❌ 流程失败")
        print("=" * 60)
        
        return output


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="小红书自动发布")
    parser.add_argument("input_text", help="用户输入/主题")
    parser.add_argument("--publish", "-p", action="store_true", help="实际发布")
    parser.add_argument("--json", "-j", action="store_true", help="JSON 输出")
    
    args = parser.parse_args()
    
    publisher = RedbookPublisher()
    result = publisher.run(args.input_text, dry_run=not args.publish)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"""
╔══════════════════════════════════════════════════════════════╗
║                        执行结果                               ║
╠══════════════════════════════════════════════════════════════╣
  主题: {result['strategy']['topic']}
  标题: {result['content']['title'][:40]}...
  Tags: {', '.join(result['content']['tags'][:3])}
  封面: {result['content']['cover_path']}
  
  状态: {"✅ 成功" if result['success'] else "❌ 失败"}
  信息: {result['publish']['message']}
╚══════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
