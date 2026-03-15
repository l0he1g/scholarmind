"""
LLM 经验抽取器

使用大语言模型从论文中抽取各类研究经验
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
from loguru import logger

from .base import BaseExtractor
from .models import (
    ExtractedExperiences,
    MethodologyExperience,
    ProblemDecompositionExperience,
    ExperimentDesignExperience,
    FailureExperience,
    DomainKnowledgeExperience,
    ReasoningPatternExperience,
    SubProblem, Metric, Baseline, ConceptNode, ReasoningStep,
    ExperienceType,
    ResearchExperience
)
from .prompts import (
    METHODOLOGY_EXTRACTION_PROMPT,
    PROBLEM_DECOMPOSITION_PROMPT,
    EXPERIMENT_DESIGN_PROMPT,
    FAILURE_EXPERIENCE_PROMPT,
    DOMAIN_KNOWLEDGE_PROMPT,
    REASONING_PATTERN_PROMPT
)


class LLMExtractor(BaseExtractor):
    """
    基于 LLM 的经验抽取器
    
    从论文中抽取以下经验：
    1. 研究方法论
    2. 问题分解模式
    3. 实验设计
    4. 失败经验
    5. 领域知识
    6. 推理模式
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.batch_size = config.get('batch', {}).get('batch_size', 5)
        self.max_concurrent = config.get('batch', {}).get('max_concurrent', 3)
        self.dimensions = config.get('dimensions', [
            'methodology', 'problem_decomposition', 'experiment_design',
            'limitations', 'related_work'
        ])
        
    async def extract(self, paper_content: Dict[str, str]) -> ExtractedExperiences:
        """
        从论文中抽取所有类型的经验
        
        Args:
            paper_content: 论文内容
            
        Returns:
            抽取的经验集合
        """
        paper_id = paper_content.get('paper_id', 'unknown')
        paper_title = paper_content.get('title', 'Unknown Title')
        
        logger.info(f"Extracting experiences from: {paper_title}")
        
        # 并行抽取各类经验
        results = await asyncio.gather(
            self._extract_methodology(paper_content),
            self._extract_problem_decomposition(paper_content),
            self._extract_experiment_design(paper_content),
            self._extract_failure_experiences(paper_content),
            self._extract_domain_knowledge(paper_content),
            self._extract_reasoning_patterns(paper_content),
            return_exceptions=True
        )
        
        # 构建结果
        experiences = ExtractedExperiences(
            paper_id=paper_id,
            paper_title=paper_title,
            methodology=results[0] if not isinstance(results[0], Exception) else None,
            problem_decomposition=results[1] if not isinstance(results[1], Exception) else None,
            experiment_design=results[2] if not isinstance(results[2], Exception) else None,
            failures=results[3] if not isinstance(results[3], Exception) else [],
            domain_knowledge=results[4] if not isinstance(results[4], Exception) else None,
            reasoning_patterns=results[5] if not isinstance(results[5], Exception) else []
        )
        
        # 统计
        exp_count = sum([
            1 if experiences.methodology else 0,
            1 if experiences.problem_decomposition else 0,
            1 if experiences.experiment_design else 0,
            len(experiences.failures),
            1 if experiences.domain_knowledge else 0,
            len(experiences.reasoning_patterns)
        ])
        experiences.total_experiences = exp_count
        
        logger.info(f"Extracted {exp_count} experiences from {paper_title}")
        
        return experiences
        
    async def _extract_methodology(
        self, 
        paper_content: Dict[str, str]
    ) -> Optional[MethodologyExperience]:
        """抽取研究方法论经验"""
        
        # 构建提示
        prompt = METHODOLOGY_EXTRACTION_PROMPT.format(
            title=paper_content.get('title', ''),
            abstract=paper_content.get('abstract', ''),
            methodology_section=paper_content.get('methodology', '')[:8000],
            introduction=paper_content.get('introduction', '')[:4000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            if not data:
                return None
                
            return MethodologyExperience(
                paradigm=data.get('paradigm', ''),
                method_name=data.get('method_name', ''),
                description=data.get('description', ''),
                innovation=data.get('innovation', ''),
                novelty_score=data.get('novelty_score', 0.5),
                components=data.get('components', []),
                applicable_domains=data.get('applicable_domains', []),
                applicable_problem_types=data.get('applicable_problem_types', []),
                assumptions=data.get('assumptions', []),
                limitations=data.get('limitations', []),
                advantages=data.get('advantages', []),
                disadvantages=data.get('disadvantages', []),
                reasoning=data.get('reasoning', '')
            )
            
        except Exception as e:
            logger.warning(f"Failed to extract methodology: {e}")
            return None
            
    async def _extract_problem_decomposition(
        self,
        paper_content: Dict[str, str]
    ) -> Optional[ProblemDecompositionExperience]:
        """抽取问题分解经验"""
        
        prompt = PROBLEM_DECOMPOSITION_PROMPT.format(
            title=paper_content.get('title', ''),
            abstract=paper_content.get('abstract', ''),
            introduction=paper_content.get('introduction', '')[:6000],
            methodology=paper_content.get('methodology', '')[:4000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            if not data or not data.get('original_problem'):
                return None
                
            # 解析子问题
            sub_problems = []
            for sp_data in data.get('sub_problems', []):
                sub_problems.append(SubProblem(
                    id=sp_data.get('id', f"sp_{len(sub_problems)}"),
                    description=sp_data.get('description', ''),
                    difficulty=sp_data.get('difficulty', 0.5),
                    dependencies=sp_data.get('dependencies', [])
                ))
                
            return ProblemDecompositionExperience(
                original_problem=data.get('original_problem', ''),
                problem_type=data.get('problem_type', ''),
                difficulty=data.get('difficulty', 0.5),
                decomposition_strategy=data.get('decomposition_strategy', ''),
                decomposition_logic=data.get('decomposition_logic', ''),
                sub_problems=sub_problems,
                pattern=data.get('pattern', ''),
                solution_order=data.get('solution_order', [])
            )
            
        except Exception as e:
            logger.warning(f"Failed to extract problem decomposition: {e}")
            return None
            
    async def _extract_experiment_design(
        self,
        paper_content: Dict[str, str]
    ) -> Optional[ExperimentDesignExperience]:
        """抽取实验设计经验"""
        
        prompt = EXPERIMENT_DESIGN_PROMPT.format(
            title=paper_content.get('title', ''),
            abstract=paper_content.get('abstract', ''),
            experiments_section=paper_content.get('experiments', '')[:8000],
            results_section=paper_content.get('results', '')[:4000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            if not data:
                return None
                
            # 解析指标
            metrics = []
            for m_data in data.get('metrics', []):
                metrics.append(Metric(
                    name=m_data.get('name', ''),
                    description=m_data.get('description', ''),
                    why_chosen=m_data.get('why_chosen', '')
                ))
                
            # 解析基线
            baselines = []
            for b_data in data.get('baselines', []):
                baselines.append(Baseline(
                    name=b_data.get('name', ''),
                    reason=b_data.get('reason', '')
                ))
                
            return ExperimentDesignExperience(
                objectives=data.get('objectives', []),
                datasets=data.get('datasets', []),
                dataset_selection_reason=data.get('dataset_selection_reason', ''),
                metrics=metrics,
                baselines=baselines,
                train_test_split=data.get('train_test_split'),
                hyperparameter_settings=data.get('hyperparameter_settings'),
                statistical_tests=data.get('statistical_tests', []),
                ablation_design=data.get('ablation_design')
            )
            
        except Exception as e:
            logger.warning(f"Failed to extract experiment design: {e}")
            return None
            
    async def _extract_failure_experiences(
        self,
        paper_content: Dict[str, str]
    ) -> List[FailureExperience]:
        """抽取失败经验"""
        
        prompt = FAILURE_EXPERIENCE_PROMPT.format(
            title=paper_content.get('title', ''),
            limitations=paper_content.get('limitations', '')[:4000],
            discussion=paper_content.get('discussion', '')[:4000],
            methodology=paper_content.get('methodology', '')[:4000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            failures = []
            for f_data in data.get('failures', []):
                failures.append(FailureExperience(
                    attempted_approach=f_data.get('attempted_approach', ''),
                    why_failed=f_data.get('why_failed', ''),
                    lessons_learned=f_data.get('lessons_learned', ''),
                    alternative_solution=f_data.get('alternative_solution')
                ))
                
            return failures
            
        except Exception as e:
            logger.warning(f"Failed to extract failure experiences: {e}")
            return []
            
    async def _extract_domain_knowledge(
        self,
        paper_content: Dict[str, str]
    ) -> Optional[DomainKnowledgeExperience]:
        """抽取领域知识"""
        
        prompt = DOMAIN_KNOWLEDGE_PROMPT.format(
            title=paper_content.get('title', ''),
            abstract=paper_content.get('abstract', ''),
            introduction=paper_content.get('introduction', '')[:4000],
            methodology=paper_content.get('methodology', '')[:4000],
            related_work=paper_content.get('related_work', '')[:3000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            if not data:
                return None
                
            # 解析概念
            concepts = []
            for c_data in data.get('key_concepts', []):
                concepts.append(ConceptNode(
                    concept=c_data.get('concept', ''),
                    definition=c_data.get('definition', ''),
                    importance=c_data.get('importance', 0.5),
                    related_concepts=c_data.get('related_concepts', [])
                ))
                
            return DomainKnowledgeExperience(
                domain=data.get('domain', ''),
                key_concepts=concepts,
                key_theorems=data.get('key_theorems', []),
                common_tools=data.get('common_tools', []),
                best_practices=data.get('best_practices', [])
            )
            
        except Exception as e:
            logger.warning(f"Failed to extract domain knowledge: {e}")
            return None
            
    async def _extract_reasoning_patterns(
        self,
        paper_content: Dict[str, str]
    ) -> List[ReasoningPatternExperience]:
        """抽取推理模式"""
        
        prompt = REASONING_PATTERN_PROMPT.format(
            title=paper_content.get('title', ''),
            abstract=paper_content.get('abstract', ''),
            introduction=paper_content.get('introduction', '')[:4000],
            methodology=paper_content.get('methodology', '')[:4000]
        )
        
        try:
            response = await self._call_llm(prompt)
            data = self._parse_json_response(response)
            
            patterns = []
            for p_data in data.get('patterns', []):
                # 解析步骤
                steps = []
                for s_data in p_data.get('steps', []):
                    steps.append(ReasoningStep(
                        step_number=s_data.get('step_number', len(steps) + 1),
                        description=s_data.get('description', ''),
                        rationale=s_data.get('rationale', '')
                    ))
                    
                patterns.append(ReasoningPatternExperience(
                    pattern_name=p_data.get('pattern_name', ''),
                    context=p_data.get('context', ''),
                    steps=steps,
                    key_insights=p_data.get('key_insights', [])
                ))
                
            return patterns
            
        except Exception as e:
            logger.warning(f"Failed to extract reasoning patterns: {e}")
            return []
