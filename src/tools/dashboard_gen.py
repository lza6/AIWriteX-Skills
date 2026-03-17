#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIWriteX V32.0 Premium Dashboard Generator
Implements high-end Glassmorphism UI with Chart.js integration.
"""

import json
from pathlib import Path
from datetime import datetime
import os

DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AIWriteX Premium | Analytics Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary: #d97758;
            --accent: #fbbf24;
            --bg-dark: #0f172a;
            --glass-bg: rgba(255, 255, 255, 0.03);
            --glass-border: rgba(255, 255, 255, 0.1);
            --text-main: #f8fafc;
            --text-dim: #94a3b8;
        }}

        * {{ box-sizing: border-box; }}

        body {{
            font-family: 'Inter', sans-serif;
            background: radial-gradient(circle at 0% 0%, #1e293b 0%, #0f172a 100%);
            color: var(--text-main);
            margin: 0;
            padding: 40px;
            min-height: 100vh;
            line-height: 1.6;
        }}

        .sidebar-bg {{
            position: fixed;
            top: -100px;
            right: -100px;
            width: 500px;
            height: 500px;
            background: radial-gradient(circle, rgba(217,119,88,0.1) 0%, transparent 70%);
            z-index: -1;
        }}

        .container {{ max-width: 1400px; margin: 0 auto; }}

        header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            margin-bottom: 50px;
            border-bottom: 1px solid var(--glass-border);
            padding-bottom: 20px;
        }}

        .logo-area h1 {{
            font-size: 2.8rem;
            font-weight: 700;
            letter-spacing: -1px;
            margin: 0;
            background: linear-gradient(135deg, #fff 0%, var(--primary) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .logo-area p {{ color: var(--text-dim); margin: 5px 0 0; font-size: 1.1rem; }}

        .stats-row {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 25px;
            margin-bottom: 40px;
        }}

        .glass-card {{
            background: var(--glass-bg);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--glass-border);
            border-radius: 24px;
            padding: 30px;
            transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        }}

        .glass-card:hover {{ transform: translateY(-8px); border-color: rgba(255, 255, 255, 0.2); }}

        .stat-val {{ font-size: 2.5rem; font-weight: 700; margin: 10px 0; color: #fff; }}
        .stat-label {{ color: var(--text-dim); font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; }}

        .main-grid {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
        }}

        .chart-container {{ height: 350px; width: 100%; }}

        .article-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0 12px;
            margin-top: -12px;
        }}

        .article-table th {{
            text-align: left;
            padding: 15px 25px;
            color: var(--text-dim);
            font-weight: 500;
            font-size: 0.85rem;
        }}

        .article-table tr {{
            background: rgba(255, 255, 255, 0.02);
            transition: background 0.2s;
        }}

        .article-table tr:hover {{ background: rgba(255, 255, 255, 0.05); }}

        .article-table td {{
            padding: 18px 25px;
            border-top: 1px solid var(--glass-border);
            border-bottom: 1px solid var(--glass-border);
        }}

        .article-table td:first-child {{ border-left: 1px solid var(--glass-border); border-top-left-radius: 16px; border-bottom-left-radius: 16px; }}
        .article-table td:last-child {{ border-right: 1px solid var(--glass-border); border-top-right-radius: 16px; border-bottom-right-radius: 16px; }}

        .badge {{
            display: inline-flex;
            align-items: center;
            padding: 4px 12px;
            border-radius: 8px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }}

        .badge-wechat {{ background: rgba(7, 193, 96, 0.1); color: #07c160; border: 1px solid rgba(7, 193, 96, 0.2); }}
        .badge-xhs {{ background: rgba(255, 36, 66, 0.1); color: #ff2442; border: 1px solid rgba(255, 36, 66, 0.2); }}
        .badge-zhihu {{ background: rgba(0, 102, 255, 0.1); color: #0066ff; border: 1px solid rgba(0, 102, 255, 0.2); }}
        
        .score-indicator {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.8rem;
            font-weight: 700;
            background: conic-gradient(var(--primary) calc({score_deg}deg), transparent 0);
        }}

        .action-btn {{
            background: rgba(217, 119, 88, 0.1);
            color: var(--primary);
            border: 1px solid rgba(217, 119, 88, 0.3);
            padding: 8px 16px;
            border-radius: 10px;
            font-size: 0.85rem;
            transition: all 0.2s;
            cursor: pointer;
            text-decoration: none;
        }}

        .action-btn:hover {{ background: var(--primary); color: #fff; }}

        .quick-action-panel {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 15px;
        }}

        .action-item {{
            display: flex;
            align-items: center;
            padding: 15px;
            background: rgba(255,255,255,0.02);
            border-radius: 12px;
            cursor: pointer;
            transition: 0.2s;
        }}

        .action-item:hover {{ background: rgba(255,255,255,0.05); }}

        .action-icon {{
            width: 40px;
            height: 40px;
            background: rgba(217, 119, 88, 0.1);
            border-radius: 10px;
            margin-right: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--primary);
        }}
    </style>
</head>
<body>
    <div class="sidebar-bg"></div>
    <div class="container">
        <header>
            <div class="logo-area">
                <h1>AIWriteX Pro</h1>
                <p>System Ver 32.0 | Advanced Multi-Stage Workflow</p>
            </div>
            <div style="text-align: right;">
                <p style="margin:0; font-weight: 600;">{last_update}</p>
                <p style="margin:2px 0 0; color: var(--text-dim); font-size: 0.8rem;">AUTONOMOUS AGENT ACTIVE</p>
            </div>
        </header>

        <div class="stats-row">
            <div class="glass-card">
                <div class="stat-label">Total Volume</div>
                <div class="stat-val">{total_articles}</div>
                <div style="color: #07c160; font-size: 0.8rem;">↑ 12% vs last week</div>
            </div>
            <div class="glass-card">
                <div class="stat-label">Avg Quality</div>
                <div class="stat-val">{avg_score}%</div>
                <div style="color: {score_color}; font-size: 0.8rem;">{score_desc}</div>
            </div>
            <div class="glass-card">
                <div class="stat-label">Atomic Words</div>
                <div class="stat-val">{total_words}</div>
                <div style="color: var(--text-dim); font-size: 0.8rem;">Generated Context</div>
            </div>
            <div class="glass-card">
                <div class="stat-label">Platforms</div>
                <div class="stat-val">03</div>
                <div style="color: var(--text-dim); font-size: 0.8rem;">Integrated Adapters</div>
            </div>
        </div>

        <div class="main-grid">
            <div class="glass-card">
                <h3 style="margin-top:0;">Performance Tracking</h3>
                <div class="chart-container">
                    <canvas id="performanceChart"></canvas>
                </div>
            </div>
            <div class="glass-card">
                <h3 style="margin-top:0;">Quick Actions</h3>
                <div class="quick-action-panel">
                    <div class="action-item">
                        <div class="action-icon">📝</div>
                        <div>
                            <div style="font-weight: 600;">New Article</div>
                            <div style="font-size:0.8rem; color:var(--text-dim);">Start a 7-stage workflow</div>
                        </div>
                    </div>
                    <div class="action-item" onclick="location.reload()">
                        <div class="action-icon">🔄</div>
                        <div>
                            <div style="font-weight: 600;">Re-Sync Data</div>
                            <div style="font-size:0.8rem; color:var(--text-dim);">Pull latest from memory</div>
                        </div>
                    </div>
                    <div class="action-item">
                        <div class="action-icon">🛡️</div>
                        <div>
                            <div style="font-weight: 600;">Audit Core</div>
                            <div style="font-size:0.8rem; color:var(--text-dim);">Run EEAT heuristic check</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div style="margin-top: 40px;">
            <h3 style="margin-bottom: 25px;">Recent Productions</h3>
            <table class="article-table">
                <thead>
                    <tr>
                        <th>TOPIC & TIMELINE</th>
                        <th>PLATFORM</th>
                        <th>VOLUME</th>
                        <th>SCORE</th>
                        <th>ACTIONS</th>
                    </tr>
                </thead>
                <tbody>
                    {rows}
                </tbody>
            </table>
        </div>
    </div>

    <script>
        const ctx = document.getElementById('performanceChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {chart_labels},
                datasets: [{{
                    label: 'Quality Score Trend',
                    data: {chart_data},
                    borderColor: '#d97758',
                    backgroundColor: 'rgba(217, 119, 88, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#fff',
                    pointRadius: 4
                }}]
            }},
            options: {{
                responsive: True,
                maintainAspectRatio: False,
                plugins: {{
                    legend: {{ display: False }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: False,
                        min: 50,
                        max: 100,
                        grid: {{ color: 'rgba(255,255,255,0.05)' }},
                        ticks: {{ color: '#94a3b8' }}
                    }},
                    x: {{
                        grid: {{ display: False }},
                        ticks: {{ color: '#94a3b8' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

def generate_dashboard(articles: list, output_path: Path):
    """Generate the premium HTML dashboard"""
    rows = ""
    total_score = 0
    total_words = 0
    
    # Sort articles by date for the chart
    sorted_articles = sorted(articles, key=lambda x: str(x.get('created_at', x.get('timestamp', ''))))
    
    chart_labels = []
    chart_data = []
    
    for art in articles:
        def get_val(obj, key, default=None):
            if hasattr(obj, 'get'):
                return obj.get(key, default)
            return getattr(obj, key, default)

        score = get_val(art, 'quality_score', 0)
        if score <= 1: score *= 100
        total_score += score
        
        word_count = get_val(art, 'word_count', 0)
        total_words += word_count
        
        platform = get_val(art, 'platform', 'wechat')
        badge_class = f"badge-{platform}"
        
        timestamp = str(get_val(art, 'timestamp', get_val(art, 'created_at', '')))[:16].replace('T', ' ')
        
        rows += f"""
        <tr>
            <td>
                <div style="font-weight: 600;">{get_val(art, 'topic', 'Untitled')}</div>
                <div style="font-size: 0.75rem; color: var(--text-dim); margin-top: 4px;">{timestamp}</div>
            </td>
            <td><span class="badge {badge_class}">{platform}</span></td>
            <td>{word_count:,} words</td>
            <td>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <div style="font-weight: 700;">{int(score)}%</div>
                    <div style="width: 60px; height: 6px; background: rgba(255,255,255,0.1); border-radius: 3px;">
                        <div style="width: {int(score)}%; height: 100%; background: var(--primary); border-radius: 3px;"></div>
                    </div>
                </div>
            </td>
            <td>
                <a href="file:///{get_val(art, 'file_path', '')}" class="action-btn">Open Draft</a>
            </td>
        </tr>
        """
        
    # Prepare chart data (last 7 articles or all if less)
    for art in sorted_articles[-10:]:
        s = get_val(art, 'quality_score', 0)
        if s <= 1: s *= 100
        chart_data.append(int(s))
        chart_labels.append(get_val(art, 'topic', 'Untitled')[:10] + '...')

    avg_score = int(total_score / len(articles)) if articles else 0
    score_desc = "Above Industry Standard" if avg_score > 80 else "Optimizing Progress"
    score_color = "#07c160" if avg_score > 80 else "#fbbf24"
    
    html = DASHBOARD_TEMPLATE.format(
        last_update=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        total_articles=len(articles),
        avg_score=avg_score,
        total_words=f"{total_words:,}",
        score_desc=score_desc,
        score_color=score_color,
        rows=rows,
        chart_labels=json.dumps(chart_labels),
        chart_data=json.dumps(chart_data)
    )
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding='utf-8')
    return output_path

if __name__ == "__main__":
    # Test execution
    test_articles = [
        {'topic': 'Next-Gen AI Writing Patterns', 'platform': 'wechat', 'word_count': 1240, 'quality_score': 0.82, 'created_at': '2026-03-10'},
        {'topic': 'Prompt Engineering for Professionals', 'platform': 'zhihu', 'word_count': 2100, 'quality_score': 0.94, 'created_at': '2026-03-12'},
        {'topic': 'XHS Viral Content Strategy', 'platform': 'xiaohongshu', 'word_count': 560, 'quality_score': 0.89, 'created_at': '2026-03-14'},
        {'topic': 'Evolution of Autonomous Agents', 'platform': 'wechat', 'word_count': 1800, 'quality_score': 0.91, 'created_at': '2026-03-15'}
    ]
    generate_dashboard(test_articles, Path("output/dashboard.html"))
