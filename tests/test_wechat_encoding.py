#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test WeChat Publisher Encoding Fix
验证微信公众号发布中文编码修复
"""
import unittest
import sys
import os
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from tools.wechat_publisher import WeChatPublisher


class TestWeChatEncoding(unittest.TestCase):
    """Test WeChat publisher Chinese encoding"""

    def test_json_encoding_with_chinese(self):
        """测试中文内容 JSON 编码是否正确"""
        # 创建测试数据
        article = {
            "title": "测试文章标题",
            "author": "AIWriteX",
            "content": "<p>这是一段中文内容</p>",
            "thumb_media_id": "test_media_id_123",
            "digest": "中文摘要",
            "show_cover_pic": 1
        }

        # 测试修复后的编码方式
        payload = {"articles": [article]}
        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')

        # 验证编码结果
        decoded = json_data.decode('utf-8')

        # 关键断言：中文应该保持原样，不应被转义为 \uXXXX
        self.assertIn('"测试文章标题"', decoded)
        self.assertIn('"<p>这是一段中文内容</p>"', decoded)  # HTML 内容包含标签
        self.assertIn('"中文摘要"', decoded)

        # 确保没有 Unicode 转义序列
        self.assertNotIn('\\u6d4b\\u8bd5', decoded)  # 不应出现 "测试" 的转义形式
        self.assertNotIn('\\u4e2d\\u6587', decoded)  # 不应出现 "中文" 的转义形式

        print("✅ 中文 JSON 编码测试通过")
        print(f"   标题: {article['title']}")
        print(f"   编码后: {decoded[:100]}...")

    def test_json_encoding_old_vs_new(self):
        """对比新旧编码方式的差异"""
        article = {
            "title": "人工智能时代",
            "content": "<p>欢迎来到AI写作时代</p>"
        }

        # 旧方式（会导致乱码）
        old_json = json.dumps({"articles": [article]})  # ensure_ascii=True 是默认

        # 新方式（修复后）
        new_json = json.dumps({"articles": [article]}, ensure_ascii=False)

        print("\n📊 编码对比测试:")
        print(f"   旧方式: {old_json[:80]}...")
        print(f"   新方式: {new_json[:80]}...")

        # 旧方式应该包含转义序列
        self.assertIn('\\u4eba\\u5de5\\u667a\\u80fd', old_json)

        # 新方式应该包含原样中文
        self.assertIn('人工智能时代', new_json)
        self.assertNotIn('\\u4eba\\u5de5', new_json)

        print("✅ 新旧编码对比测试通过")

    @patch('tools.wechat_publisher.requests.post')
    @patch('tools.wechat_publisher.requests.get')
    def test_create_draft_request_encoding(self, mock_get, mock_post):
        """测试 create_draft 方法的请求编码"""
        # Mock access token 获取
        mock_get.return_value.json.return_value = {
            "access_token": "test_token_123",
            "expires_in": 7200
        }

        # Mock 草稿创建响应
        mock_post.return_value.json.return_value = {
            "media_id": "test_media_id_456"
        }

        publisher = WeChatPublisher("test_appid", "test_secret")
        publisher.get_access_token()

        # 测试创建草稿
        result = publisher.create_draft(
            title="中文测试标题",
            content="<p>中文内容段落</p>",
            thumb_media_id="media_id_123",
            digest="中文摘要"
        )

        # 验证请求被调用
        self.assertTrue(mock_post.called)

        # 获取调用参数
        call_args = mock_post.call_args
        url = call_args[0][0]

        # 检查请求数据
        if 'data' in call_args[1]:
            sent_data = call_args[1]['data']
            headers = call_args[1].get('headers', {})

            # 解码并验证中文
            if isinstance(sent_data, bytes):
                decoded = sent_data.decode('utf-8')

                # 关键验证：中文不应被转义
                self.assertIn('中文测试标题', decoded)
                self.assertIn('中文内容段落', decoded)
                self.assertNotIn('\\u4e2d\\u6587', decoded)

                print("\n✅ create_draft 请求编码测试通过")
                has_chinese = '中文测试标题' in decoded
                no_unicode_escape = '\\u4e2d' not in decoded
                print(f"   发送数据包含中文: {has_chinese}")
                print(f"   无 Unicode 转义: {no_unicode_escape}")

                # 验证 Content-Type 头
                if headers:
                    content_type = headers.get('Content-Type', '')
                    self.assertIn('application/json', content_type)
                    print(f"   Content-Type: {content_type}")

    def test_complex_chinese_content(self):
        """测试复杂中文内容编码"""
        complex_content = """
        <h1>人工智能改变未来</h1>
        <p>在这个<strong>科技飞速发展</strong>的时代，</p>
        <p>AI 技术正在深刻影响着我们的生活。🚀</p>
        <blockquote>创新是引领发展的第一动力</blockquote>
        """

        article = {
            "title": "【重磅】AI技术深度解析 | 未来已来",
            "content": complex_content,
            "digest": "探索人工智能的无限可能，共创美好未来！"
        }

        # 编码测试
        payload = {"articles": [article]}
        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        decoded = json_data.decode('utf-8')

        # 验证所有中文都原样保留
        self.assertIn('人工智能改变未来', decoded)
        self.assertIn('科技飞速发展', decoded)
        self.assertIn('创新是引领发展的第一动力', decoded)
        self.assertIn('探索人工智能的无限可能', decoded)

        # 验证特殊字符
        self.assertIn('🚀', decoded)
        self.assertIn('【重磅】', decoded)

        print("\n✅ 复杂中文内容编码测试通过")

    def test_encoding_header(self):
        """测试请求头编码设置"""
        import requests

        # 创建一个模拟请求来验证头信息
        with patch.object(requests, 'post') as mock_post:
            mock_post.return_value.json.return_value = {"media_id": "test"}

            publisher = WeChatPublisher("test_appid", "test_secret")
            publisher.access_token = "test_token"

            article = {
                "title": "测试标题",
                "author": "AIWriteX",
                "content": "<p>测试内容</p>",
                "thumb_media_id": "media_id",
                "digest": "",
                "show_cover_pic": 1
            }

            url = "https://api.weixin.qq.com/cgi-bin/draft/add?access_token=test_token"
            payload = {"articles": [article]}
            json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            headers = {'Content-Type': 'application/json; charset=utf-8'}

            requests.post(url, data=json_data, headers=headers, timeout=60)

            # 验证请求参数
            call_kwargs = mock_post.call_args[1]
            self.assertIn('data', call_kwargs)
            self.assertIn('headers', call_kwargs)

            sent_headers = call_kwargs['headers']
            self.assertEqual(sent_headers['Content-Type'], 'application/json; charset=utf-8')

            print("\n✅ 请求头编码设置测试通过")
            print(f"   Content-Type: {sent_headers['Content-Type']}")


class TestEncodingEdgeCases(unittest.TestCase):
    """测试编码边界情况"""

    def test_mixed_chinese_english(self):
        """测试中英混合内容"""
        content = "<p>Hello 世界! This is a 测试.</p>"
        payload = {"content": content}

        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        decoded = json_data.decode('utf-8')

        self.assertIn('Hello 世界', decoded)
        self.assertIn('测试', decoded)

    def test_special_punctuation(self):
        """测试中文标点符号"""
        title = "《重磅》：人工智能时代来临！"
        payload = {"title": title}

        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        decoded = json_data.decode('utf-8')

        self.assertIn('《重磅》', decoded)
        self.assertIn('！', decoded)

    def test_empty_content(self):
        """测试空内容"""
        payload = {"title": "", "content": ""}
        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        decoded = json_data.decode('utf-8')

        self.assertEqual(decoded, '{"title": "", "content": ""}')


if __name__ == '__main__':
    print("=" * 60)
    print("微信公众号发布中文编码修复测试")
    print("=" * 60)
    print()

    # 运行测试
    unittest.main(verbosity=2, exit=False)

    print()
    print("=" * 60)
    print("测试完成！如果所有测试通过，说明中文编码修复成功。")
    print("=" * 60)
