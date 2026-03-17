#!/usr/bin/env python3
"""
使用即梦 API 渲染小红书封面和配图
替代原有的 Playwright 渲染方式
"""
import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from jimeng_api import JimengAPI, generate_cover_image


def load_prompt_template(template_path: str) -> str:
    """加载提示词模板"""
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def generate_cover_prompt(
    title: str,
    subtitle: str = "",
    style: str = "default",
    template_path: Optional[str] = None
) -> str:
    """
    生成封面提示词
    
    Args:
        title: 标题
        subtitle: 副标题
        style: 风格
        template_path: 模板路径
        
    Returns:
        完整的提示词
    """
    # 如果提供了模板路径，使用模板
    if template_path and os.path.exists(template_path):
        template = load_prompt_template(template_path)
        # 替换变量
        prompt = template.replace("{{text_content}}", title)
        prompt = prompt.replace("{{user_text}}", title)
        prompt = prompt.replace("{{copywriting}}", f"{title} {subtitle}")
        prompt = prompt.replace("{{image_type}}", "A")
        prompt = prompt.replace("{{atmosphere}}", style)
        return prompt
    
    # 默认提示词
    style_desc = {
        "default": "小红书风格，简洁清新，渐变背景",
        "playful": "活泼可爱，孟菲斯风格，几何图形",
        "professional": "专业商务，极简风格，深色背景",
        "retro": "复古怀旧，温暖色调，胶片质感",
        "minimal": "极简主义，大面积留白，高级感"
    }
    
    base_style = style_desc.get(style, style_desc["default"])
    
    prompt = f"""
图片比例为3:4，4K分辨率。

封面设计：
- 风格：{base_style}
- 主标题："{title}"（大字粗体，居中突出）
{f'- 副标题："{subtitle}"（小字，位于主标题下方）' if subtitle else ''}

视觉要求：
- 背景为纯色或简约渐变
- 文字清晰可读，使用无衬线粗体
- 整体构图平衡，适合小红书平台
- 无水印，无多余装饰

反向提示词：
- 文字不能太靠近图片边缘，需保持安全边距
- 不能出现除指定文字外的其他文字
- 避免复杂背景干扰文字
"""
    return prompt.strip()


def render_xhs_cover(
    title: str,
    subtitle: str = "",
    style: str = "default",
    output_dir: str = "./output",
    template_path: Optional[str] = None,
    api_key: Optional[str] = None
) -> str:
    """
    渲染小红书封面
    
    Args:
        title: 标题
        subtitle: 副标题
        style: 风格
        output_dir: 输出目录
        template_path: 模板路径
        api_key: API Key
        
    Returns:
        生成的图片路径
    """
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成提示词
    prompt = generate_cover_prompt(title, subtitle, style, template_path)
    
    print(f"正在生成封面...")
    print(f"标题: {title}")
    print(f"风格: {style}")
    
    # 生成图片
    output_path = os.path.join(output_dir, "cover.png")
    
    try:
        api = JimengAPI(api_key)
        result = api.generate_image(
            prompt=prompt,
            width=1080,
            height=1440
        )
        
        if "error" in result:
            print(f"❌ 生成失败: {result['error']}")
            return ""
        
        # 获取图片 URL
        image_url = result.get("data", [{}])[0].get("url")
        if not image_url:
            print("❌ 未获取到图片 URL")
            return ""
        
        # 下载图片
        if api.download_image(image_url, output_path):
            print(f"✅ 封面已生成: {output_path}")
            return output_path
        else:
            print("❌ 下载图片失败")
            return ""
            
    except Exception as e:
        print(f"❌ 生成封面失败: {e}")
        return ""


def main():
    parser = argparse.ArgumentParser(
        description="使用即梦 API 生成小红书封面"
    )
    parser.add_argument(
        "title",
        help="封面标题"
    )
    parser.add_argument(
        "--subtitle", "-s",
        default="",
        help="封面副标题"
    )
    parser.add_argument(
        "--style", "-t",
        default="default",
        choices=["default", "playful", "professional", "retro", "minimal"],
        help="封面风格"
    )
    parser.add_argument(
        "--output", "-o",
        default="./output",
        help="输出目录"
    )
    parser.add_argument(
        "--template",
        help="提示词模板路径"
    )
    parser.add_argument(
        "--api-key",
        help="即梦 API Key"
    )
    
    args = parser.parse_args()
    
    # 生成封面
    result = render_xhs_cover(
        title=args.title,
        subtitle=args.subtitle,
        style=args.style,
        output_dir=args.output,
        template_path=args.template,
        api_key=args.api_key
    )
    
    if result:
        print(f"\n🎉 封面生成成功！")
        print(f"📁 保存位置: {result}")
    else:
        print("\n😢 封面生成失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
