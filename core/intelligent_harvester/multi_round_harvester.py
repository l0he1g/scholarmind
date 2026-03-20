"""
多轮并行采集器

执行多轮并行搜索，合并和去重结果
"""
import asyncio
import time
from typing import List, Optional
from loguru import logger

from .models import SearchStrategy, RoundKeywords, RoundResult
from core.harvester.models import PaperMetadata, ResearchQuery


class MultiRoundHarvester:
    """多轮并行采集器"""

    def __init__(self, harvest_manager, config: dict):
        """
        初始化多轮采集器

        Args:
            harvest_manager: 基础采集管理器 (HarvestManager)
            config: 配置字典
        """
        self.harvest_manager = harvest_manager
        self.config = config
        self.concurrency_limit = config.get('max_concurrent_rounds', 2)

    async def harvest_with_strategy(
        self,
        strategy: SearchStrategy,
        progress_callback: Optional[callable] = None
    ) -> List[PaperMetadata]:
        """
        使用策略执行多轮采集

        Args:
            strategy: 搜索策略
            progress_callback: 进度回调函数 (stage, message, progress)

        Returns:
            去重后的所有论文列表
        """
        logger.info(f"Starting multi-round harvest with {len(strategy.rounds)} rounds")

        # 并发执行多轮搜索
        round_results = await self._execute_rounds_parallel(
            strategy.rounds,
            progress_callback
        )

        # 合并所有结果
        all_papers = await self._merge_round_results(round_results)

        # 记录统计
        total_found = sum(rr.papers_found for rr in round_results)
        logger.info(
            f"Multi-round harvest completed: "
            f"{len(all_papers)} unique papers from {total_found} total finds"
        )

        return all_papers

    async def _execute_rounds_parallel(
        self,
        rounds: List[RoundKeywords],
        progress_callback: Optional[callable] = None
    ) -> List[RoundResult]:
        """
        并发执行多轮搜索

        Args:
            rounds: 轮次配置列表
            progress_callback: 进度回调

        Returns:
            每轮的结果列表
        """
        semaphore = asyncio.Semaphore(self.concurrency_limit)

        async def execute_with_limit(round_config: RoundKeywords):
            async with semaphore:
                return await self._execute_single_round(round_config, progress_callback)

        # 启动所有任务
        tasks = [execute_with_limit(rc) for rc in rounds]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 处理异常
        round_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Round {i+1} failed: {result}")
                # 创建失败的结果对象
                round_results.append(RoundResult(
                    round_number=i+1,
                    keywords_used=rounds[i].keywords,
                    papers_found=0,
                    unique_papers=0,
                    execution_time=0,
                    quality_score=0.0
                ))
            else:
                round_results.append(result)

        return round_results

    async def _execute_single_round(
        self,
        round_config: RoundKeywords,
        progress_callback: Optional[callable] = None
    ) -> RoundResult:
        """
        执行单轮采集

        Args:
            round_config: 轮次配置
            progress_callback: 进度回调

        Returns:
            该轮次的结果
        """
        start_time = time.time()

        logger.info(f"Executing Round {round_config.round_number}")
        logger.info(f"  Keywords: {', '.join(round_config.keywords)}")

        if progress_callback:
            progress_callback(
                "search",
                f"Round {round_config.round_number}: {', '.join(round_config.keywords[:3])}",
                round_config.round_number / 3 * 100
            )

        try:
            # 构建查询
            query = ResearchQuery(
                keywords=round_config.keywords + round_config.alternative_keywords,
                domains=round_config.domains,
                max_results=round_config.max_results,
                sort_by=round_config.sort_by
            )

            # 执行采集
            harvest_result = await self.harvest_manager.harvest(query)

            # 计算执行时间
            execution_time = time.time() - start_time

            # 计算质量分数（基于结果数量和质量评分）
            quality_score = self._calculate_round_quality(
                harvest_result.papers,
                harvest_result.total_found
            )

            result = RoundResult(
                round_number=round_config.round_number,
                keywords_used=round_config.keywords,
                papers_found=harvest_result.total_found,
                unique_papers=len(harvest_result.papers),
                papers=harvest_result.papers,
                execution_time=execution_time,
                quality_score=quality_score
            )

            logger.info(
                f"Round {round_config.round_number} completed: "
                f"{result.unique_papers} papers in {execution_time:.1f}s, "
                f"quality: {quality_score:.2f}"
            )

            return result

        except Exception as e:
            logger.error(f"Round {round_config.round_number} error: {e}")
            return RoundResult(
                round_number=round_config.round_number,
                keywords_used=round_config.keywords,
                papers_found=0,
                unique_papers=0,
                execution_time=time.time() - start_time,
                quality_score=0.0
            )

    async def _merge_round_results(
        self,
        round_results: List[RoundResult]
    ) -> List[PaperMetadata]:
        """
        合并多轮结果并去重

        Args:
            round_results: 多轮结果列表

        Returns:
            去重后的论文列表
        """
        all_papers = []
        seen_ids = set()

        for round_result in round_results:
            for paper in round_result.papers:
                if paper.paper_id not in seen_ids:
                    all_papers.append(paper)
                    seen_ids.add(paper.paper_id)

        logger.info(
            f"Merged {len(round_results)} rounds: "
            f"{sum(rr.papers_found for rr in round_results)} total finds → "
            f"{len(all_papers)} unique papers"
        )

        return all_papers

    def _calculate_round_quality(
        self,
        papers: List[PaperMetadata],
        total_found: int
    ) -> float:
        """
        计算轮次质量分数

        考虑因素：
        - 找到的论文数量
        - 论文平均质量评分

        Args:
            papers: 论文列表
            total_found: 总发现数

        Returns:
            质量分数 (0-1)
        """
        if not papers:
            return 0.0

        # 数量分数（理想数量是 20-50）
        count_score = min(len(papers) / 50, 1.0)

        # 质量评分分数
        if papers:
            avg_quality = sum(p.quality_score for p in papers) / len(papers)
        else:
            avg_quality = 0

        # 综合评分
        quality = 0.6 * count_score + 0.4 * avg_quality

        return quality

    async def harvest_with_retry(
        self,
        strategy: SearchStrategy,
        max_retries: int = 2
    ) -> List[PaperMetadata]:
        """
        带重试的采集

        Args:
            strategy: 搜索策略
            max_retries: 最大重试次数

        Returns:
            论文列表
        """
        last_exception = None

        for attempt in range(max_retries + 1):
            try:
                return await self.harvest_with_strategy(strategy)
            except Exception as e:
                last_exception = e
                if attempt < max_retries:
                    wait_time = 2 ** attempt  # 指数退避
                    logger.warning(
                        f"Harvest failed (attempt {attempt + 1}/{max_retries + 1}), "
                        f"retrying in {wait_time}s: {e}"
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"All {max_retries + 1} harvest attempts failed")
                    raise last_exception

        return []  # Never reached
