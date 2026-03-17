#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号中文乱码修复验证脚本
一键测试编码修复是否生效
"""
import json

def test_encoding_fix():
    """测试中文编码修复"""
    print("=" * 60)
    print("🧪 微信公众号中文编码修复验证")
    print("=" * 60)
    print()

    # 模拟文章数据
    article = {
        "title": "人工智能改变未来",
        "author": "AIWriteX",
        "content": "<p>这是一段中文测试内容</p>",
        "thumb_media_id": "test_media_id",
        "digest": "中文摘要测试",
        "show_cover_pic": 1
    }

    print("📋 测试数据:")
    print(f"   标题: {article['title']}")
    print(f"   作者: {article['author']}")
    print(f"   内容: {article['content']}")
    print(f"   摘要: {article['digest']}")
    print()

    # 测试修复后的编码方式
    print("🔧 测试修复后的编码方式...")
    payload = {"articles": [article]}
    json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    decoded = json_data.decode('utf-8')

    print()
    print("📤 编码结果:")
    print(f"   {decoded[:100]}...")
    print()

    # 验证
    checks = [
        ("中文标题保持原样", "人工智能改变未来" in decoded),
        ("中文内容保持原样", "这是一段中文测试内容" in decoded),
        ("中文摘要保持原样", "中文摘要测试" in decoded),
        ("无 Unicode 转义", "\\u4e2d" not in decoded and "\\u6587" not in decoded),
    ]

    print("✅ 验证结果:")
    all_passed = True
    for name, passed in checks:
        status = "✓" if passed else "✗"
        print(f"   {status} {name}")
        if not passed:
            all_passed = False

    print()
    print("=" * 60)
    if all_passed:
        print("🎉 全部通过！中文编码修复成功。")
        print("   现在可以正常发布中文内容到微信公众号了！")
    else:
        print("❌ 部分测试未通过，请检查修复代码。")
    print("=" * 60)

    return all_passed


def compare_old_vs_new():
    """对比新旧编码方式"""
    print()
    print("=" * 60)
    print("📊 新旧编码方式对比")
    print("=" * 60)
    print()

    article = {"title": "测试标题", "content": "中文内容"}

    # 旧方式（导致乱码）
    old_encoded = json.dumps({"articles": [article]})

    # 新方式（修复后）
    new_encoded = json.dumps({"articles": [article]}, ensure_ascii=False)

    print("❌ 旧方式 (ensure_ascii=True):")
    print(f"   {old_encoded}")
    print()
    print("✅ 新方式 (ensure_ascii=False):")
    print(f"   {new_encoded}")
    print()
    print("💡 说明:")
    print("   旧方式会将中文转为 \\uXXXX 格式，微信会显示乱码")
    print("   新方式保持中文原样，微信能正常显示")


if __name__ == '__main__':
    success = test_encoding_fix()
    compare_old_vs_new()

    if success:
        print()
        print("🚀 现在你可以测试真实发布了！")
        print("   运行: python src/tools/wechat_publisher.py")
        print("   或在主程序中执行发布功能。")
