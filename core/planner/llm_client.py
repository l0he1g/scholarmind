"""
LLM 客户端包装器

为规划引擎提供统一的 LLM 接口
"""
import os
from typing import Optional
from loguru import logger
import anthropic
import openai


class LLMClient:
    """
    LLM 客户端
    
    支持 Anthropic 和 OpenAI
    """
    
    def __init__(
        self,
        provider: str = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        self.provider = provider
        
        if provider == "anthropic":
            self.model = model or "claude-3-5-sonnet-20241022"
            self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            self.base_url = os.getenv("ANTHROPIC_BASE_URL")
            if not self.api_key:
                raise ValueError("Anthropic API key not found")
            if self.base_url:
                self.client = anthropic.AsyncAnthropic(api_key=self.api_key, base_url=self.base_url)
            else:
                self.client = anthropic.AsyncAnthropic(api_key=self.api_key)
            
        elif provider == "openai":
            self.model = model or "gpt-4"
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            self.base_url = os.getenv("OPENAI_BASE_URL")
            if not self.api_key:
                raise ValueError("OpenAI API key not found")
            if self.base_url:
                self.client = openai.AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            else:
                self.client = openai.AsyncOpenAI(api_key=self.api_key)
            
        else:
            raise ValueError(f"Unsupported provider: {provider}")
            
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096
    ) -> str:
        """
        生成文本

        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度
            max_tokens: 最大token数

        Returns:
            生成的文本
        """
        # 记录 LLM 调用信息（DEBUG 级别）
        if self.provider == "anthropic":
            base_url = self.base_url or "https://api.anthropic.com"
            logger.debug(f"LLM API Call - Provider: {self.provider}, Model: {self.model}, Base URL: {base_url}, Max tokens: {max_tokens}, Temperature: {temperature}")
        elif self.provider == "openai":
            logger.debug(f"LLM API Call - Provider: {self.provider}, Model: {self.model}, Max tokens: {max_tokens}, Temperature: {temperature}")

        if self.provider == "anthropic":
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=messages
            )
            return response.content[0].text
            
        else:  # openai
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = await self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=messages
            )
            return response.choices[0].message.content
