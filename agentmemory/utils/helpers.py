# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 工具函数

提供日期格式化、文本截断、标签解析等通用工具函数。
"""

import os
import re
from datetime import datetime
from typing import List, Optional


def format_datetime(dt: Optional[datetime] = None) -> str:
    """将 datetime 对象格式化为可读字符串。

    Args:
        dt: datetime 对象，如果为 None 则使用当前时间。

    Returns:
        格式化后的时间字符串，格式为 'YYYY-MM-DD HH:MM:SS'。
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """截断文本到指定长度。

    Args:
        text: 原始文本。
        max_length: 最大长度（包含后缀）。
        suffix: 截断后添加的后缀。

    Returns:
        截断后的文本。
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def parse_tags(tags_str: Optional[str]) -> List[str]:
    """解析标签字符串为标签列表。

    支持逗号、空格、分号分隔的标签。

    Args:
        tags_str: 标签字符串，如 "tag1,tag2,tag3"。

    Returns:
        标签列表，已去除空白和重复项。
    """
    if not tags_str:
        return []
    # 支持逗号、分号、空格分隔
    tags = re.split(r"[,;，；\s]+", tags_str.strip())
    # 去除空白和空标签
    tags = [t.strip() for t in tags if t.strip()]
    # 去重并保持顺序
    seen = set()
    result = []
    for tag in tags:
        if tag not in seen:
            seen.add(tag)
            result.append(tag)
    return result


def ensure_directory(path: str) -> None:
    """确保目录存在，如果不存在则创建。

    Args:
        path: 目录路径。
    """
    os.makedirs(path, exist_ok=True)


def get_default_db_path() -> str:
    """获取默认的数据库文件路径。

    默认存储在用户主目录下的 .agentmemory/memory.db。

    Returns:
        默认数据库文件的绝对路径。
    """
    home = os.path.expanduser("~")
    db_dir = os.path.join(home, ".agentmemory")
    ensure_directory(db_dir)
    return os.path.join(db_dir, "memory.db")


def parse_iso_datetime(dt_str: str) -> datetime:
    """将 ISO 格式的时间字符串解析为 datetime 对象。

    Args:
        dt_str: ISO 格式的时间字符串。

    Returns:
        解析后的 datetime 对象。

    Raises:
        ValueError: 当时间字符串格式不正确时。
    """
    # 尝试多种常见格式
    formats = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"无法解析时间字符串: {dt_str}")
