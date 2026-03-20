"""
结果筛选器

使用 LLM 对采集结果进行智能筛选和排序
"""
import json
import asyncio
from typing import List, Optional
from loguru import logger

from .models import PaperRelevanceScore, RankedResult
from .prompts import RELEVANCE_EVALUATION_PROMPT
from core.harvester.models import PaperMetadata
from core.planner.llm_client import LLMClient


class ResultRanker:
    """结果筛选排序器 - 使用 LLM 智能评估和排序"""

    def __init__(self, llm_client: LLMClient, config: dict):
        """
        初始化结果筛选器

        Args:
            llm_client: LLM 客户端
            config: 配置字典
        """
        self.llm_client = llm_client
        self.config = config
        self.batch_size = config.get('ranking_batch_size', 10)
        self.relevance_threshold = config.get('relevance_threshold', 0.3)

    async def rank_results(
        self,
        papers: List[PaperMetadata],
        user_query: str,
        top_k: Optional[int] = None,
        progress_callback: Optional[callable] = None
    ) -> RankedResult:
        """
        对采集结果进行智能排序

        Args:
            papers: 采集到的论文列表
            user_query: 用户原始需求
            top_k: 返回前K篇结果
            progress_callback: 进度回调

        Returns:
            RankedResult: 排序后的结果
        """
        if not papers:
            logger.warning("No papers to rank")
            return RankedResult(
                user_query=user_query,
                total_papers=0,
                ranked_papers=[],
                relevance_scores=[],
                summary="No papers found"
            )

        logger.info(f"Ranking {len(papers)} papers for query: {user_query}")

        # 批量评估相关性
        all_scores = await self._evaluate_relevance_batches(
            papers,
            user_query,
            progress_callback
        )

        # 过滤低相关性论文
        filtered = [
            (paper, score)
            for paper, score in zip(papers, all_scores)
            if score.relevance_score >= self.relevance_threshold
        ]

        logger.info(
            f"Filtered by relevance >= {self.relevance_threshold}: "
            f"{len(filtered)}/{len(papers)} papers"
        )

        # 按相关性排序
        filtered.sort(key=lambda x: x[1].relevance_score, reverse=True)

        # 应用 top_k 限制
        if top_k:
            filtered = filtered[:top_k]

        # 分离论文和评分
        ranked_papers = [p for p, s in filtered]
        relevance_scores = [s for p, s in filtered]

        # 生成摘要
        summary = self._generate_summary(ranked_papers, relevance_scores, user_query)

        # 生成统计
        statistics = self._calculate_statistics(relevance_scores)

        logger.info(
            f"Ranking completed: {len(ranked_papers)} papers, "
            f"avg relevance: {statistics.get('avg_relevance', 0):.2f}"
        )

        return RankedResult(
            user_query=user_query,
            total_papers=len(papers),
            ranked_papers=ranked_papers,
            relevance_scores=relevance_scores,
            summary=summary,
            statistics=statistics
        )

    async def _evaluate_relevance_batches(
        self,
        papers: List[PaperMetadata],
        user_query: str,
        progress_callback: Optional[callable] = None
    ) -> List[PaperRelevanceScore]:
        """
        批量评估论文相关性

        Args:
            papers: 论文列表
            user_query: 用户查询
            progress_callback: 进度回调

        Returns:
            相关性评分列表
        """
        # 分批
        batches = [
            papers[i:i + self.batch_size]
            for i in range(0, len(papers), self.batch_size)
        ]

        logger.info(
            f"Evaluating relevance in {len(batches)} batches "
            f"({self.batch_size} papers per batch)"
        )

        all_scores = []

        for i, batch in enumerate(batches):
            if progress_callback:
                progress_callback(
                    "ranking",
                    f"Evaluating batch {i+1}/{len(batches)}",
                    (i + 1) / len(batches) * 100
                )

            batch_scores = await self._evaluate_single_batch(batch, user_query)
            all_scores.extend(batch_scores)

            logger.info(
                f"Batch {i+1}/{len(batches)} completed: "
                f"{len(batch_scores)} scores"
            )

        return all_scores

    async def _evaluate_single_batch(
        self,
        papers_batch: List[PaperMetadata],
        user_query: str
    ) -> List[PaperRelevanceScore]:
        """
        评估单批论文的相关性

        Args:
            papers_batch: 论文批次
            user_query: 用户查询

        Returns:
            相关性评分列表
        """
        # 构建 prompt
        papers_info = self._format_papers_for_llm(papers_batch)
        prompt = RELEVANCE_EVALUATION_PROMPT.format(
            user_query=user_query,
            papers_info=papers_info
        )

        try:
            # 调用 LLM
            response = await self.llm_client.generate(
                prompt=prompt,
                temperature=0.2,
                max_tokens=4096
            )

            # 解析响应
            evaluations = self._parse_evaluation_response(response)

            # 创建 PaperRelevanceScore 对象
            scores = []
            for eval_data in evaluations:
                score = PaperRelevanceScore(
                    paper_id=eval_data.get('paper_id', ''),
                    relevance_score=eval_data.get('relevance_score', 0.5),
                    reasoning=eval_data.get('reasoning', ''),
                    key_contributions=eval_data.get('key_contributions', []),
                    suggested_tags=eval_data.get('suggested_tags', [])
                )
                scores.append(score)

            return scores

        except Exception as e:
            logger.error(f"Failed to evaluate batch: {e}")
            # 返回默认评分
            return [
                PaperRelevanceScore(
                    paper_id=p.paper_id,
                    relevance_score=0.5,
                    reasoning="Default score due to evaluation error"
                )
                for p in papers_batch
            ]

    def _format_papers_for_llm(self, papers: List[PaperMetadata]) -> str:
        """格式化论文信息供 LLM 评估"""
        papers_info = []
        for i, paper in enumerate(papers):
            paper_text = f"""
Paper {i+1}:
ID: {paper.paper_id}
Title: {paper.title}
Abstract: {paper.abstract[:800] if paper.abstract else ''}...
Authors: {', '.join([a.name for a in paper.authors[:3]])}
Published: {paper.published_date.strftime('%Y-%m-%d') if paper.published_date else 'N/A'}
Quality Score: {paper.quality_score:.2f}
"""
            papers_info.append(paper_text)
        return '\n'.join(papers_info)

    def _parse_evaluation_response(self, response: str) -> List[dict]:
        """解析 LLM 评估响应"""
        import re

        # 提取 JSON
        json_str = None

        # 尝试多种模式
        patterns = [
            r'```json\s*(\{.*?\})\s*```',
            r'```JSON\s*(\{.*?\})\s*```',
            r'```\s*(\{.*?\})\s*```',
        ]

        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                json_str = match.group(1)
                break

        # 如果没找到，尝试找完整的 JSON
        if not json_str:
            start_idx = response.find('{')
            if start_idx != -1:
                brace_count = 0
                for i in range(start_idx, len(response)):
                    if response[i] == '{':
                        brace_count += 1
                    elif response[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            json_str = response[start_idx:i+1]
                            break

        if not json_str:
            logger.error("Could not extract JSON from evaluation response")
            return []

        # 解析 JSON
        try:
            data = json.loads(json_str)
            return data.get('evaluations', [])
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            return []

    def _generate_summary(
        self,
        papers: List[PaperMetadata],
        scores: List[PaperRelevanceScore],
        user_query: str
    ) -> str:
        """生成结果摘要"""
        if not papers:
            return "No papers matched the query."

        high_relevance = sum(1 for s in scores if s.relevance_score >= 0.8)
        medium_relevance = sum(1 for s in scores if 0.5 <= s.relevance_score < 0.8)

        summary = f"Found {len(papers)} relevant papers for '{user_query}'. "
        summary += f"{high_relevance} highly relevant (≥0.8), "
        summary += f"{medium_relevance} moderately relevant (0.5-0.8). "

        if scores:
            avg_relevance = sum(s.relevance_score for s in scores) / len(scores)
            summary += f"Average relevance: {avg_relevance:.2f}."

        return summary

    def _calculate_statistics(self, scores: List[PaperRelevanceScore]) -> dict:
        """计算统计信息"""
        if not scores:
            return {}

        relevance_values = [s.relevance_score for s in scores]

        return {
            'avg_relevance': sum(relevance_values) / len(relevance_values),
            'min_relevance': min(relevance_values),
            'max_relevance': max(relevance_values),
            'high_quality_count': sum(1 for s in scores if s.relevance_score >= 0.8),
            'medium_quality_count': sum(1 for s in scores if 0.5 <= s.relevance_score < 0.8),
            'low_quality_count': sum(1 for s in scores if s.relevance_score < 0.5),
            'total_papers': len(scores)
        }

    async def deduplicate_semantic(
        self,
        papers: List[PaperMetadata]
    ) -> List[PaperMetadata]:
        """
        语义去重（基于论文相似度）

        Args:
            papers: 论文列表

        Returns:
            去重后的论文列表
        """
        # 简化实现：基于标题相似度
        unique_papers = []
        seen_titles = set()

        for paper in papers:
            # 标准化标题
            title_key = paper.title.lower().strip()
            if title_key not in seen_titles:
                unique_papers.append(paper)
                seen_titles.add(title_key)

        removed = len(papers) - len(unique_papers)
        if removed > 0:
            logger.info(f"Semantic deduplication: removed {removed} duplicates")

        return unique_papers
