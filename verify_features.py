import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from core.quality_engine import QualityEngine
from core.reflection_system import ReflectionSystem

def test_verification_loop():
    print("🚀 Starting Manual Verification for CORE-EEAT and Reflexive Loop...")
    
    # 1. Test Quality Engine with CORE-EEAT
    qe = QualityEngine()
    sample_content = """
    <h1>AI 革命与医疗的未来</h1>
    <p>人工智能正在改变医疗行业。通过深度学习，我们可以预测疾病。</p>
    <p>然而，这种技术也带来了隐私挑战。</p>
    """
    
    print("\n[V1] Testing CORE-EEAT Analysis...")
    report = qe.analyze(sample_content, "AI Healthcare")
    print(f"Overall Score: {report.overall_score}")
    print("Dimension Scores:")
    for d, s in report.dimension_scores.items():
        print(f"  - {d}: {s}")
    
    # 2. Test Reflexive Loop suggest prompts
    print("\n[V2] Testing Prompt Evolution Logic...")
    rs = ReflectionSystem(Path.cwd())
    # Convert report to dict if needed by evolve_prompts_from_quality
    from dataclasses import asdict
    report_dict = asdict(report)
    suggestions = rs.evolve_prompts_from_quality(report_dict)
    
    print(f"Generated {len(suggestions)} evolution suggestions.")
    for entry in suggestions:
        print(f"  - Trigger: {entry.trigger}")
        print(f"  - Action: {entry.action}")

    # 3. Apply a suggestion
    if suggestions:
        print("\n[V3] Applying Reflection...")
        rs.apply_reflection(suggestions[0].id)
        print("  ✅ Reflection applied and logged for patching.")

if __name__ == "__main__":
    test_verification_loop()
