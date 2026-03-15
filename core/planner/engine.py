"""
研究规划引擎

整合问题分析、策略生成、路径规划，提供统一的研究规划接口
"""
from typing import List, Optional
from loguru import logger

from .models import ResearchPlan, ProblemProfile, ResearchStrategy
from .problem_analyzer import ProblemAnalyzer
from .strategy_generator import StrategyGenerator
from .path_planner import PathPlanner


class ResearchPlanner:
    """
    研究规划引擎
    
    完整的研究规划流程：
    1. 问题分析 → 理解用户的研究问题
    2. 经验检索 → 搜索相关研究经验
    3. 策略生成 → 基于经验生成策略建议
    4. 路径规划 → 将策略转化为执行计划
    """
    
    def __init__(self, llm_client, search_engine=None):
        """
        初始化规划引擎
        
        Args:
            llm_client: LLM 客户端
            search_engine: 经验搜索引擎（可选）
        """
        self.llm_client = llm_client
        self.search_engine = search_engine
        
        # 初始化子模块
        self.problem_analyzer = ProblemAnalyzer(llm_client)
        self.strategy_generator = StrategyGenerator(llm_client)
        self.path_planner = PathPlanner(llm_client)
        
    async def create_research_plan(
        self,
        problem_statement: str,
        num_strategies: int = 3,
        select_strategy_index: int = 0
    ) -> ResearchPlan:
        """
        创建完整的研究计划
        
        Args:
            problem_statement: 研究问题描述
            num_strategies: 生成策略数量
            select_strategy_index: 选择第几个策略（0-based）
            
        Returns:
            完整的研究计划
        """
        logger.info("=" * 60)
        logger.info("Starting Research Planning Pipeline")
        logger.info("=" * 60)
        
        # Step 1: 问题分析
        logger.info("\n[Step 1/4] Analyzing problem...")
        problem_profile = await self.problem_analyzer.analyze(problem_statement)
        logger.info(f"Problem Type: {problem_profile.problem_type}")
        logger.info(f"Domain: {problem_profile.domain}")
        logger.info(f"Difficulty: {problem_profile.difficulty_level}")
        
        # Step 2: 检索相关经验
        logger.info("\n[Step 2/4] Retrieving relevant experiences...")
        relevant_experiences = await self._retrieve_experiences(problem_profile)
        logger.info(f"Found {len(relevant_experiences)} relevant experiences")
        
        # Step 3: 生成策略
        logger.info("\n[Step 3/4] Generating strategies...")
        strategies = await self.strategy_generator.generate_strategies(
            problem_profile,
            relevant_experiences
        )
        logger.info(f"Generated {len(strategies)} strategies")
        
        # 选择策略
        if select_strategy_index >= len(strategies):
            select_strategy_index = 0
        selected_strategy = strategies[select_strategy_index]
        logger.info(f"Selected Strategy: {selected_strategy.strategy_name}")
        logger.info(f"Suitability Score: {selected_strategy.suitability_score}")
        
        # Step 4: 创建执行计划
        logger.info("\n[Step 4/4] Creating execution plan...")
        plan = await self.path_planner.create_plan(
            problem_profile,
            selected_strategy,
            relevant_experiences
        )
        
        # 设置备选策略
        plan.alternative_strategies = [
            s for i, s in enumerate(strategies) if i != select_strategy_index
        ]
        
        logger.info("\n" + "=" * 60)
        logger.info("Research Planning Complete!")
        logger.info("=" * 60)
        logger.info(f"Plan ID: {plan.plan_id}")
        logger.info(f"Estimated Duration: {plan.estimated_duration_days} days")
        logger.info(f"Total Tasks: {sum(len(tasks) for tasks in plan.phases.values())}")
        logger.info(f"Milestones: {len(plan.milestones)}")
        logger.info(f"Risks Identified: {len(plan.risks)}")
        
        return plan
        
    async def _retrieve_experiences(self, problem_profile: ProblemProfile) -> List[dict]:
        """
        检索相关经验
        
        Args:
            problem_profile: 问题画像
            
        Returns:
            相关经验列表
        """
        if not self.search_engine:
            logger.warning("No search engine available, skipping experience retrieval")
            return []
            
        try:
            # 构建查询
            query_parts = [
                problem_profile.problem_type,
                problem_profile.domain
            ]
            query_parts.extend(problem_profile.keywords[:3])
            query = ' '.join(query_parts)
            
            # 执行搜索
            results = await self.search_engine.search(
                query=query,
                top_k=10
            )
            
            # 转换为字典列表
            experiences = []
            for result in results:
                experiences.append({
                    'id': result.experience_id,
                    'experience_type': result.experience_type.value,
                    'content': result.content,
                    'score': result.score,
                    'source_paper': result.source_paper_title
                })
                
            return experiences
            
        except Exception as e:
            logger.error(f"Experience retrieval failed: {e}")
            return []
            
    async def compare_strategies(
        self,
        problem_statement: str
    ) -> List[ResearchStrategy]:
        """
        仅生成并比较策略，不生成完整计划
        
        Args:
            problem_statement: 研究问题
            
        Returns:
            策略列表
        """
        # 分析问题
        problem_profile = await self.problem_analyzer.analyze(problem_statement)
        
        # 检索经验
        relevant_experiences = await self._retrieve_experiences(problem_profile)
        
        # 生成策略
        strategies = await self.strategy_generator.generate_strategies(
            problem_profile,
            relevant_experiences
        )
        
        return strategies
        
    def format_plan_summary(self, plan: ResearchPlan) -> str:
        """
        格式化计划摘要
        
        Args:
            plan: 研究计划
            
        Returns:
            格式化的摘要文本
        """
        lines = []
        lines.append("=" * 70)
        lines.append(f"研究计划: {plan.plan_name}")
        lines.append(f"计划ID: {plan.plan_id}")
        lines.append("=" * 70)
        
        lines.append(f"\n📋 研究问题:")
        lines.append(f"   {plan.original_problem}")
        
        lines.append(f"\n🎯 选定策略: {plan.selected_strategy.strategy_name}")
        lines.append(f"   适用性评分: {plan.selected_strategy.suitability_score:.2f}")
        lines.append(f"   描述: {plan.selected_strategy.description}")
        
        lines.append(f"\n📅 预估周期: {plan.estimated_duration_days} 天")
        
        lines.append(f"\n📊 任务分布:")
        for phase, tasks in plan.phases.items():
            if tasks:
                total_hours = sum(t.estimated_hours for t in tasks)
                lines.append(f"   {phase.value}: {len(tasks)} 个任务, {total_hours} 小时")
                
        lines.append(f"\n🎯 里程碑 ({len(plan.milestones)}):")
        for i, ms in enumerate(plan.milestones, 1):
            lines.append(f"   {i}. {ms.name}")
            lines.append(f"      交付物: {', '.join(ms.deliverables)}")
            
        lines.append(f"\n⚠️  风险 ({len(plan.risks)}):")
        for i, risk in enumerate(plan.risks[:5], 1):
            lines.append(f"   {i}. {risk.risk_description}")
            lines.append(f"      概率: {risk.likelihood:.1%}, 影响: {risk.impact:.1%}")
            
        lines.append(f"\n💡 关键挑战:")
        for challenge in plan.key_challenges[:3]:
            lines.append(f"   - {challenge}")
            
        lines.append("\n" + "=" * 70)
        
        return '\n'.join(lines)
