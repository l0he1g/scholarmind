"""
问题分析模块

分析用户的研究问题，提取关键信息
"""
import json
from typing import Dict, List
from loguru import logger

from .models import ProblemProfile


class ProblemAnalyzer:
    """
    问题分析器
    
    使用 LLM 分析用户的研究问题，提取：
    - 问题类型
    - 所属领域
    - 难度评估
    - 关键词
    - 所需能力
    """
    
    PROBLEM_ANALYSIS_PROMPT = """You are an expert research advisor. Analyze the following research problem and extract key characteristics.

Research Problem: {problem_statement}

Please analyze this problem and provide:
1. Problem Type: What category does this problem belong to? (e.g., optimization, classification, generation, reasoning, system design, empirical study)
2. Domain: What field/area does this belong to? (e.g., natural language processing, computer vision, robotics, machine learning systems)
3. Difficulty Level: Rate from 0.0 to 1.0 (0=easy, 1=extremely difficult)
4. Keywords: List 5-10 key technical terms/concepts
5. Required Capabilities: What skills/resources are needed? (e.g., large-scale data, computational resources, domain expertise)

Return your analysis in JSON format:
{{
  "problem_type": "the type",
  "domain": "the domain",
  "difficulty_level": 0.6,
  "keywords": ["keyword1", "keyword2", ...],
  "required_capabilities": ["capability1", "capability2", ...]
}}

Guidelines:
- Be specific and technical in your analysis
- Consider both the technical challenges and resource requirements
- Think about what makes this problem difficult
"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
        
    async def analyze(self, problem_statement: str) -> ProblemProfile:
        """
        分析研究问题
        
        Args:
            problem_statement: 用户的研究问题描述
            
        Returns:
            问题画像
        """
        logger.info(f"Analyzing problem: {problem_statement[:100]}...")
        
        prompt = self.PROBLEM_ANALYSIS_PROMPT.format(
            problem_statement=problem_statement
        )
        
        try:
            # 调用 LLM
            response = await self.llm_client.generate(prompt)
            
            # 解析 JSON
            import re
            json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                json_str = response.strip()
                
            data = json.loads(json_str)
            
            return ProblemProfile(
                problem_statement=problem_statement,
                problem_type=data.get('problem_type', 'unknown'),
                domain=data.get('domain', 'unknown'),
                difficulty_level=data.get('difficulty_level', 0.5),
                keywords=data.get('keywords', []),
                required_capabilities=data.get('required_capabilities', [])
            )
            
        except Exception as e:
            logger.error(f"Problem analysis failed: {e}")
            # 返回默认分析
            return ProblemProfile(
                problem_statement=problem_statement,
                problem_type='unknown',
                domain='unknown',
                difficulty_level=0.5,
                keywords=[],
                required_capabilities=[]
            )
            
    def _extract_keywords_simple(self, text: str) -> List[str]:
        """简单关键词提取（作为后备）"""
        import re
        # 提取长度大于4的词
        words = re.findall(r'\b[A-Za-z]{5,}\b', text.lower())
        # 简单停用词过滤
        stopwords = {'study', 'research', 'using', 'based', 'approach', 'method'}
        return list(set([w for w in words if w not in stopwords]))[:10]
