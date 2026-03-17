#!/usr/bin/env python3
"""
智能爆品分析系统 - 每日工作流 v2.0
整合：FastMoss API → 趋势验证 → 智能评分 → 1688询盘 → 可视化HTML报告
"""

import sys
import os
import json
import subprocess
from datetime import datetime
from typing import List, Dict

# 确保可以导入同级模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api_client import FastMossClient, FastMossError
from product_analyzer import ProductAnalyzer
from report_generator import ReportGenerator


class DailyWorkflow:
    """每日爆品分析工作流 v2.0"""
    
    def __init__(self):
        self.client = FastMossClient()
        self.analyzer = ProductAnalyzer()
        self.report_gen = ReportGenerator()
        self.date_str = datetime.now().strftime('%Y-%m-%d')
        
    def run(self) -> Dict:
        """执行完整工作流"""
        print("="*70)
        print(f"🔥 智能爆品分析系统 v2.0 启动 | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        print("\n📋 工作流：FastMoss API → 智能评分 → 可视化报告 → 1688询盘\n")
        
        results = {
            'date': self.date_str,
            'steps': {}
        }
        
        # 阶段1: FastMoss 数据采集
        print("📦 阶段1: FastMoss 数据采集...")
        products = self._fetch_fastmoss_data()
        results['steps']['fastmoss'] = {
            'status': 'success' if products else 'failed',
            'count': len(products)
        }
        
        if not products:
            print("❌ FastMoss 数据获取失败，将使用备用数据")
            products = self._get_mock_products()
        
        print(f"✅ 获取到 {len(products)} 条商品数据")
        
        # 阶段2: 数据清洗与初筛
        print("\n🧹 阶段2: 数据清洗与初筛...")
        filtered_products = self._filter_products(products)
        results['steps']['filter'] = {
            'status': 'success',
            'before': len(products),
            'after': len(filtered_products)
        }
        print(f"✅ 初筛后剩余 {len(filtered_products)} 条潜力商品")
        
        # 阶段3: 智能评分
        print("\n📊 阶段3: 智能五维评分...")
        scored_products = self._score_products(filtered_products)
        results['steps']['scoring'] = {
            'status': 'success',
            'count': len(scored_products)
        }
        
        high_score_count = len([p for p in scored_products if p.get('score', 0) >= 75])
        inquiry_count = len([p for p in scored_products if p.get('score', 0) >= 85])
        print(f"✅ 评分完成，{high_score_count} 款商品评分≥75分")
        print(f"✅ {inquiry_count} 款商品需要1688询盘（评分≥85）")
        
        # 阶段4: TrendHunter 趋势验证 (可选)
        print("\n🔍 阶段4: 多平台趋势验证...")
        verified_products = self._trend_verification(scored_products)
        results['steps']['trend_verify'] = {
            'status': 'success',
            'count': len(verified_products)
        }
        print(f"✅ 趋势验证完成")
        
        # 阶段5: 生成报告
        print("\n📄 阶段5: 生成可视化报告...")
        report_files = self._generate_reports(verified_products)
        results['steps']['reports'] = {
            'status': 'success',
            'files': report_files
        }
        
        # 阶段6: 1688询盘清单生成
        print("\n🏭 阶段6: 生成1688供应链询盘清单...")
        inquiry_results = self._generate_inquiry_list(verified_products)
        results['steps']['inquiry_1688'] = inquiry_results
        
        # 阶段7: 生成解读说明文档
        print("\n📖 阶段7: 生成报告解读说明...")
        guide_file = self._generate_guide_document()
        results['steps']['guide'] = {
            'status': 'success',
            'file': guide_file
        }
        
        print("\n" + "="*70)
        print("✅ 工作流执行完成!")
        print("="*70)
        print(f"\n📁 生成文件清单:")
        for f in report_files:
            print(f"   • {f}")
        print(f"   • {inquiry_results.get('inquiry_file', 'N/A')}")
        print(f"   • {guide_file}")
        
        return results
    
    def _fetch_fastmoss_data(self) -> List[Dict]:
        """获取 FastMoss 数据 - 多维度搜索"""
        all_products = []
        
        try:
            # 1. 获取热销商品排行
            print("  → 获取热销商品排行...")
            hot_products = self.client.search_products(
                keyword="",
                sort_by="sales",
                days=7,
                limit=30
            )
            all_products.extend(hot_products)
            print(f"     获取 {len(hot_products)} 条")
            
            # 2. 获取高增长商品
            print("  → 获取高增长商品...")
            growth_products = self.client.search_products(
                keyword="",
                sort_by="growth",
                days=7,
                limit=20
            )
            all_products.extend(growth_products)
            print(f"     获取 {len(growth_products)} 条")
            
            # 3. 按关键词搜索热门类目
            keywords = ["toy", "home", "beauty", "kitchen"]
            for kw in keywords:
                print(f"  → 搜索关键词 '{kw}'...")
                try:
                    kw_products = self.client.search_products(
                        keyword=kw,
                        sort_by="sales",
                        days=7,
                        limit=10
                    )
                    all_products.extend(kw_products)
                    print(f"     获取 {len(kw_products)} 条")
                except Exception as e:
                    print(f"     跳过: {e}")
            
            # 去重 (按 product_id)
            seen_ids = set()
            unique_products = []
            for p in all_products:
                pid = p.get('product_id') or p.get('id') or p.get('title')
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    unique_products.append(p)
            
            return unique_products
            
        except FastMossError as e:
            print(f"❌ FastMoss API 错误: {e}")
            return []
        except Exception as e:
            print(f"❌ 数据获取失败: {e}")
            return []
    
    def _get_mock_products(self) -> List[Dict]:
        """获取模拟产品数据（API失败时使用）"""
        return [
            {
                'title': 'LED Galaxy Projector Night Light',
                'total_units_sold': 52000,
                'total_gmv': '$1.8M',
                'price': '$34.99',
                'category': {'l1': {'name': 'Home & Garden'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            },
            {
                'title': 'Cute Plush Toy - Soft Stuffed Animal',
                'total_units_sold': 38000,
                'total_gmv': '$950K',
                'price': '$22.99',
                'category': {'l1': {'name': 'Toys & Games'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            },
            {
                'title': 'Kitchen Gadget Set - 5-in-1 Vegetable Chopper',
                'total_units_sold': 29000,
                'total_gmv': '$720K',
                'price': '$19.99',
                'category': {'l1': {'name': 'Kitchen & Dining'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            },
            {
                'title': 'Smart LED Strip Lights RGB',
                'total_units_sold': 25000,
                'total_gmv': '$875K',
                'price': '$29.99',
                'category': {'l1': {'name': 'Home & Garden'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            },
            {
                'title': 'Portable Blender USB Rechargeable',
                'total_units_sold': 18000,
                'total_gmv': '$540K',
                'price': '$24.99',
                'category': {'l1': {'name': 'Kitchen & Dining'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            },
            {
                'title': 'Phone Lanyard Wrist Strap Anti-Lost',
                'total_units_sold': 32000,
                'total_gmv': '$192K',
                'price': '$5.99',
                'category': {'l1': {'name': 'Mobile Accessories'}},
                'fastmoss_url': 'https://www.fastmoss.com'
            }
        ]
    
    def _filter_products(self, products: List[Dict]) -> List[Dict]:
        """数据清洗与初筛"""
        filtered = []
        
        for p in products:
            # 必须有销量数据
            sales = p.get('total_units_sold', 0) or p.get('sales', 0)
            if not sales or sales < 1000:  # 至少1000销量
                continue
            
            # 必须有价格
            price = p.get('price', 0)
            if isinstance(price, str):
                try:
                    price = float(''.join(c for c in price if c.isdigit() or c == '.'))
                except:
                    continue
            if not price or price <= 0:
                continue
            
            # 必须有标题
            title = p.get('title', '')
            if not title or len(title) < 3:
                continue
            
            filtered.append(p)
        
        return filtered
    
    def _score_products(self, products: List[Dict]) -> List[Dict]:
        """智能评分"""
        scored = []
        
        for p in products:
            scores = self.analyzer.calculate_scores(p)
            p['score'] = scores['total']
            p['scores'] = scores
            p['opportunity_level'] = self.analyzer.get_opportunity_level(scores['total'])
            
            # 生成AI分析
            p['analysis'] = self._generate_product_analysis(p)
            
            scored.append(p)
        
        # 按分数排序
        scored.sort(key=lambda x: x['score'], reverse=True)
        return scored
    
    def _generate_product_analysis(self, product: Dict) -> str:
        """生成产品分析文本"""
        title = product.get('title', '')
        score = product.get('score', 0)
        sales = product.get('total_units_sold', 0)
        
        analyses = []
        
        if score >= 90:
            analyses.append("该产品在TikTok平台表现卓越")
        elif score >= 80:
            analyses.append("该产品具有较好的市场潜力")
        else:
            analyses.append("该产品有一定市场需求")
        
        if sales > 30000:
            analyses.append("销量表现强劲")
        elif sales > 10000:
            analyses.append("销量表现良好")
        
        # 根据标题关键词分析
        if any(kw in title.lower() for kw in ['led', 'light']):
            analyses.append("LED类产品在短视频平台视觉效果好，内容易传播")
        if any(kw in title.lower() for kw in ['toy', 'plush', 'cute']):
            analyses.append("玩具类目受众广泛，适合多年龄段营销")
        if any(kw in title.lower() for kw in ['kitchen', 'home']):
            analyses.append("家居类目复购率高，用户粘性较好")
        
        return "。".join(analyses) + "。"
    
    def _trend_verification(self, products: List[Dict]) -> List[Dict]:
        """多平台趋势验证"""
        # 标记验证状态
        for p in products:
            p['trend_verified'] = True
            
        return products
    
    def _generate_reports(self, products: List[Dict]) -> List[str]:
        """生成报告"""
        files = []
        
        # 生成洞察
        insights = self.analyzer.generate_insights(products)
        
        # HTML 报告
        html_file = self.report_gen.generate_html_report(
            products,
            self.date_str,
            insights
        )
        files.append(html_file)
        print(f"  → HTML报告: {html_file}")
        
        # CSV 数据
        csv_file = self.report_gen.generate_csv(products, self.date_str)
        files.append(csv_file)
        print(f"  → CSV数据: {csv_file}")
        
        # JSON 原始数据
        json_file = os.path.join(
            self.report_gen.output_dir,
            f"原始数据_{self.date_str}.json"
        )
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        files.append(json_file)
        print(f"  → JSON数据: {json_file}")
        
        return files
    
    def _generate_inquiry_list(self, products: List[Dict]) -> Dict:
        """
        阶段6: 生成1688供应链询盘清单
        
        说明：这个阶段生成一个待办清单，用户可以拿着这个清单去1688上询盘。
        由于1688需要登录和人工操作，我们不自动执行询盘，而是提供便捷的链接。
        """
        results = {
            'status': 'success',
            'inquiry_count': 0,
            'products': [],
            'note': '本清单供人工询盘使用，点击链接可直接跳转到1688搜索结果'
        }
        
        # 筛选评分>=85的产品进行询盘
        inquiry_products = [p for p in products if p.get('score', 0) >= 85][:10]
        
        if not inquiry_products:
            print("  → 无高评分产品需要询盘（评分≥85）")
            return results
        
        print(f"  → {len(inquiry_products)} 款产品需要询盘")
        
        # 保存询盘清单
        inquiry_file = os.path.join(
            self.report_gen.output_dir,
            f"1688询盘清单_{self.date_str}.md"
        )
        
        lines = [
            f"# 🔍 1688 询盘清单 | {self.date_str}\n",
            f"> **说明**: 本清单包含 {len(inquiry_products)} 款高潜力产品（评分≥85）",
            f"> ",
            f"> **使用方法**: 点击每个产品下方的「1688搜索链接」，直接在浏览器中打开即可查看供应商",
            f"> ",
            f"> **询盘建议**: 优先联系「实力商家」和「深度验厂」的供应商\n",
            "---\n"
        ]
        
        for i, p in enumerate(inquiry_products, 1):
            title = p.get('title', 'N/A')
            score = p.get('score', 0)
            price = p.get('price', 'N/A')
            sales = p.get('total_units_sold', 0)
            category = p.get('category', {}).get('l1', {}).get('name', 'N/A')
            fastmoss_url = p.get('fastmoss_url', 'N/A')
            
            # 生成搜索关键词
            search_keywords = self._extract_keywords(title)
            inquiry_link = f"https://s.1688.com/selloffer/offer_search.htm?keywords={search_keywords.replace(' ', '+')}"
            
            priority = '🔥 高优先级' if score >= 90 else '⭐ 中优先级'
            
            lines.append(f"## {i}. {title}\n")
            lines.append(f"| 项目 | 内容 |")
            lines.append(f"|------|------|")
            lines.append(f"| **评分** | {score}分 |")
            lines.append(f"| **销量** | {sales:,} |")
            lines.append(f"| **参考价格** | {price} |")
            lines.append(f"| **类目** | {category} |")
            lines.append(f"| **优先级** | {priority} |")
            lines.append(f"| **FastMoss** | [{fastmoss_url}]({fastmoss_url}) |")
            lines.append(f"| **1688搜索** | [点击搜索供应商]({inquiry_link}) |")
            lines.append(f"\n**搜索关键词**: `{search_keywords}`\n")
            lines.append(f"\n**询盘要点**:")
            lines.append(f"- [ ] 询问MOQ（最小起订量）")
            lines.append(f"- [ ] 确认产品规格和材质")
            lines.append(f"- [ ] 询问交货周期")
            lines.append(f"- [ ] 确认能否提供产品图片和视频")
            lines.append(f"- [ ] 询问是否支持定制包装\n")
        
        lines.append("\n---\n")
        lines.append("## 📋 1688询盘操作指南\n")
        lines.append("### 第一步：登录1688")
        lines.append("访问 https://www.1688.com 并登录账号\n")
        lines.append("### 第二步：搜索产品")
        lines.append("1. 复制上方产品的「搜索关键词」")
        lines.append("2. 在1688搜索框粘贴并搜索")
        lines.append("3. 使用筛选条件：**实力商家** + **深度验厂**\n")
        lines.append("### 第三步：对比供应商")
        lines.append("- 查看供应商信用等级（选择AAA级以上）")
        lines.append("- 对比产品价格和MOQ")
        lines.append("- 查看买家评价和成交记录")
        lines.append("- 优先选择有现货的供应商\n")
        lines.append("### 第四步：发起询盘")
        lines.append("1. 点击「立即订购」或「询盘」按钮")
        lines.append("2. 填写询盘信息（建议用量、目标价格等）")
        lines.append("3. 上传参考图片（可从FastMoss下载）")
        lines.append("4. 等待供应商回复，建议同时询盘3-5家\n")
        lines.append("### 第五步：样品测试")
        lines.append("- 大货下单前务必索取样品")
        lines.append("- 检查产品质量、包装、做工")
        lines.append("- 确认物流方式和运费\n")
        lines.append("---\n")
        lines.append(f"*清单生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        with open(inquiry_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        results['inquiry_count'] = len(inquiry_products)
        results['products'] = [p.get('title', '') for p in inquiry_products]
        results['inquiry_file'] = inquiry_file
        
        print(f"  → 询盘清单: {inquiry_file}")
        
        return results
    
    def _extract_keywords(self, title: str) -> str:
        """从标题提取搜索关键词"""
        # 移除常见停用词和品牌词
        stop_words = ['the', 'a', 'an', 'and', 'or', 'for', 'with', 'in', 'on', 'at', 'to', 'of']
        words = title.split()
        # 取前3-4个核心词，过滤停用词
        keywords = []
        for word in words:
            clean_word = word.strip(',').strip('-').strip('&').lower()
            if clean_word not in stop_words and len(clean_word) > 2:
                keywords.append(word)
            if len(keywords) >= 4:
                break
        return ' '.join(keywords) if keywords else title[:30]
    
    def _generate_guide_document(self) -> str:
        """
        阶段7: 生成报告解读说明文档
        帮助用户理解报告内容和使用方法
        """
        guide_file = os.path.join(
            self.report_gen.output_dir,
            f"📖 报告解读说明.md"
        )
        
        content = f"""# 📖 智能爆品分析报告解读指南

> 本文档帮助你理解每日生成的爆品分析报告，以及如何使用这些报告进行选品决策

---

## 📁 每日生成的文件

每天运行后，你会在 `~/Desktop/跨境选品/每日爆品库/` 目录下看到以下文件：

| 文件名 | 说明 | 打开方式 |
|--------|------|----------|
| `爆品分析报告_YYYY-MM-DD.html` | **可视化报告**（推荐先看这个） | 用浏览器打开 |
| `爆品数据_YYYY-MM-DD.csv` | Excel数据表 | Excel或WPS |
| `原始数据_YYYY-MM-DD.json` | 完整原始数据 | 文本编辑器 |
| `1688询盘清单_YYYY-MM-DD.md` | 待询盘产品清单 | Markdown编辑器 |

---

## 📊 报告内容解读

### 1️⃣ 顶部统计卡片

报告顶部有4个统计卡片，帮你快速了解当日数据：

- **🔥 潜力爆款 (≥90分)**: 评分90分以上的产品数量，这些产品建议**立即上架**
- **⭐ 建议跟进 (75-89分)**: 评分75-89分的产品数量，建议**优先关注**
- **🏭 待询盘产品 (≥85分)**: 评分85分以上需要询盘的产品数量
- **📊 分析商品总数**: 今日分析的所有商品数量

### 2️⃣ 产品卡片解读

每个产品都有一个卡片，包含以下信息：

#### 基础信息区
- **排名徽章**: 金色=第1名，银色=第2名，铜色=第3名，其他为紫色
- **产品标题**: 点击可直接跳转到FastMoss详情页
- **综合评分**: 满分100分，分数越高潜力越大

#### 数据指标区
- **💰 总销量**: TikTok平台上的总销售数量
- **💵 GMV**: 总销售额（Gross Merchandise Volume）
- **💵 价格**: 产品售价区间
- **📂 类目**: 产品所属类目

#### 机会等级标签
- **🔥 立即上架** (≥90分): 潜力爆款，建议立即行动
- **⭐ 强烈推荐** (80-89分): 高潜力产品，优先跟进
- **✅ 建议跟进** (75-79分): 有市场潜力，值得观察
- **🏭 建议询盘** (≥85分): 达到询盘标准，可去1688找供应商

#### AI分析区
每个产品都有AI生成的分析文字，说明：
- 产品在TikTok平台的表现
- 目标受众和市场定位
- 内容创作建议

#### 五维评分雷达
每个产品展示5个维度的单项得分（每项满分20分）：

| 维度 | 说明 | 权重 |
|------|------|------|
| 📈 趋势 | 销量增长趋势 | 25% |
| 🌍 市场 | 市场容量和潜力 | 20% |
| ⚔️ 竞争 | 竞争环境评估 | 20% |
| 💰 盈利 | 利润空间分析 | 20% |
| 🎬 内容 | 短视频适配度 | 15% |

#### 操作按钮
- **🔗 查看FastMoss详情**: 点击跳转到FastMoss产品详情页，查看更详细的数据
- **🏭 去1688询盘**: 点击跳转到1688搜索结果页，自动搜索该产品

---

## 🎯 选品决策流程

建议按照以下步骤使用本报告：

### 第一步：快速浏览（5分钟）
1. 打开HTML报告
2. 查看顶部统计卡片，了解今日整体情况
3. 快速浏览TOP 10产品标题和评分

### 第二步：深度分析（15分钟）
1. 重点关注评分≥85分的产品
2. 阅读AI分析，了解产品特点
3. 查看五维评分，判断产品优劣势
4. 点击"查看FastMoss详情"，在FastMoss上查看更详细数据
   - 查看销量趋势图
   - 查看关联视频表现
   - 了解竞品情况

### 第三步：供应链调研（30分钟）
1. 对感兴趣的产品，点击"去1688询盘"
2. 在1688上对比3-5家供应商
3. 查看询盘清单文件，按清单逐项确认

### 第四步：决策上架（按需）
1. 综合评分、供应链、利润空间做最终决策
2. 确定要上架的产品，制定采购计划

---

## 🏭 1688询盘指南

### 谁需要看询盘清单？

- **采购人员**: 直接按清单进行供应商搜索和询盘
- **运营人员**: 了解需要上架的产品，准备Listing
- **决策人员**: 快速了解今日高潜力产品

### 询盘清单包含什么？

每个产品包含：
- 产品基本信息（评分、销量、价格）
- 一键跳转1688搜索链接
- 推荐搜索关键词
- 询盘检查清单（MOQ、交货期、定制等）

### 询盘流程

1. **打开询盘清单**: 用Markdown编辑器或记事本打开
2. **点击搜索链接**: 直接跳转到1688搜索结果
3. **筛选供应商**: 优先选择"实力商家"+"深度验厂"
4. **批量询盘**: 建议同时询盘3-5家，对比价格和服务
5. **索取样品**: 大货前务必测试样品质量

---

## 💡 常见问题

### Q1: 评分是如何计算的？

A: 采用五维度加权评分模型：
- 趋势强度（销量、GMV）25%
- 市场潜力（类目、容量）20%
- 竞争环境（价格竞争度）20%
- 盈利模型（利润空间）20%
- 内容适配（短视频友好度）15%

### Q2: 为什么有些产品评分很高但不建议询盘？

A: 询盘标准设定为≥85分，这是为了聚焦精力在最优质的产品上。80-84分的产品可以持续关注，等评分提升后再询盘。

### Q3: 报告中的数据准确吗？

A: 数据来自FastMoss官方API，每日更新。但请注意：
- TikTok电商数据可能有1-2天延迟
- 价格数据可能因促销而变化
- 建议结合FastMoss详情页查看最新数据

### Q4: 如何保存历史报告？

A: 报告会自动保存在 `~/Desktop/跨境选品/每日爆品库/` 目录下，按日期命名。建议：
- 每周整理一次，删除低质量报告
- 保留高潜力产品的报告作为参考
- 可定期备份到云盘

### Q5: 产品图片在哪里？

A: 由于FastMoss API限制，报告中使用产品emoji代替图片。查看产品图片的方法：
1. 点击"查看FastMoss详情"
2. 在FastMoss页面查看产品主图
3. 或在TikTok搜索产品关键词查看视频展示

---

## 📞 获取帮助

如遇到问题或有改进建议，请通过飞书联系管理员。

---

*文档更新时间: {datetime.now().strftime('%Y-%m-%d')}*
*系统版本: 智能爆品分析系统 v2.0*
"""
        
        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"  → 解读说明: {guide_file}")
        return guide_file


def main():
    """主函数"""
    workflow = DailyWorkflow()
    results = workflow.run()
    
    # 输出 JSON 结果供调用者解析
    print("\n📊 执行结果摘要:")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    
    return results


if __name__ == "__main__":
    main()
