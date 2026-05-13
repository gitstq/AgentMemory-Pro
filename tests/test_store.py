# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 存储层测试

测试 SQLite 存储层的 CRUD 操作、过滤、分页和导入功能。
"""

import json
import os
import tempfile
import unittest
from datetime import datetime

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentmemory.core.store import MemoryStore


class TestMemoryStore(unittest.TestCase):
    """MemoryStore 单元测试。"""

    def setUp(self) -> None:
        """测试前创建临时数据库。"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test.db")
        self.store = MemoryStore(self.db_path)

    def tearDown(self) -> None:
        """测试后清理临时数据库。"""
        self.store.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        if os.path.exists(self.db_path + "-wal"):
            os.remove(self.db_path + "-wal")
        if os.path.exists(self.db_path + "-shm"):
            os.remove(self.db_path + "-shm")
        os.rmdir(self.temp_dir)

    def test_create_memory(self) -> None:
        """测试创建记忆。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="测试记忆内容",
            category="test",
            tags=["tag1", "tag2"],
        )
        self.assertIsInstance(mem_id, int)
        self.assertGreater(mem_id, 0)

    def test_get_memory(self) -> None:
        """测试获取记忆。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="测试记忆内容",
            category="test",
            tags=["tag1"],
        )
        mem = self.store.get(mem_id)
        self.assertIsNotNone(mem)
        self.assertEqual(mem["agent"], "claude_code")
        self.assertEqual(mem["content"], "测试记忆内容")
        self.assertEqual(mem["category"], "test")
        self.assertEqual(mem["tags"], ["tag1"])
        self.assertEqual(mem["importance"], 5.0)
        self.assertEqual(mem["access_count"], 0)

    def test_get_nonexistent_memory(self) -> None:
        """测试获取不存在的记忆。"""
        mem = self.store.get(99999)
        self.assertIsNone(mem)

    def test_update_memory(self) -> None:
        """测试更新记忆。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="原始内容",
            tags=["old"],
        )
        success = self.store.update(
            memory_id=mem_id,
            content="新内容",
            tags=["new1", "new2"],
            category="updated",
        )
        self.assertTrue(success)

        mem = self.store.get(mem_id)
        self.assertEqual(mem["content"], "新内容")
        self.assertEqual(mem["tags"], ["new1", "new2"])
        self.assertEqual(mem["category"], "updated")

    def test_update_nonexistent_memory(self) -> None:
        """测试更新不存在的记忆。"""
        success = self.store.update(memory_id=99999, content="新内容")
        self.assertFalse(success)

    def test_delete_memory(self) -> None:
        """测试删除记忆。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="待删除内容",
        )
        success = self.store.delete(mem_id)
        self.assertTrue(success)

        mem = self.store.get(mem_id)
        self.assertIsNone(mem)

    def test_delete_nonexistent_memory(self) -> None:
        """测试删除不存在的记忆。"""
        success = self.store.delete(99999)
        self.assertFalse(success)

    def test_list_all(self) -> None:
        """测试列出所有记忆。"""
        for i in range(5):
            self.store.create(
                agent=f"agent_{i % 2}",
                content=f"记忆 {i}",
                category=f"cat_{i % 3}",
            )

        # 列出全部
        all_memories = self.store.list_all()
        self.assertEqual(len(all_memories), 5)

        # 按 agent 过滤
        agent_memories = self.store.list_all(agent="agent_0")
        self.assertEqual(len(agent_memories), 3)

        # 按 category 过滤
        cat_memories = self.store.list_all(category="cat_0")
        self.assertEqual(len(cat_memories), 2)

        # 分页
        page1 = self.store.list_all(limit=2, offset=0)
        page2 = self.store.list_all(limit=2, offset=2)
        self.assertEqual(len(page1), 2)
        self.assertEqual(len(page2), 2)
        # 确保不重复
        page1_ids = {m["id"] for m in page1}
        page2_ids = {m["id"] for m in page2}
        self.assertEqual(len(page1_ids & page2_ids), 0)

    def test_increment_access(self) -> None:
        """测试增加访问计数。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="测试内容",
        )
        self.store.increment_access(mem_id)
        self.store.increment_access(mem_id)

        mem = self.store.get(mem_id)
        self.assertEqual(mem["access_count"], 2)

    def test_update_importance(self) -> None:
        """测试更新重要性。"""
        mem_id = self.store.create(
            agent="claude_code",
            content="测试内容",
        )
        self.store.update_importance(mem_id, 8.5)

        mem = self.store.get(mem_id)
        self.assertAlmostEqual(mem["importance"], 8.5)

    def test_count(self) -> None:
        """测试统计数量。"""
        self.store.create(agent="a1", content="c1")
        self.store.create(agent="a1", content="c2")
        self.store.create(agent="a2", content="c3")

        self.assertEqual(self.store.count(), 3)
        self.assertEqual(self.store.count(agent="a1"), 2)
        self.assertEqual(self.store.count(agent="a2"), 1)

    def test_count_by_agent(self) -> None:
        """测试按 Agent 统计。"""
        self.store.create(agent="claude_code", content="c1")
        self.store.create(agent="claude_code", content="c2")
        self.store.create(agent="cursor", content="c3")

        by_agent = self.store.count_by_agent()
        self.assertEqual(by_agent["claude_code"], 2)
        self.assertEqual(by_agent["cursor"], 1)

    def test_count_by_category(self) -> None:
        """测试按分类统计。"""
        self.store.create(agent="a", content="c1", category="tech")
        self.store.create(agent="a", content="c2", category="tech")
        self.store.create(agent="a", content="c3", category="general")

        by_cat = self.store.count_by_category()
        self.assertEqual(by_cat["tech"], 2)
        self.assertEqual(by_cat["general"], 1)

    def test_search_by_tags(self) -> None:
        """测试按标签搜索。"""
        self.store.create(agent="a", content="c1", tags=["python", "fastapi"])
        self.store.create(agent="a", content="c2", tags=["python", "django"])
        self.store.create(agent="a", content="c3", tags=["java", "spring"])

        results = self.store.search_by_tags(["python"])
        self.assertEqual(len(results), 2)

        results = self.store.search_by_tags(["java"])
        self.assertEqual(len(results), 1)

        results = self.store.search_by_tags(["nonexistent"])
        self.assertEqual(len(results), 0)

    def test_import_memories(self) -> None:
        """测试批量导入记忆。"""
        # 先创建一条
        existing_id = self.store.create(
            agent="a", content="已存在", tags=["old"]
        )

        # 导入数据（包含已存在的 ID 和新数据）
        import_data = [
            {
                "id": existing_id,
                "agent": "a",
                "content": "应该被跳过",
                "category": "general",
                "tags": ["skip"],
                "importance": 5.0,
                "access_count": 0,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            },
            {
                "id": 99999,
                "agent": "a",
                "content": "新导入的记忆",
                "category": "imported",
                "tags": ["new"],
                "importance": 7.0,
                "access_count": 0,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            },
        ]

        imported, skipped = self.store.import_memories(import_data)
        self.assertEqual(imported, 1)
        self.assertEqual(skipped, 1)
        self.assertEqual(self.store.count(), 2)

    def test_get_all_for_search(self) -> None:
        """测试获取所有记忆用于搜索。"""
        self.store.create(agent="a1", content="c1")
        self.store.create(agent="a2", content="c2")

        all_memories = self.store.get_all_for_search()
        self.assertEqual(len(all_memories), 2)

        a1_memories = self.store.get_all_for_search(agent="a1")
        self.assertEqual(len(a1_memories), 1)

    def test_tags_json_parsing(self) -> None:
        """测试 tags JSON 解析。"""
        mem_id = self.store.create(
            agent="a",
            content="c",
            tags=["tag1", "tag2", "tag3"],
        )
        mem = self.store.get(mem_id)
        self.assertIsInstance(mem["tags"], list)
        self.assertEqual(len(mem["tags"]), 3)


if __name__ == "__main__":
    unittest.main()
