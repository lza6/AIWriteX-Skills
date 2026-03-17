#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V31.5.0 - Stage 7: Persistence & Publishing
"""

import time
from datetime import datetime
from pathlib import Path
from .base import WorkflowStage, WorkflowContext
from ..logger import get_logger
from ..config import get_config
from ..learning_engine import get_learning_engine
from ..quality_engine import get_quality_engine
from ..exceptions import handle_exception
from tools.dashboard_gen import generate_dashboard

class PersistenceStage(WorkflowStage):
    """Stage 7: Persistence & Publishing"""
    
    def __init__(self):
        super().__init__("Persistence", 7)
    
    @handle_exception
    def _execute_implementation(self, context: WorkflowContext) -> WorkflowContext:
        """Execute persistence stage"""
        self.memory.update_session_state(
            task=f"Stage {self.stage_num}: {self.name}",
            actions=["File Persistence", "Autonomous Learning Analysis"],
            decisions=[f"Article generated: {context.title}"]
        )
        
        start_time = time.time()
        config = get_config()
        
        # 1. Save to file
        output_dir = Path('./output')
        output_dir.mkdir(exist_ok=True)
        
        # Generate safe filename
        safe_title = "".join(c for c in context.title if c.isalnum() or c in (' ', '-', '_')).rstrip()[:50]
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{safe_title}.html"
        filepath = output_dir / filename
        
        filepath.write_text(context.html_content, encoding='utf-8')
        context.metadata['output_path'] = str(filepath)
        
        self.logger.info(f"💾 文章已保存: {filepath}")
        
        # [V31] Working Buffer - 记录任务完成
        if hasattr(self.memory, 'hot_ram'):
            self.memory.hot_ram.append_to_buffer("TASK", f"Completed workflow for {context.topic}. Output: {filepath}")
        
        # 2. Save source content if enabled
        if config.get('content.save_source'):
            source_path = output_dir / f"{timestamp}_{safe_title}.source.md"
            source_content = f"""# {context.title}

## 元数据
- 主题: {context.topic}
- 平台: {context.platform}
- 生成时间: {timestamp}
- 字数: {len(context.final_content)}

## 原始Markdown
{context.final_content}
"""
            source_path.write_text(source_content, encoding='utf-8')
            self.logger.info(f"📄 源文件已保存: {source_path}")
        
        # 3. Trigger Autonomous Learning
        self.logger.info("🧠 启动自学习引擎分析结果...")
        try:
            engine = get_quality_engine()
            report = engine.analyze(
                content=context.final_content,
                platform=context.platform,
                title=context.title,
                topic=context.topic
            )
            
            learning_engine = get_learning_engine()
            learning_engine.process_result(
                topic=context.topic,
                platform=context.platform,
                content=context.final_content,
                report=report,
                article_path=str(filepath)
            )
            
            # [V31] 触发自主进化分析
            self.logger.info("🚀 启动自主进化分析...")
            evolution_suggestions = learning_engine.analyze_evolution_trends()
            if evolution_suggestions:
                self.logger.info(f"🧬 发现 {len(evolution_suggestions)} 个进化提议，请运行 `aiwritex evolve` 查看")
            
            # 4. Generate/Update Dashboard
            self.logger.info("🎨 更新 Premium Dashboard...")
            try:
                stats = self.memory.get_recent_articles(limit=10)
                articles = []
                for s in stats:
                    articles.append({
                        'topic': s.topic,
                        'platform': s.platform,
                        'word_count': s.word_count,
                        'quality_score': s.quality_score,
                        'timestamp': s.created_at,
                        'file_path': s.file_path
                    })
                
                dashboard_path = Path('./output/dashboard.html')
                generate_dashboard(articles, dashboard_path)
                self.logger.info(f"📈 Dashboard 已更新: {dashboard_path.absolute()}")
            except Exception as e:
                self.logger.warning(f"⚠️ Dashboard 更新失败: {e}")
                
        except Exception as e:
            self.logger.warning(f"⚠️ 自学习过程出错: {e}")
        
        return context
