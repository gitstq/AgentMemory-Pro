# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 搜索引擎

基于 TF-IDF + BM25 混合评分的语义记忆检索。
支持中英文分词，对 content 和 tags 字段进行索引和搜索。
"""

import math
import re
import string
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple


# BM25 参数
BM25_K1 = 1.5       # 词频饱和参数
BM25_B = 0.75       # 文档长度归一化参数
# 混合权重
TFIDF_WEIGHT = 0.4   # TF-IDF 权重
BM25_WEIGHT = 0.6    # BM25 权重


def tokenize(text: str) -> List[str]:
    """对文本进行分词，支持中英文混合。

    中文按单字分割，英文按单词分割，去除标点和空白。

    Args:
        text: 输入文本。

    Returns:
        分词后的 token 列表。
    """
    if not text:
        return []

    tokens = []
    # 按连续的中文字符和连续的英文/数字分割
    pattern = re.compile(
        r"([\u4e00-\u9fff])|([a-zA-Z0-9]+)"
    )
    for match in pattern.finditer(text):
        if match.group(1):
            # 中文字符，每个字作为一个 token
            tokens.append(match.group(1).lower())
        elif match.group(2):
            # 英文/数字词
            tokens.append(match.group(2).lower())

    return tokens


class SearchEngine:
    """TF-IDF + BM25 混合搜索引擎。

    对记忆的 content 和 tags 字段建立倒排索引，
    使用 TF-IDF 和 BM25 的加权组合进行相关性评分。
    """

    def __init__(
        self,
        bm25_k1: float = BM25_K1,
        bm25_b: float = BM25_B,
        tfidf_weight: float = TFIDF_WEIGHT,
        bm25_weight: float = BM25_WEIGHT,
    ) -> None:
        """初始化搜索引擎。

        Args:
            bm25_k1: BM25 词频饱和参数。
            bm25_b: BM25 文档长度归一化参数。
            tfidf_weight: TF-IDF 评分权重。
            bm25_weight: BM25 评分权重。
        """
        self.bm25_k1 = bm25_k1
        self.bm25_b = bm25_b
        self.tfidf_weight = tfidf_weight
        self.bm25_weight = bm25_weight

        # 倒排索引：token -> {doc_id: [positions]}
        self.inverted_index: Dict[str, Dict[int, List[int]]] = defaultdict(lambda: defaultdict(list))
        # 文档信息：doc_id -> {tokens, length, content}
        self.documents: Dict[int, Dict] = {}
        # 文档总数
        self.num_docs = 0
        # 文档平均长度
        self.avg_doc_length = 0.0

    def index_memories(self, memories: List[Dict]) -> None:
        """对记忆列表建立索引。

        将每条记忆的 content 和 tags 合并后进行分词和索引。

        Args:
            memories: 记忆字典列表，每个字典需包含 'id'、'content' 和 'tags' 字段。
        """
        # 清空现有索引
        self.inverted_index = defaultdict(lambda: defaultdict(list))
        self.documents = {}

        total_length = 0

        for mem in memories:
            doc_id = mem["id"]
            # 合并 content 和 tags 作为文档内容
            content = mem.get("content", "")
            tags = mem.get("tags", [])
            if isinstance(tags, list):
                content += " " + " ".join(tags)

            tokens = tokenize(content)
            self.documents[doc_id] = {
                "tokens": tokens,
                "length": len(tokens),
                "content": mem.get("content", ""),
            }

            # 建立倒排索引
            for pos, token in enumerate(tokens):
                self.inverted_index[token][doc_id].append(pos)

            total_length += len(tokens)

        self.num_docs = len(self.documents)
        self.avg_doc_length = total_length / self.num_docs if self.num_docs > 0 else 0.0

    def search(
        self,
        query: str,
        limit: int = 10,
        importance_map: Optional[Dict[int, float]] = None,
    ) -> List[Dict]:
        """搜索与查询最相关的记忆。

        使用 TF-IDF + BM25 混合评分，可选地结合重要性分数。

        Args:
            query: 搜索查询文本。
            limit: 返回结果数量限制。
            importance_map: 记忆 ID 到重要性分数的映射，用于加权排序。

        Returns:
            搜索结果列表，每个结果包含 id、content、score 等字段，
            按 score 降序排列。
        """
        query_tokens = tokenize(query)
        if not query_tokens or not self.documents:
            return []

        # 计算每个文档的混合评分
        scores: Dict[int, float] = defaultdict(float)

        for token in query_tokens:
            if token not in self.inverted_index:
                continue

            # 包含该 token 的文档列表
            doc_ids = list(self.inverted_index[token].keys())
            df = len(doc_ids)  # 文档频率

            # IDF 计算
            idf = math.log((self.num_docs - df + 0.5) / (df + 0.5) + 1.0)

            for doc_id in doc_ids:
                doc_info = self.documents[doc_id]
                tf = len(self.inverted_index[token][doc_id])  # 词频
                doc_length = doc_info["length"]

                # TF-IDF 分数
                tfidf_score = (tf / doc_length) * idf if doc_length > 0 else 0.0

                # BM25 分数
                numerator = tf * (self.bm25_k1 + 1)
                denominator = tf + self.bm25_k1 * (
                    1 - self.bm25_b + self.bm25_b * (doc_length / self.avg_doc_length)
                    if self.avg_doc_length > 0
                    else 1.0
                )
                bm25_score = idf * (numerator / denominator)

                # 混合评分
                scores[doc_id] += self.tfidf_weight * tfidf_score + self.bm25_weight * bm25_score

        # 结合重要性分数（如果提供）
        if importance_map:
            for doc_id in scores:
                imp = importance_map.get(doc_id, 0.0)
                # 重要性归一化到 [0, 1] 范围后作为加成因子
                imp_factor = min(imp / 10.0, 1.0) * 0.2  # 最多加成 20%
                scores[doc_id] *= (1.0 + imp_factor)

        # 按分数排序
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # 构建结果列表
        results = []
        for doc_id, score in sorted_results[:limit]:
            doc_info = self.documents[doc_id]
            results.append({
                "id": doc_id,
                "content": doc_info["content"],
                "score": round(score, 4),
            })

        return results

    def get_index_stats(self) -> Dict:
        """获取索引统计信息。

        Returns:
            包含文档数、索引词数、平均文档长度等信息的字典。
        """
        return {
            "num_docs": self.num_docs,
            "num_terms": len(self.inverted_index),
            "avg_doc_length": round(self.avg_doc_length, 2),
        }
