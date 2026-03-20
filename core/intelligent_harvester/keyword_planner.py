"""
关键词规划器

使用 LLM 从自然语言需求生成智能搜索策略
"""
import json
import uuid
from typing import Optional
from loguru import logger

from .models import SearchStrategy, RoundKeywords
from .prompts import KEYWORD_PLANNING_PROMPT
from core.planner.llm_client import LLMClient


class KeywordPlanner:
    """关键词规划器 - 使用 LLM 生成智能搜索策略"""

    def __init__(self, llm_client: LLMClient, config: dict):
        """
        初始化关键词规划器

        Args:
            llm_client: LLM 客户端
            config: 配置字典
        """
        self.llm_client = llm_client
        self.config = config
        self.max_rounds = config.get('max_rounds', 3)
        self.temperature = config.get('temperature', 0.3)

    async def plan_search_strategy(
        self,
        user_query: str,
        context: Optional[dict] = None
    ) -> SearchStrategy:
        """
        规划完整的搜索策略

        Args:
            user_query: 用户自然语言需求
            context: 额外上下文（之前轮次的结果等）

        Returns:
            SearchStrategy: 包含多轮搜索计划的策略对象
        """
        logger.info(f"Planning search strategy for query: {user_query}")

        # 构建 prompt
        prompt = KEYWORD_PLANNING_PROMPT.format(
            user_query=user_query,
            max_rounds=self.max_rounds
        )

        try:
            # 调用 LLM 生成策略
            response = await self.llm_client.generate(
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=4096
            )

            # 解析响应
            strategy_data = self._parse_llm_response(response)

            # 创建 SearchStrategy 对象
            strategy = SearchStrategy(
                strategy_id=str(uuid.uuid4()),
                user_query=user_query,
                analysis=strategy_data.get('analysis', ''),
                estimated_difficulty=strategy_data.get('estimated_difficulty', 0.5),
                rounds=self._parse_rounds(strategy_data.get('rounds', [])),
                total_estimated_results=strategy_data.get('total_estimated_results', 100)
            )

            logger.info(
                f"Generated search strategy with {len(strategy.rounds)} rounds, "
                f"estimated {strategy.total_estimated_results} results"
            )

            # 显示策略摘要
            self._log_strategy_summary(strategy)

            return strategy

        except Exception as e:
            logger.error(f"Failed to plan search strategy: {e}")
            # 返回默认策略
            return self._create_default_strategy(user_query)

    def _parse_llm_response(self, response: str) -> dict:
        """
        解析 LLM 响应

        支持多种格式：
        - 纯 JSON
        - Markdown 代码块包裹的 JSON
        - 带前缀的 JSON
        """
        import re

        # 尝试提取 JSON
        json_str = None

        # 模式 1: Markdown 代码块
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

        # 模式 2: 找到完整的 JSON 对象
        if not json_str:
            start_idx = response.find('{')
            if start_idx != -1:
                # 找到匹配的右括号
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
            raise ValueError("Could not extract JSON from LLM response")

        # 解析 JSON
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.debug(f"JSON string: {json_str[:500]}")
            raise ValueError(f"Invalid JSON: {e}")

        return data

    def _parse_rounds(self, rounds_data: list) -> list:
        """解析轮次配置"""
        rounds = []
        for round_data in rounds_data:
            try:
                round_config = RoundKeywords(
                    round_number=round_data.get('round_number', len(rounds) + 1),
                    keywords=round_data.get('keywords', []),
                    alternative_keywords=round_data.get('alternative_keywords', []),
                    domains=round_data.get('domains', []),
                    time_range=round_data.get('time_range'),
                    max_results=round_data.get('max_results', 50),
                    sort_by=round_data.get('sort_by', 'relevance'),
                    rationale=round_data.get('rationale', '')
                )
                rounds.append(round_config)
            except Exception as e:
                logger.warning(f"Failed to parse round config: {e}")
                continue

        return rounds

    def _create_default_strategy(self, user_query: str) -> SearchStrategy:
        """创建默认搜索策略（当 LLM 失败时）"""
        # 简单的关键词提取
        words = user_query.lower().split()
        keywords = [w for w in words if len(w) > 3][:5]

        # 从配置获取默认领域
        default_domains = self.config.get('default_domains', ['cs.AI', 'cs.LG'])

        # 创建单轮策略
        default_round = RoundKeywords(
            round_number=1,
            keywords=keywords if keywords else ['research', 'paper'],
            domains=default_domains,
            max_results=50,
            sort_by='relevance',
            rationale='Default strategy due to LLM failure'
        )

        return SearchStrategy(
            strategy_id=str(uuid.uuid4()),
            user_query=user_query,
            analysis='Fallback to default strategy',
            estimated_difficulty=0.5,
            rounds=[default_round],
            total_estimated_results=50
        )

    def _log_strategy_summary(self, strategy: SearchStrategy):
        """记录策略摘要"""
        logger.info("=" * 70)
        logger.info("Search Strategy Generated")
        logger.info("=" * 70)
        logger.info(f"Analysis: {strategy.analysis}")
        logger.info(f"Estimated Difficulty: {strategy.estimated_difficulty}")
        logger.info(f"Rounds: {len(strategy.rounds)}")
        logger.info("")

        for round_config in strategy.rounds:
            logger.info(f"Round {round_config.round_number}:")
            logger.info(f"  Keywords: {', '.join(round_config.keywords)}")
            if round_config.alternative_keywords:
                logger.info(f"  Alternative: {', '.join(round_config.alternative_keywords)}")
            if round_config.domains:
                logger.info(f"  Domains: {', '.join(round_config.domains)}")
            if round_config.time_range:
                logger.info(f"  Time range: {round_config.time_range}")
            logger.info(f"  Max results: {round_config.max_results}")
            logger.info(f"  Sort by: {round_config.sort_by}")
            logger.info(f"  Rationale: {round_config.rationale}")
            logger.info("")

        logger.info("=" * 70)

    async def generate_round_keywords(
        self,
        user_query: str,
        round_number: int,
        previous_results: Optional[list] = None
    ) -> RoundKeywords:
        """
        为特定轮次生成关键词

        Args:
            user_query: 原始用户查询
            round_number: 当前轮次
            previous_results: 之前轮次的结果（用于调整）

        Returns:
            RoundKeywords: 该轮次的关键词组合
        """
        # 这个方法可以用于动态调整后续轮次的关键词
        # 当前实现：从完整策略中获取
        strategy = await self.plan_search_strategy(user_query)

        for round_config in strategy.rounds:
            if round_config.round_number == round_number:
                return round_config

        # 如果没有找到，返回默认配置
        return RoundKeywords(
            round_number=round_number,
            keywords=['research'],
            domains=['cs.AI'],
            max_results=50,
            sort_by='relevance',
            rationale='Default round configuration'
        )
