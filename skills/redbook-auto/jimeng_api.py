"""
即梦 API 调用模块
用于生成小红书封面和配图
"""
import os
import json
import requests
from typing import Optional, Dict, Any

class JimengAPI:
    """即梦 API 调用类"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化即梦 API
        
        Args:
            api_key: 即梦 API Key，如果不提供则尝试从环境变量获取
        """
        self.api_key = api_key or os.getenv("JIMENG_API_KEY")
        if not self.api_key:
            raise ValueError("请提供即梦 API Key 或设置 JIMENG_API_KEY 环境变量")
        
        # 即梦 API  endpoint（示例，需要根据实际 API 文档调整）
        self.base_url = "https://api.jimeng.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_image(
        self, 
        prompt: str, 
        width: int = 1080, 
        height: int = 1440,
        model: str = "jimeng-2.0",
        **kwargs
    ) -> Dict[str, Any]:
        """
        生成图片
        
        Args:
            prompt: 图片生成提示词
            width: 图片宽度
            height: 图片高度
            model: 使用的模型版本
            **kwargs: 其他参数
            
        Returns:
            包含生成图片信息的字典
        """
        payload = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "model": model,
            **kwargs
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/images/generations",
                headers=self.headers,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "failed"}
    
    def generate_cover(
        self,
        title: str,
        subtitle: str = "",
        style: str = "default",
        **kwargs
    ) -> Dict[str, Any]:
        """
        生成小红书封面
        
        Args:
            title: 封面标题
            subtitle: 封面副标题
            style: 封面风格
            **kwargs: 其他参数
            
        Returns:
            包含生成图片信息的字典
        """
        # 构建封面生成提示词
        prompt = self._build_cover_prompt(title, subtitle, style)
        return self.generate_image(prompt, **kwargs)
    
    def _build_cover_prompt(
        self, 
        title: str, 
        subtitle: str = "", 
        style: str = "default"
    ) -> str:
        """
        构建封面生成提示词
        
        Args:
            title: 标题
            subtitle: 副标题
            style: 风格
            
        Returns:
            完整的提示词
        """
        style_prompts = {
            "default": "小红书风格封面，简洁清新，",
            "playful": "活泼可爱风格，色彩明亮，",
            "professional": "专业商务风格，简洁大气，",
            "retro": "复古怀旧风格，温暖色调，",
            "minimal": "极简风格，大面积留白，"
        }
        
        base_prompt = style_prompts.get(style, style_prompts["default"])
        
        prompt = f"""
{basic_prompt}图片比例为3:4，4K分辨率。

封面文字内容："{title}"
{f'副标题："{subtitle}"' if subtitle else ''}

设计要求：
- 背景为纯色渐变或简约纹理
- 文字清晰突出，使用粗体大字
- 整体构图适合小红书平台
- 无多余装饰元素
- 无水印

反向提示词：
- 文字不能太靠近图片边缘
- 图片里不能出现除指定文字之外的其他文字
- 避免复杂背景干扰文字阅读
"""
        return prompt.strip()
    
    def download_image(self, image_url: str, save_path: str) -> bool:
        """
        下载生成的图片
        
        Args:
            image_url: 图片 URL
            save_path: 保存路径
            
        Returns:
            是否下载成功
        """
        try:
            response = requests.get(image_url, timeout=60)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            return True
        except Exception as e:
            print(f"下载图片失败: {e}")
            return False


# 便捷函数
def generate_cover_image(
    prompt: str,
    output_path: str,
    api_key: Optional[str] = None
) -> bool:
    """
    便捷函数：生成封面图片并保存
    
    Args:
        prompt: 生成提示词
        output_path: 输出路径
        api_key: API Key
        
    Returns:
        是否成功
    """
    try:
        api = JimengAPI(api_key)
        result = api.generate_image(prompt)
        
        if "error" in result:
            print(f"生成失败: {result['error']}")
            return False
        
        # 获取图片 URL（根据实际 API 响应结构调整）
        image_url = result.get("data", [{}])[0].get("url")
        if not image_url:
            print("未获取到图片 URL")
            return False
        
        return api.download_image(image_url, output_path)
        
    except Exception as e:
        print(f"生成封面失败: {e}")
        return False
