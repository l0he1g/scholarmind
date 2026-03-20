"""
配置加载模块
"""
import os
import yaml
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Dict, Any, List


class Config:
    """配置管理器"""
    
    _instance = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
        
    def __init__(self):
        if self._config is None:
            self._load_config()
            
    def _load_config(self):
        """加载配置文件"""
        config_path = Path(__file__).parent / 'settings.yaml'
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
            
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
            
        # 从环境变量覆盖敏感信息
        self._override_from_env()

    def _override_from_env(self):
        """从环境变量覆盖配置（改进版：使用安全的配置访问）"""
        # 使用 helper 方法安全设置配置
        self._set_config_from_env(
            ['kgraph', 'neo4j', 'password'],
            'NEO4J_PASSWORD'
        )

        self._set_config_from_env(
            ['extractor', 'llm', 'openai_api_key'],
            'OPENAI_API_KEY'
        )

        self._set_config_from_env(
            ['extractor', 'llm', 'anthropic_api_key'],
            'ANTHROPIC_API_KEY'
        )

        self._set_config_from_env(
            ['extractor', 'llm', 'anthropic_base_url'],
            'ANTHROPIC_BASE_URL'
        )

        # 搜索引擎的 API Key（用于向量嵌入）
        # 优先使用硅基流动 API Key，回退到 OpenAI API Key
        self._set_config_from_env(
            ['search', 'embedding', 'api_key'],
            'SILICONFLOW_API_KEY'
        )

        # 如果没有设置硅基流动 API Key，尝试使用 OpenAI API Key
        if 'search' not in self._config or 'embedding' not in self._config.get('search', {}) or 'api_key' not in self._config.get('search', {}).get('embedding', {}):
            self._set_config_from_env(
                ['search', 'embedding', 'api_key'],
                'OPENAI_API_KEY'
            )

    def _set_config_from_env(self, path: List[str], env_key: str):
        """
        安全地从环境变量设置配置

        Args:
            path: 配置路径，如 ['harvester', 'arxiv', 'max_results']
            env_key: 环境变量键名
        """
        if env_key not in os.environ:
            return

        value = os.environ[env_key]
        if not value:  # 跳过空值
            return

        # 安全地导航到目标位置
        current = self._config
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            elif not isinstance(current[key], dict):
                # 如果中间路径不是字典，创建新的字典
                current[key] = {}
            current = current[key]

        # 设置最终值
        current[path[-1]] = value

                
    def get(self, key: str, default=None) -> Any:
        """
        获取配置项（支持点号分隔的路径）
        
        Args:
            key: 配置键，如 'harvester.arxiv.max_results'
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
                
        return value
        
    def get_harvester_config(self) -> Dict[str, Any]:
        """获取采集器配置（智能采集）"""
        # 优先使用 intelligent_harvester 配置
        base_config = self._config.get('intelligent_harvester', {})

        # 回退到旧的 harvester 配置（用于向后兼容）
        if not base_config:
            base_config = self._config.get('harvester', {})

        return base_config

    def get_extractor_config(self) -> Dict[str, Any]:
        """获取抽取器配置"""
        return self._config.get('extractor', {})

    def get_search_config(self) -> Dict[str, Any]:
        """获取搜索引擎配置"""
        return self._config.get('search', {})

        # 合并 harvester 配置（用于基础采集）
        harvester_config = self._config.get('harvester', {})

        # 合并 LLM 配置（优先使用智能采集的配置）
        llm_config = base_config.get('llm', {})
        if not llm_config:
            # 回退到 extractor 的 LLM 配置
            extractor_config = self.get_extractor_config()
            llm_config = extractor_config.get('llm', {})

        # 构建完整配置
        return {
            **harvester_config,  # 包含 arxiv、storage 等配置
            **base_config,       # 包含 max_rounds 等配置
            'llm': llm_config    # LLM 配置
        }


# 全局配置实例
config = Config()
