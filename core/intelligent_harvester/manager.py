"""
智能采集管理器

整合所有智能采集组件，提供统一的智能采集接口
"""
import time
from typing import Optional
from loguru import logger

from .models import SearchStrategy, IntelligentHarvestResult, RankedResult
from .keyword_planner import KeywordPlanner
from .multi_round_harvester import MultiRoundHarvester
from .result_ranker import ResultRanker
from core.harvester.manager import HarvestManager
from core.planner.llm_client import LLMClient


class IntelligentHarvestManager:
    """智能采集管理器 - 整合所有智能采集组件"""

    def __init__(self, config: dict):
        """
        初始化智能采集管理器

        Args:
            config: 配置字典
        """
        self.config = config

        # 初始化 LLM 客户端
        llm_config = config.get('llm', {})
        self.llm_client = LLMClient(
            provider=llm_config.get('provider', 'anthropic'),
            model=llm_config.get('model', 'claude-3-5-sonnet-20241022'),
            api_key=llm_config.get('api_key')
        )

        # 初始化基础采集管理器
        self.base_harvester = HarvestManager(config)

        # 初始化智能组件
        self.keyword_planner = KeywordPlanner(self.llm_client, config)
        self.multi_round_harvester = MultiRoundHarvester(
            self.base_harvester,
            config
        )
        self.result_ranker = ResultRanker(self.llm_client, config)

        logger.info("IntelligentHarvestManager initialized")

    async def intelligent_harvest(
        self,
        user_query: str,
        max_results: Optional[int] = None,
        progress_callback: Optional[callable] = None
    ) -> RankedResult:
        """
        执行智能采集

        Args:
            user_query: 自然语言研究需求
            max_results: 最大返回结果数
            progress_callback: 进度回调 function(stage, message, progress)

        Returns:
            RankedResult: 排序后的高质量结果
        """
        start_time = time.time()

        logger.info("=" * 70)
        logger.info("Starting Intelligent Harvest")
        logger.info("=" * 70)
        logger.info(f"User Query: {user_query}")
        logger.info("")

        try:
            # Stage 1: 关键词规划
            if progress_callback:
                progress_callback("planning", "Analyzing query and planning strategy", 10)

            logger.info("Stage 1: Keyword Planning")
            strategy = await self.keyword_planner.plan_search_strategy(user_query)

            if progress_callback:
                progress_callback("planning", "Search strategy generated", 20)

            # Stage 2: 多轮并行搜索
            if progress_callback:
                progress_callback("searching", "Executing multi-round search", 30)

            logger.info("")
            logger.info("Stage 2: Multi-Round Search")
            papers = await self.multi_round_harvester.harvest_with_strategy(
                strategy,
                progress_callback
            )

            if progress_callback:
                progress_callback("searching", f"Found {len(papers)} papers", 60)

            # Stage 3: 智能筛选排序
            if progress_callback:
                progress_callback("ranking", "Evaluating paper relevance", 70)

            logger.info("")
            logger.info("Stage 3: Result Ranking")
            ranked = await self.result_ranker.rank_results(
                papers,
                user_query,
                top_k=max_results,
                progress_callback=progress_callback
            )

            # 记录总执行时间
            total_time = time.time() - start_time

            if progress_callback:
                progress_callback("completed", "Intelligent harvest completed", 100)

            # 打印结果摘要
            self._print_result_summary(ranked, total_time, strategy)

            return ranked

        except Exception as e:
            logger.error(f"Intelligent harvest failed: {e}")
            raise

    async def harvest_with_strategy(
        self,
        user_query: str,
        strategy: SearchStrategy,
        max_results: Optional[int] = None
    ) -> RankedResult:
        """
        使用指定策略执行采集

        Args:
            user_query: 用户查询
            strategy: 搜索策略
            max_results: 最大结果数

        Returns:
            RankedResult: 排序后的结果
        """
        logger.info(f"Using provided strategy: {strategy.strategy_id}")

        # 执行搜索
        papers = await self.multi_round_harvester.harvest_with_strategy(strategy)

        # 筛选排序
        ranked = await self.result_ranker.rank_results(
            papers,
            user_query,
            top_k=max_results
        )

        return ranked

    def _print_result_summary(
        self,
        ranked: RankedResult,
        total_time: float,
        strategy: SearchStrategy
    ):
        """打印结果摘要"""
        logger.info("")
        logger.info("=" * 70)
        logger.info("Intelligent Harvest Summary")
        logger.info("=" * 70)
        logger.info(f"Total Papers Found: {ranked.total_papers}")
        logger.info(f"Highly Relevant: {ranked.statistics.get('high_quality_count', 0)}")
        logger.info(f"Average Relevance: {ranked.statistics.get('avg_relevance', 0):.2f}")
        logger.info(f"Total Time: {total_time:.1f}s")
        logger.info("")

        # 显示 Top 5
        logger.info("Top 5 Papers:")
        for i, (paper, score) in enumerate(
            zip(ranked.ranked_papers[:5], ranked.relevance_scores[:5]),
            1
        ):
            logger.info(f"{i}. [{score.relevance_score:.2f}] {paper.title}")
        logger.info("=" * 70)

    async def get_search_strategy_only(
        self,
        user_query: str
    ) -> SearchStrategy:
        """
        仅生成搜索策略（不执行采集）

        Args:
            user_query: 用户查询

        Returns:
            SearchStrategy: 搜索策略
        """
        return await self.keyword_planner.plan_search_strategy(user_query)

    async def rank_existing_papers(
        self,
        papers: list,
        user_query: str,
        top_k: Optional[int] = None
    ) -> RankedResult:
        """
        对已有论文进行排序

        Args:
            papers: 论文列表 (PaperMetadata 对象)
            user_query: 用户查询
            top_k: 返回前 K 篇

        Returns:
            RankedResult: 排序后的结果
        """
        logger.info(f"Ranking {len(papers)} existing papers")

        return await self.result_ranker.rank_results(
            papers,
            user_query,
            top_k=top_k
        )
