# -*- coding: utf-8 -*-
"""
AgentMemory-Pro SQLite 存储层

负责记忆数据的持久化存储，使用 SQLite 数据库，启用 WAL 模式以提升并发性能。
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


class MemoryStore:
    """SQLite 存储层，提供记忆数据的 CRUD 操作。

    使用 WAL 模式以支持更好的并发读写性能。
    表结构包含：id, agent, category, content, tags, importance,
    access_count, created_at, updated_at。
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        """初始化存储层。

        Args:
            db_path: 数据库文件路径。如果为 None，使用默认路径。
        """
        if db_path is None:
            from ..utils.helpers import get_default_db_path
            db_path = get_default_db_path()

        # 确保数据库目录存在
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        self.db_path = db_path
        self._conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        """获取数据库连接（惰性创建）。

        Returns:
            SQLite 数据库连接对象。
        """
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            # 启用 WAL 模式
            self._conn.execute("PRAGMA journal_mode=WAL")
            # 启用外键约束
            self._conn.execute("PRAGMA foreign_keys=ON")
        return self._conn

    def _init_db(self) -> None:
        """初始化数据库表结构。

        创建 memories 表，如果不存在的话。
        """
        conn = self._get_conn()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent TEXT NOT NULL DEFAULT 'default',
                category TEXT NOT NULL DEFAULT 'general',
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '[]',
                importance REAL NOT NULL DEFAULT 5.0,
                access_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        # 创建索引以加速查询
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_agent
            ON memories(agent)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_category
            ON memories(category)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_importance
            ON memories(importance DESC)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_created_at
            ON memories(created_at DESC)
        """)
        conn.commit()

    def create(
        self,
        agent: str,
        content: str,
        category: str = "general",
        tags: Optional[List[str]] = None,
        importance: float = 5.0,
    ) -> int:
        """创建一条新记忆。

        Args:
            agent: Agent 名称。
            content: 记忆内容。
            category: 记忆分类。
            tags: 标签列表。
            importance: 初始重要性分数。

        Returns:
            新创建记忆的 ID。
        """
        conn = self._get_conn()
        now = datetime.now().isoformat()
        tags_json = json.dumps(tags or [], ensure_ascii=False)

        cursor = conn.execute(
            """
            INSERT INTO memories (agent, category, content, tags, importance, access_count, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (agent, category, content, tags_json, importance, now, now),
        )
        conn.commit()
        return cursor.lastrowid  # type: ignore[return-value]

    def get(self, memory_id: int) -> Optional[Dict[str, Any]]:
        """根据 ID 获取一条记忆。

        Args:
            memory_id: 记忆 ID。

        Returns:
            记忆字典，如果不存在则返回 None。
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT * FROM memories WHERE id = ?",
            (memory_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_dict(row)

    def update(
        self,
        memory_id: int,
        content: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        importance: Optional[float] = None,
    ) -> bool:
        """更新一条记忆。

        Args:
            memory_id: 记忆 ID。
            content: 新内容，如果为 None 则不更新。
            category: 新分类，如果为 None 则不更新。
            tags: 新标签列表，如果为 None 则不更新。
            importance: 新重要性分数，如果为 None 则不更新。

        Returns:
            是否更新成功。
        """
        conn = self._get_conn()
        # 先获取现有记录
        existing = self.get(memory_id)
        if existing is None:
            return False

        new_content = content if content is not None else existing["content"]
        new_category = category if category is not None else existing["category"]
        new_tags = tags if tags is not None else existing["tags"]
        new_importance = importance if importance is not None else existing["importance"]
        now = datetime.now().isoformat()
        tags_json = json.dumps(new_tags, ensure_ascii=False) if isinstance(new_tags, list) else new_tags

        conn.execute(
            """
            UPDATE memories
            SET content = ?, category = ?, tags = ?, importance = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_content, new_category, tags_json, new_importance, now, memory_id),
        )
        conn.commit()
        return True

    def delete(self, memory_id: int) -> bool:
        """删除一条记忆。

        Args:
            memory_id: 记忆 ID。

        Returns:
            是否删除成功。
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,),
        )
        conn.commit()
        return cursor.rowcount > 0

    def increment_access(self, memory_id: int) -> bool:
        """增加记忆的访问计数。

        Args:
            memory_id: 记忆 ID。

        Returns:
            是否操作成功。
        """
        conn = self._get_conn()
        now = datetime.now().isoformat()
        cursor = conn.execute(
            """
            UPDATE memories
            SET access_count = access_count + 1, updated_at = ?
            WHERE id = ?
            """,
            (now, memory_id),
        )
        conn.commit()
        return cursor.rowcount > 0

    def update_importance(self, memory_id: int, importance: float) -> bool:
        """更新记忆的重要性分数。

        Args:
            memory_id: 记忆 ID。
            importance: 新的重要性分数。

        Returns:
            是否更新成功。
        """
        conn = self._get_conn()
        now = datetime.now().isoformat()
        cursor = conn.execute(
            """
            UPDATE memories
            SET importance = ?, updated_at = ?
            WHERE id = ?
            """,
            (importance, now, memory_id),
        )
        conn.commit()
        return cursor.rowcount > 0

    def list_all(
        self,
        agent: Optional[str] = None,
        category: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """列出记忆，支持过滤和分页。

        Args:
            agent: 按 Agent 过滤，如果为 None 则不过滤。
            category: 按分类过滤，如果为 None 则不过滤。
            limit: 返回数量限制。
            offset: 偏移量。

        Returns:
            记忆字典列表。
        """
        conn = self._get_conn()
        conditions: List[str] = []
        params: List[Any] = []

        if agent is not None:
            conditions.append("agent = ?")
            params.append(agent)
        if category is not None:
            conditions.append("category = ?")
            params.append(category)

        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        query = f"""
            SELECT * FROM memories
            {where_clause}
            ORDER BY updated_at DESC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])

        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def search_by_tags(
        self, tags: List[str], agent: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """按标签搜索记忆。

        使用 JSON 包含匹配，查找 tags 列表中包含任一指定标签的记忆。

        Args:
            tags: 要搜索的标签列表。
            agent: 按 Agent 过滤。

        Returns:
            匹配的记忆字典列表。
        """
        conn = self._get_conn()
        conditions: List[str] = []
        params: List[Any] = []

        # 对每个标签使用 LIKE 匹配
        tag_conditions = []
        for tag in tags:
            tag_conditions.append("tags LIKE ?")
            params.append(f'%"{tag}"%')
        conditions.append(f"({' OR '.join(tag_conditions)})")

        if agent is not None:
            conditions.append("agent = ?")
            params.append(agent)

        where_clause = "WHERE " + " AND ".join(conditions)
        query = f"""
            SELECT * FROM memories
            {where_clause}
            ORDER BY importance DESC
        """
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get_all_for_search(
        self, agent: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """获取所有记忆用于搜索引擎处理。

        Args:
            agent: 按 Agent 过滤。

        Returns:
            所有记忆字典列表。
        """
        conn = self._get_conn()
        if agent is not None:
            cursor = conn.execute(
                "SELECT * FROM memories WHERE agent = ? ORDER BY id",
                (agent,),
            )
        else:
            cursor = conn.execute("SELECT * FROM memories ORDER BY id")
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def count(self, agent: Optional[str] = None) -> int:
        """统计记忆总数。

        Args:
            agent: 按 Agent 过滤。

        Returns:
            记忆总数。
        """
        conn = self._get_conn()
        if agent is not None:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM memories WHERE agent = ?",
                (agent,),
            )
        else:
            cursor = conn.execute("SELECT COUNT(*) FROM memories")
        row = cursor.fetchone()
        return row[0]  # type: ignore[return-value]

    def count_by_agent(self) -> Dict[str, int]:
        """按 Agent 统计记忆数量。

        Returns:
            Agent 名称到记忆数量的映射字典。
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT agent, COUNT(*) as cnt FROM memories GROUP BY agent"
        )
        return {row["agent"]: row["cnt"] for row in cursor.fetchall()}

    def count_by_category(self) -> Dict[str, int]:
        """按分类统计记忆数量。

        Returns:
            分类名称到记忆数量的映射字典。
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT category, COUNT(*) as cnt FROM memories GROUP BY category"
        )
        return {row["category"]: row["cnt"] for row in cursor.fetchall()}

    def get_recent(self, days: int = 7) -> List[Dict[str, Any]]:
        """获取最近 N 天内的记忆。

        Args:
            days: 天数。

        Returns:
            最近记忆列表。
        """
        conn = self._get_conn()
        cutoff = datetime.now().isoformat()
        cursor = conn.execute(
            """
            SELECT * FROM memories
            WHERE created_at >= datetime(?, ?)
            ORDER BY created_at DESC
            """,
            (cutoff, f"-{days} days"),
        )
        rows = cursor.fetchall()
        return [self._row_to_dict(row) for row in rows]

    def import_memories(self, memories: List[Dict[str, Any]]) -> Tuple[int, int]:
        """批量导入记忆，跳过已存在的 ID。

        Args:
            memories: 记忆字典列表。

        Returns:
            (成功导入数, 跳过数) 元组。
        """
        imported = 0
        skipped = 0
        conn = self._get_conn()

        for mem in memories:
            mem_id = mem.get("id")
            # 检查是否已存在
            if mem_id is not None:
                existing = self.get(mem_id)
                if existing is not None:
                    skipped += 1
                    continue

            tags = mem.get("tags", [])
            if isinstance(tags, str):
                try:
                    tags = json.loads(tags)
                except (json.JSONDecodeError, TypeError):
                    tags = []

            conn.execute(
                """
                INSERT INTO memories
                (agent, category, content, tags, importance, access_count, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mem.get("agent", "default"),
                    mem.get("category", "general"),
                    mem.get("content", ""),
                    json.dumps(tags, ensure_ascii=False),
                    mem.get("importance", 5.0),
                    mem.get("access_count", 0),
                    mem.get("created_at", datetime.now().isoformat()),
                    mem.get("updated_at", datetime.now().isoformat()),
                ),
            )
            imported += 1

        conn.commit()
        return imported, skipped

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """将数据库行转换为字典。

        自动解析 tags JSON 字段。

        Args:
            row: SQLite Row 对象。

        Returns:
            记忆字典。
        """
        d = dict(row)
        # 解析 tags JSON
        try:
            d["tags"] = json.loads(d["tags"])
        except (json.JSONDecodeError, TypeError):
            d["tags"] = []
        return d

    def close(self) -> None:
        """关闭数据库连接。"""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
