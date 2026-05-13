# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 记忆引擎测试

测试 MemoryEngine 核心功能，包括增删改查、搜索、统计和导入导出。
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentmemory.core.memory import MemoryEngine


class TestMemoryEngine(unittest.TestCase):
    """MemoryEngine 单元测试。"""

    def setUp(self) -> None:
        """测试前创建临时数据库和引擎。"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_engine.db")
        self.engine = MemoryEngine(self.db_path)

    def tearDown(self) -> None:
        """测试后清理。"""
        self.engine.close()
        # 清理临时目录中的所有文件
        for filename in os.listdir(self.temp_dir):
            filepath = os.path.join(self.temp_dir, filename)
            if os.path.isfile(filepath):
                os.remove(filepath)
        os.rmdir(self.temp_dir)

    def test_add_memory(self) -> None:
        """测试添加记忆。"""
        mem_id = self.engine.add_memory(
            agent="claude_code",
            content="项目使用 FastAPI 框架",
            category="tech",
            tags=["python", "fastapi"],
        )
        self.assertIsInstance(mem_id, int)
        self.assertGreater(mem_id, 0)

    def test_get_memory(self) -> None:
        """测试获取记忆。"""
        mem_id = self.engine.add_memory(
            agent="claude_code",
            content="测试内容",
            tags=["test"],
        )
        mem = self.engine.get_memory(mem_id)
        self.assertIsNotNone(mem)
        self.assertEqual(mem["content"], "测试内容")
        self.assertEqual(mem["tags"], ["test"])
        # 获取后访问计数应增加
        self.assertGreaterEqual(mem["access_count"], 1)

    def test_get_nonexistent_memory(self) -> None:
        """测试获取不存在的记忆。"""
        mem = self.engine.get_memory(99999)
        self.assertIsNone(mem)

    def test_search_memories(self) -> None:
        """测试搜索记忆。"""
        self.engine.add_memory(
            agent="claude_code",
            content="Python FastAPI web framework",
            tags=["python", "web"],
        )
        self.engine.add_memory(
            agent="claude_code",
            content="JavaScript React frontend",
            tags=["javascript", "frontend"],
        )
        self.engine.add_memory(
            agent="claude_code",
            content="Python Django web application",
            tags=["python", "django"],
        )

        results = self.engine.search_memories("Python web", limit=5)
        self.assertGreater(len(results), 0)
        # 验证结果格式
        for r in results:
            self.assertIn("id", r)
            self.assertIn("content", r)
            self.assertIn("score", r)

    def test_search_by_agent(self) -> None:
        """测试按 Agent 搜索。"""
        self.engine.add_memory(
            agent="claude_code",
            content="Claude 的记忆",
            tags=["claude"],
        )
        self.engine.add_memory(
            agent="cursor",
            content="Cursor 的记忆",
            tags=["cursor"],
        )

        claude_results = self.engine.search_memories("记忆", agent="claude_code")
        self.assertGreater(len(claude_results), 0)

        cursor_results = self.engine.search_memories("记忆", agent="cursor")
        self.assertGreater(len(cursor_results), 0)

    def test_delete_memory(self) -> None:
        """测试删除记忆。"""
        mem_id = self.engine.add_memory(
            agent="claude_code",
            content="待删除",
        )
        success = self.engine.delete_memory(mem_id)
        self.assertTrue(success)

        mem = self.engine.get_memory(mem_id)
        self.assertIsNone(mem)

    def test_delete_nonexistent_memory(self) -> None:
        """测试删除不存在的记忆。"""
        success = self.engine.delete_memory(99999)
        self.assertFalse(success)

    def test_update_memory(self) -> None:
        """测试更新记忆。"""
        mem_id = self.engine.add_memory(
            agent="claude_code",
            content="原始内容",
            tags=["old"],
        )
        success = self.engine.update_memory(
            memory_id=mem_id,
            content="更新后的内容",
            tags=["new1", "new2"],
        )
        self.assertTrue(success)

        mem = self.engine.get_memory(mem_id)
        self.assertEqual(mem["content"], "更新后的内容")
        self.assertEqual(mem["tags"], ["new1", "new2"])

    def test_update_nonexistent_memory(self) -> None:
        """测试更新不存在的记忆。"""
        success = self.engine.update_memory(memory_id=99999, content="新内容")
        self.assertFalse(success)

    def test_list_memories(self) -> None:
        """测试列出记忆。"""
        for i in range(5):
            self.engine.add_memory(
                agent=f"agent_{i % 2}",
                content=f"记忆 {i}",
                category=f"cat_{i % 3}",
            )

        all_memories = self.engine.list_memories()
        self.assertEqual(len(all_memories), 5)

        filtered = self.engine.list_memories(agent="agent_0")
        self.assertEqual(len(filtered), 3)

        cat_filtered = self.engine.list_memories(category="cat_0")
        self.assertEqual(len(cat_filtered), 2)

    def test_list_memories_pagination(self) -> None:
        """测试分页列出记忆。"""
        for i in range(10):
            self.engine.add_memory(agent="a", content=f"记忆 {i}")

        page1 = self.engine.list_memories(limit=3, offset=0)
        page2 = self.engine.list_memories(limit=3, offset=3)
        self.assertEqual(len(page1), 3)
        self.assertEqual(len(page2), 3)

        page1_ids = {m["id"] for m in page1}
        page2_ids = {m["id"] for m in page2}
        self.assertEqual(len(page1_ids & page2_ids), 0)

    def test_get_stats(self) -> None:
        """测试获取统计信息。"""
        self.engine.add_memory(agent="claude_code", content="c1", category="tech")
        self.engine.add_memory(agent="claude_code", content="c2", category="tech")
        self.engine.add_memory(agent="cursor", content="c3", category="general")

        stats = self.engine.get_stats()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["by_agent"]["claude_code"], 2)
        self.assertEqual(stats["by_agent"]["cursor"], 1)
        self.assertEqual(stats["by_category"]["tech"], 2)
        self.assertEqual(stats["by_category"]["general"], 1)

    def test_export_memories(self) -> None:
        """测试导出记忆。"""
        self.engine.add_memory(
            agent="claude_code",
            content="导出测试",
            tags=["export"],
        )

        json_str = self.engine.export_memories()
        data = json.loads(json_str)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["content"], "导出测试")

    def test_export_to_file(self) -> None:
        """测试导出记忆到文件。"""
        self.engine.add_memory(agent="a", content="文件导出测试")

        output_path = os.path.join(self.temp_dir, "export.json")
        self.engine.export_memories(output_path=output_path)

        self.assertTrue(os.path.exists(output_path))
        with open(output_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(len(data), 1)

    def test_import_memories(self) -> None:
        """测试导入记忆。"""
        # 创建导入文件
        import_data = [
            {
                "id": 100,
                "agent": "claude_code",
                "content": "导入的记忆",
                "category": "imported",
                "tags": ["import"],
                "importance": 7.0,
                "access_count": 0,
                "created_at": "2025-01-01T00:00:00",
                "updated_at": "2025-01-01T00:00:00",
            },
        ]
        import_path = os.path.join(self.temp_dir, "import.json")
        with open(import_path, "w", encoding="utf-8") as f:
            json.dump(import_data, f, ensure_ascii=False)

        imported, skipped = self.engine.import_memories(import_path)
        self.assertEqual(imported, 1)
        self.assertEqual(skipped, 0)

        # 验证导入的数据
        memories = self.engine.list_memories()
        self.assertEqual(len(memories), 1)

    def test_import_duplicate_skip(self) -> None:
        """测试导入时跳过重复。"""
        mem_id = self.engine.add_memory(
            agent="a", content="已存在"
        )

        import_data = [
            {
                "id": mem_id,
                "agent": "a",
                "content": "应该被跳过",
                "category": "general",
                "tags": [],
                "importance": 5.0,
                "access_count": 0,
                "created_at": "2025-01-01T00:00:00",
                "updated_at": "2025-01-01T00:00:00",
            },
            {
                "id": 999,
                "agent": "a",
                "content": "新记忆",
                "category": "general",
                "tags": [],
                "importance": 5.0,
                "access_count": 0,
                "created_at": "2025-01-01T00:00:00",
                "updated_at": "2025-01-01T00:00:00",
            },
        ]
        import_path = os.path.join(self.temp_dir, "import.json")
        with open(import_path, "w", encoding="utf-8") as f:
            json.dump(import_data, f, ensure_ascii=False)

        imported, skipped = self.engine.import_memories(import_path)
        self.assertEqual(imported, 1)
        self.assertEqual(skipped, 1)

    def test_inject_memories(self) -> None:
        """测试注入记忆。"""
        for i in range(5):
            self.engine.add_memory(
                agent="claude_code",
                content=f"记忆 {i}",
                importance=5.0 + i,
            )

        injected = self.engine.inject_memories(agent_name="claude_code", limit=3)
        self.assertEqual(len(injected), 3)
        # 应该按重要性降序排列
        importances = [m["importance"] for m in injected]
        self.assertEqual(importances, sorted(importances, reverse=True))

    def test_empty_search(self) -> None:
        """测试空数据库搜索。"""
        results = self.engine.search_memories("test")
        self.assertEqual(len(results), 0)

    def test_chinese_content(self) -> None:
        """测试中文内容。"""
        self.engine.add_memory(
            agent="claude_code",
            content="项目使用 FastAPI 框架进行开发",
            tags=["python", "fastapi"],
            category="技术",
        )
        mem = self.engine.get_memory(1)
        self.assertIsNotNone(mem)
        self.assertEqual(mem["category"], "技术")

        results = self.engine.search_memories("FastAPI")
        self.assertGreater(len(results), 0)


if __name__ == "__main__":
    unittest.main()
