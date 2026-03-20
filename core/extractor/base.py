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

        # 重试配置
        self.max_retries = self.llm_config.get('max_retries', 3)
        self.retry_delay = self.llm_config.get('retry_delay', 1.0)

        # 初始化 LLM 客户端
        self._init_llm_client()
        
    def _init_llm_client(self):
        """初始化 LLM 客户端"""
        if self.provider == 'anthropic':
            api_key = self.llm_config.get('anthropic_api_key') or \
                     self.llm_config.get('api_key')
            base_url = self.llm_config.get('anthropic_base_url')
            if not api_key:
                raise ValueError("Anthropic API key not found")
            if base_url:
                self.client = anthropic.AsyncAnthropic(api_key=api_key, base_url=base_url)
                logger.debug(f"Initialized Anthropic client with custom base_url: {base_url}")
            else:
                self.client = anthropic.AsyncAnthropic(api_key=api_key)
                logger.debug("Initialized Anthropic client with default base_url")
        elif self.provider == 'openai':
            api_key = self.llm_config.get('openai_api_key') or \
                     self.llm_config.get('api_key')
            if not api_key:
                raise ValueError("OpenAI API key not found")
            self.client = openai.AsyncOpenAI(api_key=api_key)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    async def _call_llm_with_retry(
        self,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        带重试的 LLM 调用

        Args:
            prompt: 用户提示
            system_prompt: 系统提示

        Returns:
            LLM 响应文本
        """
        last_exception = None

        for attempt in range(self.max_retries):
            try:
                return await self._call_llm(prompt, system_prompt)
            except asyncio.TimeoutError as e:
                last_exception = e
                logger.warning(
                    f"LLM call timeout (attempt {attempt + 1}/{self.max_retries})"
                )
            except ConnectionError as e:
                last_exception = e
                logger.warning(
                    f"LLM connection error (attempt {attempt + 1}/{self.max_retries}): {e}"
                )
            except Exception as e:
                last_exception = e
                # 检查是否为可重试错误
                error_msg = str(e).lower()
                retriable_keywords = ['timeout', 'connection', 'network', 'rate limit', '503', '502']
                is_retriable = any(keyword in error_msg for keyword in retriable_keywords)

                if not is_retriable:
                    logger.error(f"Non-retriable error: {e}")
                    raise

                logger.warning(
                    f"LLM call failed (attempt {attempt + 1}/{self.max_retries}): {e}"
                )

            # 指数退避
            if attempt < self.max_retries - 1:
                wait_time = self.retry_delay * (2 ** attempt)
                logger.debug(f"Waiting {wait_time:.1f}s before retry...")
                await asyncio.sleep(wait_time)

        # 所有重试都失败
        logger.error(f"All {self.max_retries} retry attempts failed")
        raise last_exception

    async def _call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        调用 LLM

        Args:
            prompt: 用户提示
            system_prompt: 系统提示

        Returns:
            LLM 响应文本
        """
        # 记录 LLM 调用信息（DEBUG 级别）
        base_url = self.llm_config.get('anthropic_base_url', 'default')
        if self.provider == 'anthropic':
            logger.debug(f"LLM API Call - Provider: {self.provider}, Model: {self.model}, Base URL: {base_url}, Max tokens: {self.max_tokens}, Temperature: {self.temperature}")
        elif self.provider == 'openai':
            logger.debug(f"LLM API Call - Provider: {self.provider}, Model: {self.model}, Max tokens: {self.max_tokens}, Temperature: {self.temperature}")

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
        解析 LLM 返回的 JSON（增强版，支持多种格式）

        支持的格式：
        1. Markdown 代码块: ```json ... ```
        2. 纯 JSON: { ... }
        3. 带前缀的 JSON: JSON: { ... }
        4. 带标签的 JSON: json: { ... }

        Args:
            response: LLM 响应文本

        Returns:
            解析后的字典
        """
        import re

        if not response or not response.strip():
            logger.warning("Empty response received")
            return {}

        response = response.strip()

        # 尝试多种模式提取 JSON
        patterns = [
            r'```json\s*(\{.*?\})\s*```',      # ```json { ... }```
            r'```JSON\s*(\{.*?\})\s*```',      # ```JSON { ... }```
            r'```\s*(\{.*?\})\s*```',          # ``` { ... }```
            r'JSON\s*:\s*(\{.*?\})',           # JSON: { ... }
            r'json\s*:\s*(\{.*?\})',           # json: { ... }
        ]

        json_str = None
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                json_str = match.group(1)
                logger.debug(f"Found JSON using pattern: {pattern[:30]}...")
                break

        # 如果模式匹配失败，尝试找完整的 JSON 对象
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
            logger.warning("No valid JSON found in response")
            logger.debug(f"Response preview: {response[:200]}...")
            return {}

        # 解析 JSON
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.debug(f"Failed JSON string: {json_str[:200]}...")
            return {}

        # 验证数据结构
        if not isinstance(data, dict):
            logger.warning(f"JSON response is not a dictionary, got {type(data).__name__}")
            return {}

        logger.debug(f"Successfully parsed JSON with {len(data)} keys")
        return data

            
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
