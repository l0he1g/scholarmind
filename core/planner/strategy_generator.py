"""
策略生成模块

基于搜索到的经验，生成研究策略建议
"""
import json
from typing import List, Dict
from loguru import logger

from .models import ResearchStrategy, ProblemProfile


class StrategyGenerator:
    """
    策略生成器
    
    基于：
    1. 问题分析结果
    2. 搜索到的相关经验
    
    生成研究策略建议
    """
    
    STRATEGY_GENERATION_PROMPT = """You are an expert research strategist. Based on the problem analysis and similar past research experiences, recommend the best research strategy.

## Problem to Solve

Problem Statement: {problem_statement}

Problem Type: {problem_type}
Domain: {domain}
Difficulty: {difficulty_level}/1.0
Keywords: {keywords}
Required Capabilities: {required_capabilities}

## Reference Experiences (Past Research)

{experiences_text}

## Your Task

Recommend 3 research strategies for this problem. For each strategy:

1. Strategy Name: A clear, descriptive name
2. Description: 2-3 sentences explaining the approach
3. Suitability Score: 0.0-1.0 how well this fits the problem
4. Confidence: 0.0-1.0 your confidence in this recommendation
5. Reasoning: Why is this strategy suitable?
6. Expected Advantages: What benefits does this approach offer?
7. Potential Risks: What could go wrong?

Return your recommendations in JSON format:
{{
  "strategies": [
    {{
      "strategy_name": "Strategy Name",
      "description": "Description of the approach...",
      "suitability_score": 0.85,
      "confidence": 0.80,
      "reasoning": "This strategy is suitable because...",
      "expected_advantages": ["advantage 1", "advantage 2"],
      "potential_risks": ["risk 1", "risk 2"]
    }}
  ],
  "recommended_strategy_index": 0
}}

Guidelines:
- Learn from the reference experiences - what worked in similar problems?
- Consider the problem's unique characteristics
- Be realistic about advantages and risks
- The top strategy should be the most promising one
"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
        
    async def generate_strategies(
        self,
        problem_profile: ProblemProfile,
        relevant_experiences: List[Dict]
    ) -> List[ResearchStrategy]:
        """
        生成研究策略
        
        Args:
            problem_profile: 问题画像
            relevant_experiences: 相关的研究经验
            
        Returns:
            策略列表
        """
        logger.info(f"Generating strategies for problem type: {problem_profile.problem_type}")
        
        # 构建经验文本
        experiences_text = self._format_experiences(relevant_experiences)
        
        # 构建 Prompt
        prompt = self.STRATEGY_GENERATION_PROMPT.format(
            problem_statement=problem_profile.problem_statement,
            problem_type=problem_profile.problem_type,
            domain=problem_profile.domain,
            difficulty_level=problem_profile.difficulty_level,
            keywords=', '.join(problem_profile.keywords),
            required_capabilities=', '.join(problem_profile.required_capabilities),
            experiences_text=experiences_text
        )
        
        try:
            response = await self.llm_client.generate(prompt)
            
            # 解析 JSON
            import re
            json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                json_str = response.strip()
                
            data = json.loads(json_str)
            
            # 构建策略对象
            strategies = []
            for i, strat_data in enumerate(data.get('strategies', [])):
                strategy = ResearchStrategy(
                    strategy_name=strat_data.get('strategy_name', f'Strategy {i+1}'),
                    description=strat_data.get('description', ''),
                    suitability_score=strat_data.get('suitability_score', 0.5),
                    confidence=strat_data.get('confidence', 0.5),
                    based_on_experiences=[exp['id'] for exp in relevant_experiences[:3]],
                    reasoning=strat_data.get('reasoning', ''),
                    expected_advantages=strat_data.get('expected_advantages', []),
                    potential_risks=strat_data.get('potential_risks', [])
                )
                strategies.append(strategy)
                
            logger.info(f"Generated {len(strategies)} strategies")
            return strategies
            
        except Exception as e:
            logger.error(f"Strategy generation failed: {e}")
            # 返回默认策略
            return [self._create_default_strategy(problem_profile)]
            
    def _format_experiences(self, experiences: List[Dict]) -> str:
        """格式化经验为文本"""
        if not experiences:
            return "No specific past experiences available. Draw from general knowledge."
            
        formatted = []
        for i, exp in enumerate(experiences[:5], 1):  # 最多取5条
            exp_type = exp.get('experience_type', 'unknown')
            content = exp.get('content', {})
            
            text = f"Experience {i} ({exp_type}):\n"
            
            if exp_type == 'methodology':
                text += f"  Method: {content.get('method_name', 'N/A')}\n"
                text += f"  Innovation: {content.get('innovation', 'N/A')[:150]}...\n"
                text += f"  Applicable to: {', '.join(content.get('applicable_problem_types', [])[:3])}\n"
            elif exp_type == 'problem_decomposition':
                text += f"  Problem: {content.get('original_problem', 'N/A')[:100]}...\n"
                text += f"  Strategy: {content.get('decomposition_strategy', 'N/A')}\n"
            elif exp_type == 'experiment_design':
                text += f"  Objectives: {', '.join(content.get('objectives', [])[:2])}\n"
                text += f"  Datasets: {', '.join(content.get('datasets', [])[:3])}\n"
                
            formatted.append(text)
            
        return '\n'.join(formatted)
        
    def _create_default_strategy(self, problem_profile: ProblemProfile) -> ResearchStrategy:
        """创建默认策略"""
        return ResearchStrategy(
            strategy_name=f"Standard {problem_profile.problem_type} Approach",
            description=f"Apply standard methods for {problem_profile.problem_type} problems in {problem_profile.domain}",
            suitability_score=0.5,
            confidence=0.5,
            based_on_experiences=[],
            reasoning="Default strategy when specific experiences are not available",
            expected_advantages=["Well-understood approach", "Lower risk"],
            potential_risks=["May not be optimal for this specific problem"]
        )
