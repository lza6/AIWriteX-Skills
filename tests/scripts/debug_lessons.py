import sys
sys.path.insert(0, 'C:\\Users\\Administrator.DESKTOP-EGNE9ND\\Desktop\\skills开发\\aiwritex\\src')
from core.memory_system import MemoryManager
from pathlib import Path
import tempfile
import json
import sqlite3
import shutil

tmpdir = tempfile.mkdtemp()
try:
    mm = MemoryManager(Path(tmpdir))
    
    # 记录教训
    mm.record_lesson('发布长标题文章', '失败', '微信API限制64字节')
    print('✓ 记录教训完成')
    
    # 直接查询数据库
    db_path = Path(tmpdir) / '.aiwritex' / 'memory.db'
    conn = sqlite3.connect(str(db_path))
    cursor = conn.execute("SELECT content, context FROM memories WHERE category='lesson'")
    for row in cursor.fetchall():
        print(f'内容: {row[0][:50]}...')
        print(f'Context: {row[1]}')
        ctx = json.loads(row[1])
        print(f'Outcome: {ctx.get("outcome")}')
    conn.close()
    
    # 测试LIKE查询
    conn = sqlite3.connect(str(db_path))
    like_pattern = '%"outcome": "失败"%'
    print(f'\nLIKE模式: {like_pattern}')
    cursor = conn.execute("SELECT COUNT(*) FROM memories WHERE category='lesson' AND context LIKE ?", (like_pattern,))
    count = cursor.fetchone()[0]
    print(f'匹配结果: {count} 条')
    conn.close()
    
finally:
    try:
        shutil.rmtree(tmpdir, ignore_errors=True)
    except:
        pass
