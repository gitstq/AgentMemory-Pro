# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 导入/导出模块

支持将记忆数据导出为 JSON 格式，以及从 JSON 文件导入记忆。
导入时支持增量模式，跳过已存在的 ID。
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


class MemoryExporter:
    """记忆导入/导出器。

    支持 JSON 格式的记忆数据导入导出，导入时自动跳过已存在的记录。
    """

    def __init__(self, store: Any) -> None:
        """初始化导出器。

        Args:
            store: MemoryStore 实例。
        """
        self.store = store

    def export(
        self,
        output_path: Optional[str] = None,
        agent: Optional[str] = None,
    ) -> str:
        """导出记忆为 JSON 格式。

        Args:
            output_path: 输出文件路径。如果为 None，返回 JSON 字符串。
            agent: 按 Agent 过滤，如果为 None 则导出全部。

        Returns:
            JSON 字符串（当 output_path 为 None 时）。

        Raises:
            IOError: 当文件写入失败时。
        """
        memories = self.store.list_all(agent=agent, limit=100000, offset=0)

        # 准备导出数据
        export_data = []
        for mem in memories:
            export_data.append({
                "id": mem["id"],
                "agent": mem["agent"],
                "category": mem["category"],
                "content": mem["content"],
                "tags": mem["tags"],
                "importance": mem["importance"],
                "access_count": mem["access_count"],
                "created_at": mem["created_at"],
                "updated_at": mem["updated_at"],
            })

        json_str = json.dumps(export_data, ensure_ascii=False, indent=2)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)

        return json_str

    def import_from_file(self, file_path: str) -> Tuple[int, int]:
        """从 JSON 文件导入记忆。

        支持增量导入，已存在的 ID 会被跳过。

        Args:
            file_path: JSON 文件路径。

        Returns:
            (成功导入数, 跳过数) 元组。

        Raises:
            FileNotFoundError: 当文件不存在时。
            json.JSONDecodeError: 当 JSON 格式不正确时。
        """
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("导入文件格式错误：期望 JSON 数组")

        return self.store.import_memories(data)

    def import_from_string(self, json_str: str) -> Tuple[int, int]:
        """从 JSON 字符串导入记忆。

        Args:
            json_str: JSON 格式的字符串。

        Returns:
            (成功导入数, 跳过数) 元组。

        Raises:
            json.JSONDecodeError: 当 JSON 格式不正确时。
        """
        data = json.loads(json_str)

        if not isinstance(data, list):
            raise ValueError("导入数据格式错误：期望 JSON 数组")

        return self.store.import_memories(data)

    def export_summary(self) -> Dict[str, Any]:
        """生成导出摘要信息。

        Returns:
            包含总记忆数、各 Agent 记忆数等信息的字典。
        """
        total = self.store.count()
        by_agent = self.store.count_by_agent()
        by_category = self.store.count_by_category()

        return {
            "total": total,
            "by_agent": by_agent,
            "by_category": by_category,
            "exported_at": datetime.now().isoformat(),
        }
