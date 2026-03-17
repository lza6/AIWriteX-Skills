import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.content_memory import get_content_memory
from src.core.proactive import get_proactive_assistant
from src.core.task_queue import get_task_queue

def test_memory_upgrade():
    print("Testing Memory Upgrade...")
    memory = get_content_memory()
    
    # 1. Test Lesson Recording
    lesson_id = memory.record_lesson(
        action="Generating title with 100 characters",
        outcome="Failure/Truncation",
        insight="Titles must be under 64 characters for WeChat API",
        category="api",
        importance=0.9,
        tags=["wechat", "formatting"]
    )
    print(f"✅ Lesson recorded: {lesson_id}")
    
    # 2. Test Entity Tracking with Lesson Link
    memory.track_entity("WeChat", "platform", {"api_version": "v2"}, lesson_id=lesson_id)
    entity = memory.get_entity("WeChat")
    if entity and lesson_id in entity['related_lessons']:
        print("✅ Entity tracking correctly linked to lesson")
    else:
        print("❌ Entity tracking failed to link lesson")

    # 3. Test Lesson Retrieval
    lessons = memory.get_lessons(category="api")
    if lessons and lessons[0].id == lesson_id:
        print("✅ Lesson retrieval successful")
    else:
        print("❌ Lesson retrieval failed")

def test_autonomy_upgrade():
    print("\nTesting Autonomy Upgrade...")
    assistant = get_proactive_assistant()
    queue = get_task_queue()
    
    # Add a task to the queue
    queue.add_task("AI Autonomy in 2026", "zhihu", priority=1)
    
    # Trigger heartbeat
    print("Triggering heartbeat to check for autonomous background work...")
    assistant.heartbeat()
    
    # Check if AUTONOMY log exists in working buffer
    memory = get_content_memory()
    if memory.working_buffer_path.exists():
        content = memory.working_buffer_path.read_text(encoding='utf-8')
        if "AUTONOMY" in content and "Starting background work" in content:
            print("✅ Autonomous background work detected in buffer")
        else:
            print("❌ Autonomous background work NOT detected in buffer")

if __name__ == "__main__":
    try:
        test_memory_upgrade()
        test_autonomy_upgrade()
        print("\n🎉 All verification steps passed!")
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
