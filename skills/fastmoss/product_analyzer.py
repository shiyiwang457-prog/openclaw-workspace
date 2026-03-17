#!/usr/bin/env python3
"""
智能爆品分析系统 - 核心分析模块
整合 FastMoss API + 趋势验证 + 评分模型
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Any

class ProductAnalyzer:
    """商品智能分析器"""
    
    def __init__(self):
        self.score_weights = {
            'trend_strength': 0.25,    # 趋势强度
            'market_potential': 0.20,   # 市场潜力
            'competition': 0.20,        # 竞争环境
            'profit_model': 0.20,       # 盈利模型
            'content_fit': 0.15         # 内容适配
        }
    
    def calculate_scores(self, product: Dict, trend_data: Dict = None) -> Dict[str, float]:
        """
        五维度智能评分
        
        Returns:
            {
                'trend_strength': float (0-20),
                'market_potential': float (0-20),
                'competition': float (0-20),
                'profit_model': float (0-20),
                'content_fit': float (0-20),
                'total': float (0-100)
            }
        """
        scores = {}
        
        # 1. 趋势强度评分 (基于 FastMoss 数据)
        sales = product.get('total_units_sold', 0)
        gmv = product.get('total_gmv', 0)
        if isinstance(gmv, str):
            gmv = self._parse_gmv(gmv)
        
        # 销量评分
        if sales > 50000:
            scores['trend_strength'] = 20
        elif sales > 30000:
            scores['trend_strength'] = 17
        elif sales > 10000:
            scores['trend_strength'] = 14
        elif sales > 5000:
            scores['trend_strength'] = 10
        else:
            scores['trend_strength'] = 7
        
        # 2. 市场潜力评分
        category = product.get('category', {}).get('l1', {}).get('name', '').lower()
        high_potential_cats = ['beauty', 'home', 'kitchen', 'health']
        if any(cat in category for cat in high_potential_cats):
            scores['market_potential'] = 18
        else:
            scores['market_potential'] = 14
        
        # 3. 竞争环境评分 (价格竞争度)
        price = product.get('price', 0)
        if isinstance(price, str):
            price = self._parse_price(price)
        
        if 10 <= price <= 50:
            scores['competition'] = 16  # 中等价位竞争适中
        elif price < 10:
            scores['competition'] = 12  # 低价竞争激烈
        else:
            scores['competition'] = 14
        
        # 4. 盈利模型评分
        if 15 <= price <= 40:
            scores['profit_model'] = 18  # 最佳利润区间
        elif 10 <= price < 15:
            scores['profit_model'] = 15
        else:
            scores['profit_model'] = 12
        
        # 5. 内容适配评分 (TikTok友好度)
        title = product.get('title', '').lower()
        visual_keywords = ['led', 'light', 'display', 'color', 'magic', 'cute', 'funny']
        if any(kw in title for kw in visual_keywords):
            scores['content_fit'] = 18
        else:
            scores['content_fit'] = 14
        
        # 计算总分
        total = sum(
            scores[k] * self.score_weights[k] * 5  # 权重归一化到100分
            for k in self.score_weights.keys()
        )
        scores['total'] = round(total, 1)
        
        return scores
    
    def _parse_gmv(self, gmv_str: str) -> float:
        """解析GMV字符串为数值"""
        if not gmv_str:
            return 0
        # 处理类似 "$1.2M", "$50K" 的格式
        gmv_str = str(gmv_str).replace('$', '').replace(',', '').strip()
        if 'M' in gmv_str.upper():
            return float(gmv_str.upper().replace('M', '')) * 1000000
        elif 'K' in gmv_str.upper():
            return float(gmv_str.upper().replace('K', '')) * 1000
        try:
            return float(gmv_str)
        except:
            return 0
    
    def _parse_price(self, price_str) -> float:
        """解析价格字符串"""
        if isinstance(price_str, (int, float)):
            return float(price_str)
        if not price_str:
            return 0
        # 提取数字
        match = re.search(r'[\d.]+', str(price_str))
        return float(match.group()) if match else 0
    
    def get_opportunity_level(self, score: float) -> str:
        """根据分数返回机会等级"""
        if score >= 90:
            return '🔥 立即上架'
        elif score >= 80:
            return '⭐ 强烈推荐'
        elif score >= 75:
            return '✅ 建议跟进'
        elif score >= 60:
            return '⏳ 观察中'
        else:
            return '❌ 不推荐'
    
    def generate_insights(self, products: List[Dict]) -> List[str]:
        """生成选品洞察"""
        insights = []
        
        # 分析类目分布
        categories = {}
        for p in products:
            cat = p.get('category', {}).get('l1', {}).get('name', 'Unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        top_category = max(categories.items(), key=lambda x: x[1]) if categories else ('Unknown', 0)
        insights.append(f"今日热点集中在 **{top_category[0]}** 类目，占比 {top_category[1]/len(products)*100:.1f}%")
        
        # 价格区间分析
        prices = []
        for p in products:
            price = p.get('price', 0)
            if isinstance(price, str):
                price = self._parse_price(price)
            if price > 0:
                prices.append(price)
        
        if prices:
            avg_price = sum(prices) / len(prices)
            insights.append(f"热销商品平均价格 **${avg_price:.2f}**，建议定价区间 $15-$40")
        
        # 趋势分析
        high_score_products = [p for p in products if p.get('score', 0) >= 85]
        if len(high_score_products) >= 3:
            insights.append(f"发现 **{len(high_score_products)}** 款高潜力爆款(评分≥85)，建议优先跟进")
        
        return insights


if __name__ == "__main__":
    # 测试
    analyzer = ProductAnalyzer()
    test_product = {
        'title': 'LED Magic Lamp',
        'total_units_sold': 35000,
        'total_gmv': '$1.2M',
        'price': '$25.99',
        'category': {'l1': {'name': 'Home & Garden'}}
    }
    scores = analyzer.calculate_scores(test_product)
    print("评分结果:", scores)
    print("机会等级:", analyzer.get_opportunity_level(scores['total']))
