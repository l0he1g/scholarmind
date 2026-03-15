"""
路径规划模块

将选定的研究策略转化为具体的执行计划
"""
import json
import uuid
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger

from .models import (
    ResearchPlan, ResearchPhase, SubTask, Milestone,
    ResourceRequirement, RiskAssessment, ResearchStrategy,
    ProblemProfile
)


class PathPlanner:
    """
    路径规划器
    
    基于选定的策略，生成：
    - 分阶段任务列表
    - 里程碑
    - 资源需求
    - 风险评估
    """
    
    PATH_PLANNING_PROMPT = """You are an expert project planner for research projects. Create a detailed execution plan based on the selected strategy.

## Research Problem

{problem_statement}

## Selected Strategy

Strategy: {strategy_name}
Description: {strategy_description}
Reasoning: {strategy_reasoning}

## Reference Experiences

{experiences_text}

## Your Task

Create a detailed research execution plan with the following components:

### 1. Problem Breakdown
Explain how to decompose this problem into manageable parts.

### 2. Phase-by-Phase Tasks
For each phase, provide specific tasks:
- **Problem Analysis**: Understanding the problem deeply
- **Literature Review**: Surveying related work
- **Methodology**: Designing the approach
- **Experiment**: Implementation and execution
- **Evaluation**: Testing and validation
- **Writing**: Documentation and paper writing

For each task, specify:
- Task name
- Description
- Estimated hours
- Dependencies (which tasks must be completed first)
- Completion criteria

### 3. Milestones
Define 3-5 key milestones with deliverables.

### 4. Resource Requirements
- GPU/CPU hours needed
- Storage requirements
- Required datasets
- Skills needed
- Team size

### 5. Risk Assessment
Identify 3-5 potential risks with mitigation strategies.

### 6. Timeline Estimate
Estimated total duration in days.

Return your plan in JSON format:
{{
  "problem_breakdown": "explanation...",
  "key_challenges": ["challenge1", "challenge2"],
  "success_criteria": ["criterion1", "criterion2"],
  "phases": {{
    "problem_analysis": [{{"name": "Task name", "description": "...", "estimated_hours": 8, "dependencies": [], "completion_criteria": "..."}}],
    "literature_review": [...],
    "methodology": [...],
    "experiment": [...],
    "evaluation": [...],
    "writing": [...]
  }},
  "milestones": [
    {{"name": "Milestone 1", "description": "...", "deliverables": ["deliverable1"]}}
  ],
  "resources": {{
    "gpu_hours": 100,
    "cpu_hours": 200,
    "storage_gb": 500,
    "datasets": ["dataset1"],
    "required_skills": ["skill1"],
    "suggested_team_size": 2
  }},
  "risks": [
    {{"description": "Risk description", "likelihood": 0.3, "impact": 0.7, "mitigation_strategy": "...", "contingency_plan": "..."}}
  ],
  "estimated_duration_days": 90
}}
"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
        
    async def create_plan(
        self,
        problem_profile: ProblemProfile,
        selected_strategy: ResearchStrategy,
        relevant_experiences: List[Dict]
    ) -> ResearchPlan:
        """
        创建研究计划
        
        Args:
            problem_profile: 问题画像
            selected_strategy: 选定的策略
            relevant_experiences: 相关经验
            
        Returns:
            研究计划
        """
        logger.info(f"Creating plan for strategy: {selected_strategy.strategy_name}")
        
        # 构建 Prompt
        prompt = self.PATH_PLANNING_PROMPT.format(
            problem_statement=problem_profile.problem_statement,
            strategy_name=selected_strategy.strategy_name,
            strategy_description=selected_strategy.description,
            strategy_reasoning=selected_strategy.reasoning,
            experiences_text=self._format_experiences(relevant_experiences)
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
            
            # 构建计划对象
            plan = await self._build_plan_from_data(
                data, problem_profile, selected_strategy, relevant_experiences
            )
            
            logger.info(f"Created plan with {len(plan.phases)} phases, {sum(len(tasks) for tasks in plan.phases.values())} tasks")
            return plan
            
        except Exception as e:
            logger.error(f"Plan creation failed: {e}")
            import traceback
            traceback.print_exc()
            return self._create_default_plan(problem_profile, selected_strategy)
            
    async def _build_plan_from_data(
        self,
        data: Dict,
        problem_profile: ProblemProfile,
        strategy: ResearchStrategy,
        experiences: List[Dict]
    ) -> ResearchPlan:
        """从解析的数据构建计划对象"""
        
        # 构建任务
        phases = {}
        phase_mapping = {
            'problem_analysis': ResearchPhase.PROBLEM_ANALYSIS,
            'literature_review': ResearchPhase.LITERATURE_REVIEW,
            'methodology': ResearchPhase.METHODOLOGY,
            'experiment': ResearchPhase.EXPERIMENT,
            'evaluation': ResearchPhase.EVALUATION,
            'writing': ResearchPhase.WRITING
        }
        
        for phase_key, phase_enum in phase_mapping.items():
            tasks_data = data.get('phases', {}).get(phase_key, [])
            tasks = []
            for i, task_data in enumerate(tasks_data):
                task = SubTask(
                    task_id=f"{phase_key}_{i}",
                    name=task_data.get('name', f'Task {i+1}'),
                    description=task_data.get('description', ''),
                    phase=phase_enum,
                    dependencies=task_data.get('dependencies', []),
                    estimated_hours=task_data.get('estimated_hours', 8),
                    completion_criteria=task_data.get('completion_criteria', 'Task completed')
                )
                tasks.append(task)
            phases[phase_enum] = tasks
            
        # 构建里程碑
        milestones = []
        for i, ms_data in enumerate(data.get('milestones', [])):
            milestone = Milestone(
                milestone_id=f"milestone_{i}",
                name=ms_data.get('name', f'Milestone {i+1}'),
                description=ms_data.get('description', ''),
                deliverables=ms_data.get('deliverables', [])
            )
            milestones.append(milestone)
            
        # 构建资源需求
        resources_data = data.get('resources', {})
        resources = ResourceRequirement(
            gpu_hours=resources_data.get('gpu_hours', 0),
            cpu_hours=resources_data.get('cpu_hours', 0),
            storage_gb=resources_data.get('storage_gb', 0),
            datasets=resources_data.get('datasets', []),
            required_skills=resources_data.get('required_skills', []),
            suggested_team_size=resources_data.get('suggested_team_size', 1)
        )
        
        # 构建风险评估
        risks = []
        for i, risk_data in enumerate(data.get('risks', [])):
            likelihood = risk_data.get('likelihood', 0.5)
            impact = risk_data.get('impact', 0.5)
            risk = RiskAssessment(
                risk_id=f"risk_{i}",
                risk_description=risk_data.get('description', ''),
                likelihood=likelihood,
                impact=impact,
                risk_score=likelihood * impact,
                mitigation_strategy=risk_data.get('mitigation_strategy', ''),
                contingency_plan=risk_data.get('contingency_plan', '')
            )
            risks.append(risk)
            
        # 创建计划
        plan = ResearchPlan(
            plan_id=str(uuid.uuid4())[:8],
            plan_name=f"Research Plan: {problem_profile.problem_type}",
            original_problem=problem_profile.problem_statement,
            problem_breakdown=data.get('problem_breakdown', ''),
            key_challenges=data.get('key_challenges', []),
            success_criteria=data.get('success_criteria', []),
            selected_strategy=strategy,
            alternative_strategies=[],
            phases=phases,
            milestones=milestones,
            estimated_duration_days=data.get('estimated_duration_days', 90),
            resource_requirement=resources,
            risks=risks,
            based_on_experiences=[exp.get('id') for exp in experiences]
        )
        
        return plan
        
    def _format_experiences(self, experiences: List[Dict]) -> str:
        """格式化经验文本"""
        if not experiences:
            return "No specific experiences available."
            
        formatted = []
        for exp in experiences[:3]:
            text = f"- {exp.get('experience_type', 'unknown')}: "
            content = exp.get('content', {})
            if 'method_name' in content:
                text += content['method_name']
            elif 'original_problem' in content:
                text += content['original_problem'][:50]
            formatted.append(text)
            
        return '\n'.join(formatted)
        
    def _create_default_plan(
        self,
        problem_profile: ProblemProfile,
        strategy: ResearchStrategy
    ) -> ResearchPlan:
        """创建默认计划"""
        return ResearchPlan(
            plan_id=str(uuid.uuid4())[:8],
            plan_name=f"Default Plan: {problem_profile.problem_type}",
            original_problem=problem_profile.problem_statement,
            problem_breakdown="Problem needs to be analyzed in detail",
            selected_strategy=strategy,
            phases={
                ResearchPhase.PROBLEM_ANALYSIS: [
                    SubTask(
                        task_id="pa_1",
                        name="Understand the problem",
                        description="Deeply understand the research problem",
                        phase=ResearchPhase.PROBLEM_ANALYSIS,
                        estimated_hours=16,
                        completion_criteria="Problem clearly defined"
                    )
                ]
            },
            milestones=[],
            estimated_duration_days=90,
            resource_requirement=ResourceRequirement(),
            risks=[]
        )
