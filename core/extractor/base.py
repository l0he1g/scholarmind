"""
经验抽取器基类
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import json
import asyncio
from loguru import logger

import anthropic
import openai

from .models import (
    ResearchExperience, 
    ExtractedExperiences,
    MethodologyExperience,
    ProblemDecompositionExperience,
    ExperimentDesignExperience,
    FailureExperience,
    DomainKnowledgeExperience,
    ReasoningPatternExperience,
    ExperienceType
)


class BaseExtractor(ABC):
    """经验抽取器基类"""
    
    def __init__(self, config: dict):
        self.config = config
        self.llm_config = config.get('llm', {})
        self.provider = self.llm_config.get('provider', 'anthropic')
        self.model = self.llm_config.get('model', 'claude-3-5-sonnet-20241022')
        self.temperature = self.llm_config.get('temperature', 0.2)
        self.max_tokens = self.llm_config.get('max_tokens', 4096)
        
        # 初始化 LLM 客户端
        self._init_llm_client()
        
    def _init_llm_client(self):
        """初始化 LLM 客户端"""
        if self.provider == 'anthropic':
            api_key = self.llm_config.get('anthropic_api_key') or \
                     self.llm_config.get('api_key')
            if not api_key:
                raise ValueError("Anthropic API key not found")
            self.client = anthropic.Anthropic(api_key=api_key)
        elif self.provider == 'openai':
            api_key = self.llm_config.get('openai_api_key') or \
                     self.llm_config.get('api_key')
            if not api_key:
                raise ValueError("OpenAI API key not found")
            self.client = openai.AsyncOpenAI(api_key=api_key)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
            
    async def _call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        调用 LLM
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            
        Returns:
            LLM 响应文本
        """
        try:
            if self.provider == 'anthropic':
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                response = await self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=messages
                )
                return response.content[0].text
                
            elif self.provider == 'openai':
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                response = await self.client.chat.completions.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=messages
                )
                return response.choices[0].message.content
                
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            raise
            
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        解析 JSON 响应
        
        Args:
            response: LLM 响应文本
            
        Returns:
            解析后的字典
        """
        # 尝试提取 JSON 代码块
        import re
        
        # 匹配 ```json ... ``` 格式
        json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # 尝试直接解析整个响应
            json_str = response.strip()
            # 移除可能的前缀/后缀
            if json_str.startswith('{'):
                json_str = json_str
            else:
                # 尝试找 JSON 开始位置
                start_idx = json_str.find('{')
                end_idx = json_str.rfind('}')
                if start_idx != -1 and end_idx != -1:
                    json_str = json_str[start_idx:end_idx+1]
                    
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.debug(f"Response: {response[:500]}")
            return {}
            
    @abstractmethod
    async def extract(self, paper_content: Dict[str, str]) -> ExtractedExperiences:
        """
        从论文内容中抽取经验
        
        Args:
            paper_content: 论文内容字典
                {
                    'title': '论文标题',
                    'abstract': '摘要',
                    'introduction': '引言',
                    'related_work': '相关工作',
                    'methodology': '方法',
                    'experiments': '实验',
                    'results': '结果',
                    'discussion': '讨论',
                    'conclusion': '结论',
                    'limitations': '局限性',
                    'full_text': '全文'
                }
                
        Returns:
            抽取的经验集合
        """
        pass
