# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 重要性衰减算法

实现基于时间衰减和访问频率加成的重要性计算机制：
- 时间衰减：importance *= exp(-lambda * days_since_last_access)
- 访问频率加成：每次访问 importance += 0.1，上限 10.0
- 新记忆初始 importance = 5.0
"""

import math
from datetime import datetime
from typing import Dict, List, Optional


# 衰减参数
DECAY_LAMBDA = 0.01          # 时间衰减系数
ACCESS_BOOST = 0.1           # 每次访问的加成值
MAX_IMPORTANCE = 10.0        # 重要性上限
DEFAULT_IMPORTANCE = 5.0     # 新记忆默认重要性


class DecayEngine:
    """记忆重要性衰减引擎。

    根据时间衰减和访问频率计算记忆的当前重要性分数。
    """

    def __init__(
        self,
        decay_lambda: float = DECAY_LAMBDA,
        access_boost: float = ACCESS_BOOST,
        max_importance: float = MAX_IMPORTANCE,
    ) -> None:
        """初始化衰减引擎。

        Args:
            decay_lambda: 时间衰减系数，值越大衰减越快。
            access_boost: 每次访问的重要性加成。
            max_importance: 重要性分数上限。
        """
        self.decay_lambda = decay_lambda
        self.access_boost = access_boost
        self.max_importance = max_importance

    def calculate_decay(
        self,
        importance: float,
        last_accessed: str,
        now: Optional[datetime] = None,
    ) -> float:
        """计算经过时间衰减后的重要性分数。

        使用指数衰减公式：importance *= exp(-lambda * days_since_last_access)

        Args:
            importance: 原始重要性分数。
            last_accessed: 最后访问时间（ISO 格式字符串）。
            now: 当前时间，如果为 None 则使用系统当前时间。

        Returns:
            衰减后的重要性分数。
        """
        if now is None:
            now = datetime.now()

        try:
            last_time = datetime.fromisoformat(last_accessed)
        except (ValueError, TypeError):
            return importance

        # 计算距上次访问的天数
        delta = now - last_time
        days = delta.total_seconds() / 86400.0

        if days <= 0:
            return importance

        # 指数衰减
        decayed = importance * math.exp(-self.decay_lambda * days)
        return max(0.0, decayed)

    def apply_access_boost(self, importance: float) -> float:
        """应用访问频率加成。

        每次访问增加 access_boost，但不超过 max_importance。

        Args:
            importance: 当前重要性分数。

        Returns:
            加成后的重要性分数。
        """
        boosted = importance + self.access_boost
        return min(boosted, self.max_importance)

    def decay_all(
        self,
        memories: List[Dict],
        now: Optional[datetime] = None,
    ) -> List[Dict]:
        """对所有记忆应用时间衰减。

        Args:
            memories: 记忆字典列表，每个字典需包含 'importance' 和 'updated_at' 字段。
            now: 当前时间。

        Returns:
            更新了 importance 字段后的记忆列表。
        """
        if now is None:
            now = datetime.now()

        result = []
        for mem in memories:
            mem_copy = dict(mem)
            mem_copy["importance"] = self.calculate_decay(
                mem["importance"],
                mem["updated_at"],
                now,
            )
            result.append(mem_copy)
        return result

    def get_effective_importance(
        self,
        memory: Dict,
        now: Optional[datetime] = None,
    ) -> float:
        """获取记忆的有效重要性（经过衰减计算后的值）。

        Args:
            memory: 记忆字典，需包含 'importance' 和 'updated_at' 字段。
            now: 当前时间。

        Returns:
            有效重要性分数。
        """
        return self.calculate_decay(
            memory["importance"],
            memory["updated_at"],
            now,
        )
