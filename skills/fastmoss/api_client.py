#!/usr/bin/env python3
"""
FastMoss API Client
TikTok电商数据分析接口 - 官方SDK适配版

Credentials:
- Client ID: ifkfFp8cgtow9TPy
- Client Secret: vqtzelyakeqflrfulsgiuldhhxhdxcbx
- Base URL: https://openapi.fastmoss.com
"""

import os
import json
import hashlib
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# 设置日志
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

class FastMossError(Exception):
    """FastMoss API 错误"""
    pass


class FastMossClient:
    """FastMoss API 客户端 - 基于官方SDK"""
    
    def __init__(
        self,
        client_id: str = None,
        client_secret: str = None,
        base_url: str = "https://openapi.fastmoss.com",
        timeout: int = 30
    ):
        """
        初始化 FastMoss API 客户端
        
        Args:
            client_id: API Client ID
            client_secret: API Client Secret
            base_url: API 基础地址
            timeout: 请求超时时间（秒）
        """
        self.client_id = client_id or os.getenv('FASTMOSS_CLIENT_ID', 'ifkfFp8cgtow9TPy')
        self.client_secret = client_secret or os.getenv('FASTMOSS_CLIENT_SECRET', 'geluqvyofweslhscducewovgbruanufm')
        self.base_url = (base_url or "https://openapi.fastmoss.com").rstrip("/")
        self.timeout = timeout
        self._token_data = None
        
        if not self.client_id or not self.client_secret:
            raise ValueError("Missing client_id or client_secret")
    
    def _get_new_token(self) -> Dict[str, Any]:
        """获取新的访问令牌"""
        import urllib.request
        import ssl
        
        url = f"{self.base_url}/v1/token"
        headers = {"Content-Type": "application/json"}
        payload = {
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        try:
            ctx = ssl.create_default_context()
            # 禁用SSL证书验证（开发/测试环境）
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, context=ctx, timeout=self.timeout) as response:
                response_data = json.loads(response.read().decode('utf-8'))
                
                if response_data.get("code") == 0:
                    token_data = response_data.get("data", {})
                    # 添加过期时间
                    current_time = time.time()
                    token_data["expire_at"] = current_time + token_data.get("expires_in", 7200)
                    token_data["refresh_expire_at"] = current_time + token_data.get("refresh_expires_in", 86400)
                    return token_data
                else:
                    error_msg = response_data.get("message", "Unknown error")
                    logger.error(f"Token request failed: {error_msg}")
                    raise FastMossError(error_msg)
                    
        except Exception as e:
            logger.error(f"Token request exception: {str(e)}")
            raise FastMossError(f"Token request failed: {str(e)}")
    
    def _is_token_valid(self, token_data: Dict[str, Any]) -> bool:
        """检查令牌是否有效"""
        expire_at = token_data.get("expire_at", 0)
        current_time = time.time()
        return expire_at > current_time + 600  # 10分钟缓冲
    
    def get_token(self) -> Dict[str, Any]:
        """获取有效令牌"""
        if self._token_data and self._is_token_valid(self._token_data):
            return self._token_data
        
        # 获取新令牌
        self._token_data = self._get_new_token()
        logger.info("Successfully obtained new token")
        return self._token_data
    
    def _generate_signature(self, uri: str, json_str: str) -> str:
        """生成API请求签名"""
        sign_data = f"{self.client_secret}|{uri}|{json_str}|{self.client_secret}"
        return hashlib.sha256(sign_data.encode('utf-8')).hexdigest()
    
    def _make_request(
        self,
        uri: str,
        post_data: Dict[str, Any],
        method: str = "POST"
    ) -> Dict[str, Any]:
        """发送API请求"""
        import urllib.request
        import ssl
        
        try:
            # 获取有效令牌
            token_info = self.get_token()
            access_token = token_info.get("access_token")
            
            if not access_token:
                raise FastMossError("Access token not available")
            
            # 准备请求数据
            post_data_str = json.dumps(post_data, ensure_ascii=False)
            signature = self._generate_signature(uri, post_data_str)
            timestamp = int(time.time())
            
            # 构建URL（带查询参数）
            url = (
                f"{self.base_url}{uri}?"
                f"access_token={access_token}&"
                f"sign={signature}&"
                f"client_id={self.client_id}&"
                f"timestamp={timestamp}&"
                f"signature_version=2"
            )
            
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Content-Length': str(len(post_data_str.encode('utf-8')))
            }
            
            # 发送请求
            ctx = ssl.create_default_context()
            # 禁用SSL证书验证（开发/测试环境）
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(
                url,
                data=post_data_str.encode('utf-8'),
                headers=headers,
                method=method
            )
            
            with urllib.request.urlopen(req, context=ctx, timeout=self.timeout) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if result.get("code") == 0:
                    return result.get("data", {})
                else:
                    error_msg = result.get("message", "API error")
                    logger.error(f"API error: {error_msg}")
                    raise FastMossError(error_msg)
                    
        except Exception as e:
            logger.error(f"API request failed: {str(e)}")
            raise FastMossError(f"API request failed: {str(e)}")
    
    def get_product_ranking(
        self,
        category: str = None,
        date_range: str = '7d',
        limit: int = 100,
        page: int = 1
    ) -> List[Dict]:
        """
        获取商品排行数据
        
        Args:
            category: 商品类目
            date_range: 时间范围 (1d, 7d, 30d)
            limit: 返回数量
            page: 页码
        
        Returns:
            商品排行列表
        """
        params = {
            "page": page,
            "limit": min(limit, 100),
            "date_range": date_range
        }
        if category:
            params["category"] = category
        
        result = self._make_request("/product/v1/search", params)
        return result.get("list", result.get("data", result.get("products", [])))
    
    def get_video_ranking(
        self,
        date_range: str = '7d',
        limit: int = 100,
        page: int = 1
    ) -> List[Dict]:
        """
        获取视频排行数据
        
        Args:
            date_range: 时间范围 (1d, 7d, 30d)
            limit: 返回数量
            page: 页码
        
        Returns:
            视频排行列表
        """
        params = {
            "page": page,
            "limit": min(limit, 100),
            "date_range": date_range
        }
        
        result = self._make_request("/v1/videos/ranking", params)
        return result.get("list", result.get("data", []))
    
    def get_shop_ranking(
        self,
        category: str = None,
        date_range: str = '7d',
        limit: int = 100,
        page: int = 1
    ) -> List[Dict]:
        """
        获取店铺排行数据
        
        Args:
            category: 店铺类目
            date_range: 时间范围 (1d, 7d, 30d)
            limit: 返回数量
            page: 页码
        
        Returns:
            店铺排行列表
        """
        params = {
            "page": page,
            "limit": min(limit, 100),
            "date_range": date_range
        }
        if category:
            params["category"] = category
        
        result = self._make_request("/v1/shops/ranking", params)
        return result.get("list", result.get("data", []))
    
    def test_connection(self) -> bool:
        """测试 API 连接"""
        try:
            logger.info("🧪 测试 FastMoss API 连接...")
            logger.info(f"   Base URL: {self.base_url}")
            logger.info(f"   Client ID: {self.client_id}")
            
            # 测试获取令牌
            token = self.get_token()
            logger.info(f"✅ Token 获取成功! Expires in: {token.get('expires_in')}s")
            
            # 尝试获取少量数据
            result = self._make_request("/product/v1/search", {"page": 1, "limit": 1})
            logger.info(f"✅ FastMoss API 连接成功!")
            return True
            
        except Exception as e:
            logger.error(f"❌ FastMoss API 连接失败: {e}")
            return False
    
    def search_products(
        self,
        keyword: str = None,
        category: str = None,
        sort_by: str = "sales",  # sales, growth, views
        days: int = 6,
        limit: int = 20,
        page: int = 1
    ) -> List[Dict]:
        """
        搜索商品（使用 /product/v1/search 接口）
        
        Args:
            keyword: 搜索关键词
            category: 商品类目
            sort_by: 排序方式 (sales-销量, growth-增长率, views-浏览量)
            days: 时间范围（天）
            limit: 返回数量
            page: 页码
        
        Returns:
            商品列表
        """
        params = {
            "page": page,
            "limit": min(limit, 100),
            "sort": sort_by,
            "days": days
        }
        
        if keyword:
            params["keyword"] = keyword
        if category:
            params["category"] = category
        
        result = self._make_request("/product/v1/search", params)
        return result.get("list", result.get("data", result.get("products", [])))
    
    def search_top_toys(self, days: int = 6, limit: int = 10) -> List[Dict]:
        """
        搜索近N天玩具类目销售金额最高的商品
        
        Args:
            days: 时间范围（默认6天）
            limit: 返回数量
        
        Returns:
            玩具商品列表
        """
        print(f"🔍 搜索近{days}天玩具类目热销商品...")
        
        products = self.search_products(
            category="toys",  # 玩具类目
            sort_by="sales",  # 按销量排序
            days=days,
            limit=limit
        )
        
        # 格式化输出
        formatted = []
        for p in products:
            formatted.append({
                "name": p.get("name", p.get("title", "N/A")),
                "sales": p.get("sales", p.get("sale", "N/A")),
                "gmv": p.get("gmv", "N/A"),
                "price": p.get("price", "N/A"),
                "tiktok_link": p.get("link", p.get("url", p.get("tiktok_url", "N/A"))),
                "shop_name": p.get("shop_name", p.get("shop", "N/A")),
                "growth": p.get("growth_rate", p.get("growth", 0))
            })
        
        return formatted
    
    def export_daily_report(self, output_dir: str = None) -> str:
        """
        导出每日爆品报告
        
        Args:
            output_dir: 输出目录
        
        Returns:
            报告文件路径
        """
        if not output_dir:
            output_dir = "/Users/cuiqq/Desktop/跨境选品/原始数据"
        
        date_str = datetime.now().strftime('%Y-%m-%d')
        output_file = f"{output_dir}/fastmoss_{date_str}.json"
        
        logger.info("📊 获取 FastMoss 数据...")
        
        # 获取各类数据
        products = self.get_product_ranking(limit=50)
        videos = self.get_video_ranking(limit=50)
        shops = self.get_shop_ranking(limit=30)
        
        report = {
            "date": datetime.now().isoformat(),
            "source": "fastmoss",
            "base_url": self.base_url,
            "data": {
                "products": products,
                "videos": videos,
                "shops": shops
            },
            "summary": {
                "total_products": len(products),
                "total_videos": len(videos),
                "total_shops": len(shops)
            }
        }
        
        # 保存到文件
        os.makedirs(output_dir, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"✅ 报告已保存: {output_file}")
        return output_file


def main():
    """测试脚本"""
    print("🚀 FastMoss API 测试\n")
    
    client = FastMossClient()
    
    # 测试连接
    if client.test_connection():
        print("\n📦 获取商品排行 TOP 10:")
        try:
            products = client.get_product_ranking(limit=10)
            
            if products:
                for i, product in enumerate(products[:10], 1):
                    name = product.get('name', product.get('title', 'N/A'))[:40]
                    gmv = product.get('gmv', product.get('sales', 'N/A'))
                    growth = product.get('growth_rate', product.get('growth', 0))
                    print(f"{i}. {name}...")
                    print(f"   GMV: {gmv} | 增长: {growth}%")
            else:
                print("暂无数据，请检查 API 权限")
        except Exception as e:
            print(f"获取商品数据失败: {e}")
        
        print("\n🎬 获取视频排行 TOP 5:")
        try:
            videos = client.get_video_ranking(limit=5)
            if videos:
                for i, video in enumerate(videos[:5], 1):
                    title = video.get('title', video.get('description', 'N/A'))[:40]
                    views = video.get('views', video.get('play_count', 'N/A'))
                    print(f"{i}. {title}...")
                    print(f"   播放: {views}")
            else:
                print("暂无视频数据")
        except Exception as e:
            print(f"获取视频数据失败: {e}")


if __name__ == "__main__":
    main()
