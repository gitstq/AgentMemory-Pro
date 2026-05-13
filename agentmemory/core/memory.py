# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 记忆核心引擎

提供统一的记忆管理接口，整合存储、搜索、衰减和导入导出功能。
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from .decay import DecayEngine
from .exporter import MemoryExporter
from .search import SearchEngine
from .store import MemoryStore


class MemoryEngine:
    """记忆引擎核心类，提供统一的记忆管理接口。

    整合存储层、搜索引擎、衰减算法和导入导出功能，
    为上层 CLI 和 Agent 适配器提供简洁的 API。
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        """初始化记忆引擎。

        Args:
            db_path: 数据库文件路径。如果为 None，使用默认路径。
        """
        self.store = MemoryStore(db_path)
        self.search_engine = SearchEngine()
        self.decay_engine = DecayEngine()
        self.exporter = MemoryExporter(self.store)
        # 标记索引是否需要重建
        self._index_dirty = True

    def add_memory(
        self,
        agent: str,
        content: str,
        category: str = "general",
        tags: Optional[List[str]] = None,
        importance: float = 5.0,
    ) -> int:
        """添加一条新记忆。

        Args:
            agent: Agent 名称。
            content: 记忆内容。
            category: 记忆分类。
            tags: 标签列表。
            importance: 初始重要性分数。

        Returns:
            新创建记忆的 ID。
        """
        memory_id = self.store.create(
            agent=agent,
            content=content,
            category=category,
            tags=tags,
            importance=importance,
        )
        self._index_dirty = True
        return memory_id

    def get_memory(self, memory_id: int) -> Optional[Dict[str, Any]]:
        """根据 ID 获取一条记忆。

        获取时会增加该记忆的访问计数。

        Args:
            memory_id: 记忆 ID。

        Returns:
            记忆字典，如果不存在则返回 None。
        """
        memory = self.store.get(memory_id)
        if memory is not None:
            # 增加访问计数
            self.store.increment_access(memory_id)
            memory["access_count"] += 1
            # 应用访问加成
            current_importance = memory["importance"]
            boosted = self.decay_engine.apply_access_boost(current_importance)
            if boosted != current_importance:
                self.store.update_importance(memory_id, boosted)
                memory["importance"] = boosted
        return memory

    def search_memories(
        self,
        query: str,
        agent: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """搜索记忆。

        使用 TF-IDF + BM25 混合评分进行语义搜索，
        结合重要性衰减分数进行排序。

        Args:
            query: 搜索查询文本。
            agent: 按 Agent 过滤。
            limit: 返回结果数量限制。

        Returns:
            搜索结果列表，每个结果包含 id、content、score 等字段。
        """
        # 获取所有记忆（可选按 agent 过滤）
        memories = self.store.get_all_for_search(agent=agent)

        if not memories:
            return []

        # 应用衰减计算重要性
        decayed_memories = self.decay_engine.decay_all(memories)

        # 构建重要性映射
        importance_map = {
            mem["id"]: mem["importance"] for mem in decayed_memories
        }

        # 重建搜索索引
        self.search_engine.index_memories(decayed_memories)

        # 执行搜索
        results = self.search_engine.search(
            query=query,
            limit=limit,
            importance_map=importance_map,
        )

        # 增加搜索结果中记忆的访问计数
        for result in results:
            self.store.increment_access(result["id"])

        return results

    def delete_memory(self, memory_id: int) -> bool:
        """删除一条记忆。

        Args:
            memory_id: 记忆 ID。

        Returns:
            是否删除成功。
        """
        result = self.store.delete(memory_id)
        if result:
            self._index_dirty = True
        return result

    def update_memory(
        self,
        memory_id: int,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None,
    ) -> bool:
        """更新一条记忆。

        Args:
            memory_id: 记忆 ID。
            content: 新内容。
            tags: 新标签列表。
            category: 新分类。

        Returns:
            是否更新成功。
        """
        result = self.store.update(
            memory_id=memory_id,
            content=content,
            tags=tags,
            category=category,
        )
        if result:
            self._index_dirty = True
        return result

    def list_memories(
        self,
        agent: Optional[str] = None,
        category: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """列出记忆，支持过滤和分页。

        Args:
            agent: 按 Agent 过滤。
            category: 按分类过滤。
            limit: 返回数量限制。
            offset: 偏移量。

        Returns:
            记忆字典列表。
        """
        return self.store.list_all(
            agent=agent,
            category=category,
            limit=limit,
            offset=offset,
        )

    def get_stats(self) -> Dict[str, Any]:
        """获取记忆统计信息。

        Returns:
            包含总数、按 Agent 统计、按分类统计等信息的字典。
        """
        total = self.store.count()
        by_agent = self.store.count_by_agent()
        by_category = self.store.count_by_category()
        recent = self.store.get_recent(days=7)

        return {
            "total": total,
            "by_agent": by_agent,
            "by_category": by_category,
            "recent_count": len(recent),
            "index_stats": self.search_engine.get_index_stats(),
        }

    def export_memories(
        self,
        output_path: Optional[str] = None,
        agent: Optional[str] = None,
    ) -> str:
        """导出记忆为 JSON 格式。

        Args:
            output_path: 输出文件路径。
            agent: 按 Agent 过滤。

        Returns:
            JSON 字符串。
        """
        return self.exporter.export(output_path=output_path, agent=agent)

    def import_memories(self, file_path: str) -> tuple:
        """从 JSON 文件导入记忆。

        Args:
            file_path: JSON 文件路径。

        Returns:
            (成功导入数, 跳过数) 元组。
        """
        result = self.exporter.import_from_file(file_path)
        self._index_dirty = True
        return result

    def inject_memories(
        self,
        agent_name: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """获取用于注入到 Agent 的记忆列表。

        返回指定 Agent 的重要性最高的记忆。

        Args:
            agent_name: Agent 名称。
            limit: 返回数量限制。

        Returns:
            记忆字典列表，按重要性降序排列。
        """
        memories = self.store.get_all_for_search(agent=agent_name)
        if not memories:
            return []

        # 应用衰减
        decayed = self.decay_engine.decay_all(memories)

        # 按重要性排序
        decayed.sort(key=lambda x: x["importance"], reverse=True)

        return decayed[:limit]

    def close(self) -> None:
        """关闭记忆引擎，释放资源。"""
        self.store.close()
