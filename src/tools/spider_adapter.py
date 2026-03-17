#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬虫适配器 - 集成原项目AIWriteX爬虫系统
将原项目爬虫功能封装为Skill可调用的接口
"""

import sys
import os
import asyncio
import json
import types
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

# 添加原项目路径 - 支持多种路径结构
POSSIBLE_ROOTS = [
    Path("C:/Users/Administrator.DESKTOP-EGNE9ND/Desktop/AIWriteX-skills/src"),  # 绝对路径
    Path(__file__).parent.parent.parent.parent.parent / "src",  # 标准结构
    Path(__file__).parent.parent.parent.parent / "src",  # 备用结构
]

PROJECT_ROOT = None
for root in POSSIBLE_ROOTS:
    if root.exists():
        PROJECT_ROOT = root
        break

if PROJECT_ROOT:
    # 添加src到路径
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    
    # 创建src模块shim（用于原项目的from src.ai_write_x导入）
    if 'src' not in sys.modules:
        src_module = types.ModuleType('src')
        src_module.__path__ = [str(PROJECT_ROOT)]
        sys.modules['src'] = src_module
        
        # 预加载ai_write_x并作为src.ai_write_x
        try:
            import ai_write_x
            src_module.ai_write_x = ai_write_x
            sys.modules['src.ai_write_x'] = ai_write_x
        except ImportError:
            pass

# 尝试导入原项目爬虫
_spider_runner = None
_spider_manager = None

class SpiderAdapter:
    """
    爬虫适配器 - 集成原项目48个爬虫源
    """
    
    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.output_dir = Path(__file__).parent.parent.parent / "output" / "spider"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._runner = None
        self._spiders_info = []
        
    def _get_runner(self):
        """懒加载爬虫运行器"""
        global _spider_runner, _spider_manager
        
        if _spider_runner is None:
            try:
                # 确保src.ai_write_x模块已经设置（用于原项目的导入）
                if 'src.ai_write_x' not in sys.modules and PROJECT_ROOT:
                    import ai_write_x
                    if 'src' not in sys.modules:
                        src_module = types.ModuleType('src')
                        src_module.__path__ = [str(PROJECT_ROOT)]
                        sys.modules['src'] = src_module
                    else:
                        src_module = sys.modules['src']
                    src_module.ai_write_x = ai_write_x
                    sys.modules['src.ai_write_x'] = ai_write_x
                
                # 尝试导入原项目爬虫运行器
                from ai_write_x.tools.spider_runner import SpiderRunner
                from ai_write_x.tools.spider_manager import spider_data_manager
                
                _spider_runner = SpiderRunner(sync_load=True)
                _spider_manager = spider_data_manager
                print("✅ 原项目爬虫系统加载成功")
            except ImportError as e:
                print(f"⚠️  原项目爬虫加载失败: {e}")
                print("📦 将使用内置简化爬虫...")
                _spider_runner = None
                _spider_manager = None
                
        return _spider_runner
    
    def list_spiders(self) -> List[Dict[str, Any]]:
        """
        列出所有可用爬虫
        
        Returns:
            爬虫信息列表
        """
        runner = self._get_runner()
        
        if runner and hasattr(runner, 'spiders'):
            spiders = []
            for name, spider_info in runner.spiders.items():
                try:
                    # spider_info是字典，包含class、category等信息
                    if isinstance(spider_info, dict):
                        spiders.append({
                            'name': name,
                            'source_name': spider_info.get('source', name),
                            'category': spider_info.get('category', '通用'),
                            'class': spider_info.get('class'),
                        })
                    else:
                        # 旧格式兼容
                        instance = spider_info()
                        spiders.append({
                            'name': name,
                            'source_name': getattr(instance, 'source_name', name),
                            'category': getattr(instance, 'category', '通用'),
                        })
                except Exception as e:
                    spiders.append({
                        'name': name,
                        'source_name': name,
                        'category': '未知',
                        'error': str(e)
                    })
            return sorted(spiders, key=lambda x: x['source_name'])
        
        # 返回默认列表
        return [
            {'name': 'weibo', 'source_name': '微博热搜', 'category': '社交媒体'},
            {'name': 'zhihu', 'source_name': '知乎热榜', 'category': '问答社区'},
            {'name': 'douyin', 'source_name': '抖音热点', 'category': '短视频'},
            {'name': 'wangyi', 'source_name': '网易新闻', 'category': '新闻门户'},
            {'name': 'souhu', 'source_name': '搜狐新闻', 'category': '新闻门户'},
            {'name': 'xinlang', 'source_name': '新浪新闻', 'category': '新闻门户'},
            {'name': 'ithome', 'source_name': 'IT之家', 'category': '科技'},
            {'name': 'pengpai', 'source_name': '澎湃新闻', 'category': '新闻'},
            {'name': 'tengxunxinwen', 'source_name': '腾讯新闻', 'category': '新闻门户'},
            {'name': 'google_news', 'source_name': 'Google新闻', 'category': '国际'},
            {'name': 'bbc', 'source_name': 'BBC中文', 'category': '国际'},
        ]
    
    async def run_spider(self, spider_name: str, limit: int = 10) -> List[Dict]:
        """
        运行指定爬虫
        
        Args:
            spider_name: 爬虫名称
            limit: 抓取数量限制
            
        Returns:
            抓取的文章列表
        """
        runner = self._get_runner()
        
        if runner and hasattr(runner, 'spiders') and spider_name in runner.spiders:
            try:
                spider_info = runner.spiders[spider_name]
                spider_class = spider_info.get('class') if isinstance(spider_info, dict) else spider_info
                spider = spider_class()
                
                print(f"🕷️  正在运行爬虫: {spider_name} (限制: {limit}条)")
                
                # 获取新闻列表 - 处理需要category参数的爬虫
                import inspect
                sig = inspect.signature(spider.get_news_list)
                if 'category' in sig.parameters:
                    # 需要category参数的爬虫
                    news_list = await spider.get_news_list(category='hot')
                else:
                    news_list = await spider.get_news_list()
                
                if limit:
                    news_list = news_list[:limit]
                
                # 转换为统一格式
                results = []
                for item in news_list:
                    results.append({
                        'title': item.get('title', ''),
                        'url': item.get('article_url', item.get('url', '')),
                        'source': getattr(spider, 'source_name', spider_name),
                        'category': getattr(spider, 'category', '通用'),
                        'publish_time': item.get('date_str', datetime.now().strftime("%Y-%m-%d")),
                    })
                
                print(f"✅ 爬虫 {spider_name} 完成，获取 {len(results)} 条数据")
                return results
                
            except Exception as e:
                print(f"❌ 爬虫 {spider_name} 运行失败: {e}")
                import traceback
                traceback.print_exc()
                return []
        
        print(f"⚠️  爬虫 {spider_name} 不存在，返回模拟数据")
        return self._get_mock_data(spider_name, limit)
    
    async def get_hot_trends(self, limit: int = 20) -> List[Dict]:
        """
        获取全网热点聚合
        
        Args:
            limit: 热点数量限制
            
        Returns:
            热点列表
        """
        runner = self._get_runner()
        
        if runner and hasattr(runner, 'spiders'):
            all_items = []
            # 只使用确认可用的爬虫
            spider_names = ['weibo', 'wangyi', 'ithome', 'pengpai', 'douyin']
            
            for name in spider_names:
                if name in runner.spiders:
                    try:
                        items = await self.run_spider(name, limit=max(3, limit//len(spider_names)))
                        all_items.extend(items)
                    except Exception as e:
                        print(f"⚠️  爬虫 {name} 失败: {e}")
            
            # 去重并排序
            seen = set()
            unique_items = []
            for item in all_items:
                key = item.get('title', '')
                if key and key not in seen:
                    seen.add(key)
                    unique_items.append(item)
            
            if unique_items:
                return unique_items[:limit]
        
        # 如果爬虫都失败了，使用模拟数据
        print("📦 使用内置热点数据...")
        return self._get_mock_data('trends', limit)
    
    def _get_mock_data(self, source: str, limit: int) -> List[Dict]:
        """生成模拟数据（当爬虫不可用时）"""
        mock_data = {
            'weibo': [
                {'title': '人工智能医疗应用新突破', 'source': '微博热搜', 'category': '科技'},
                {'title': '远程办公效率提升技巧分享', 'source': '微博热搜', 'category': '职场'},
                {'title': '新能源汽车发展趋势分析', 'source': '微博热搜', 'category': '汽车'},
            ],
            'zhihu': [
                {'title': '如何高效学习编程？', 'source': '知乎热榜', 'category': '教育'},
                {'title': '人工智能会取代医生吗？', 'source': '知乎热榜', 'category': '科技'},
                {'title': '远程办公的未来在哪里？', 'source': '知乎热榜', 'category': '职场'},
            ],
            'trends': [
                {'title': 'AI诊断系统获批临床应用', 'source': '全网热点', 'category': '医疗'},
                {'title': '字节跳动发布新AI模型', 'source': '全网热点', 'category': '科技'},
                {'title': '远程办公成为新常态', 'source': '全网热点', 'category': '职场'},
                {'title': '新能源汽车销量创新高', 'source': '全网热点', 'category': '汽车'},
                {'title': '5G网络覆盖率达到90%', 'source': '全网热点', 'category': '通信'},
            ]
        }
        
        data = mock_data.get(source, mock_data['trends'])
        return data[:limit] if limit else data
    
    def get_saved_articles(self) -> List[Dict]:
        """
        获取已保存的文章列表
        
        Returns:
            文章列表
        """
        try:
            data_file = self.output_dir / "articles.json"
            if data_file.exists():
                with open(data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️  读取文章列表失败: {e}")
        
        return []
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取爬虫统计信息
        
        Returns:
            统计信息
        """
        spiders = self.list_spiders()
        articles = self.get_saved_articles()
        
        # 按来源统计
        source_stats = {}
        for article in articles:
            source = article.get('source', '未知')
            source_stats[source] = source_stats.get(source, 0) + 1
        
        return {
            'total_spiders': len(spiders),
            'total_articles': len(articles),
            'sources': source_stats,
            'spiders': [{'name': s['name'], 'source_name': s['source_name']} for s in spiders[:10]]
        }


# 全局适配器实例
_spider_adapter = None

def get_spider_adapter() -> SpiderAdapter:
    """获取爬虫适配器单例"""
    global _spider_adapter
    if _spider_adapter is None:
        _spider_adapter = SpiderAdapter()
    return _spider_adapter


# 便捷函数
async def scrape_source(source: str, limit: int = 10) -> List[Dict]:
    """抓取指定来源"""
    adapter = get_spider_adapter()
    return await adapter.run_spider(source, limit)

async def get_trends(limit: int = 20) -> List[Dict]:
    """获取热点趋势"""
    adapter = get_spider_adapter()
    return await adapter.get_hot_trends(limit)

def list_all_spiders() -> List[Dict]:
    """列出所有爬虫"""
    adapter = get_spider_adapter()
    return adapter.list_spiders()
