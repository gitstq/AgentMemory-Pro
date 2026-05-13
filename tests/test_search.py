# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 搜索引擎测试

测试 TF-IDF + BM25 混合搜索引擎的分词、索引和搜索功能。
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentmemory.core.search import SearchEngine, tokenize


class TestTokenize(unittest.TestCase):
    """分词函数测试。"""

    def test_empty_string(self) -> None:
        """测试空字符串。"""
        result = tokenize("")
        self.assertEqual(result, [])

    def test_english_text(self) -> None:
        """测试英文分词。"""
        result = tokenize("Hello World Python")
        self.assertEqual(result, ["hello", "world", "python"])

    def test_chinese_text(self) -> None:
        """测试中文分词。"""
        result = tokenize("你好世界")
        self.assertEqual(result, ["你", "好", "世", "界"])

    def test_mixed_text(self) -> None:
        """测试中英文混合分词。"""
        result = tokenize("Python编程语言")
        self.assertIn("python", result)
        self.assertIn("编", result)
        self.assertIn("程", result)

    def test_punctuation_removal(self) -> None:
        """测试标点符号去除。"""
        result = tokenize("Hello, World! Python.")
        self.assertEqual(result, ["hello", "world", "python"])

    def test_numbers(self) -> None:
        """测试数字处理。"""
        result = tokenize("test123 abc456")
        self.assertEqual(result, ["test123", "abc456"])


class TestSearchEngine(unittest.TestCase):
    """SearchEngine 单元测试。"""

    def setUp(self) -> None:
        """测试前创建搜索引擎。"""
        self.engine = SearchEngine()
        self.memories = [
            {"id": 1, "content": "Python FastAPI web framework", "tags": ["python", "web"]},
            {"id": 2, "content": "JavaScript React frontend", "tags": ["javascript", "frontend"]},
            {"id": 3, "content": "Python Django web application", "tags": ["python", "django"]},
            {"id": 4, "content": "数据库设计 MySQL PostgreSQL", "tags": ["database", "sql"]},
            {"id": 5, "content": "机器学习 TensorFlow 深度学习", "tags": ["ml", "ai"]},
        ]
        self.engine.index_memories(self.memories)

    def test_index_stats(self) -> None:
        """测试索引统计。"""
        stats = self.engine.get_index_stats()
        self.assertEqual(stats["num_docs"], 5)
        self.assertGreater(stats["num_terms"], 0)
        self.assertGreater(stats["avg_doc_length"], 0)

    def test_search_english(self) -> None:
        """测试英文搜索。"""
        results = self.engine.search("Python web", limit=5)
        self.assertGreater(len(results), 0)
        # 包含 Python 和 web 的文档应该排在前面
        top_ids = [r["id"] for r in results]
        self.assertIn(1, top_ids)
        self.assertIn(3, top_ids)

    def test_search_chinese(self) -> None:
        """测试中文搜索。"""
        memories = [
            {"id": 10, "content": "机器学习模型训练", "tags": ["ml"]},
            {"id": 11, "content": "深度学习神经网络", "tags": ["dl"]},
            {"id": 12, "content": "Python编程入门教程", "tags": ["python"]},
        ]
        self.engine.index_memories(memories)

        results = self.engine.search("机器学习", limit=5)
        self.assertGreater(len(results), 0)
        top_ids = [r["id"] for r in results]
        self.assertIn(10, top_ids)

    def test_search_with_importance(self) -> None:
        """测试带重要性加成的搜索。"""
        importance_map = {1: 8.0, 2: 3.0, 3: 5.0, 4: 2.0, 5: 1.0}
        results = self.engine.search("Python", limit=5, importance_map=importance_map)
        self.assertGreater(len(results), 0)
        # 每个结果应该有 score
        for r in results:
            self.assertIn("score", r)
            self.assertGreater(r["score"], 0)

    def test_search_no_results(self) -> None:
        """测试无结果搜索。"""
        results = self.engine.search("xyznonexistent123", limit=5)
        self.assertEqual(len(results), 0)

    def test_search_empty_query(self) -> None:
        """测试空查询。"""
        results = self.engine.search("", limit=5)
        self.assertEqual(len(results), 0)

    def test_search_limit(self) -> None:
        """测试搜索结果数量限制。"""
        results = self.engine.search("Python", limit=2)
        self.assertLessEqual(len(results), 2)

    def test_search_tag_matching(self) -> None:
        """测试标签匹配搜索。"""
        results = self.engine.search("frontend", limit=5)
        self.assertGreater(len(results), 0)
        # 包含 frontend 标签的文档应该被匹配
        top_ids = [r["id"] for r in results]
        self.assertIn(2, top_ids)

    def test_reindex(self) -> None:
        """测试重新索引。"""
        new_memories = [
            {"id": 20, "content": "全新的内容", "tags": ["new"]},
            {"id": 21, "content": "另一条新内容", "tags": ["new"]},
        ]
        self.engine.index_memories(new_memories)

        stats = self.engine.get_index_stats()
        self.assertEqual(stats["num_docs"], 2)

        results = self.engine.search("全新", limit=5)
        self.assertGreater(len(results), 0)


if __name__ == "__main__":
    unittest.main()
