"""
配置加载模块
"""
import os
import yaml
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Dict, Any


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
        """从环境变量覆盖配置"""
        # Semantic Scholar API Key
        if 'S2_API_KEY' in os.environ:
            self._config['harvester']['semantic_scholar']['api_key'] = \
                os.environ['S2_API_KEY']
                
        # Neo4j 密码
        if 'NEO4J_PASSWORD' in os.environ:
            self._config['kgraph']['neo4j']['password'] = \
                os.environ['NEO4J_PASSWORD']
                
        # LLM API Keys
        if 'OPENAI_API_KEY' in os.environ:
            if 'llm' not in self._config.get('extractor', {}):
                self._config['extractor']['llm'] = {}
            self._config['extractor']['llm']['openai_api_key'] = \
                os.environ['OPENAI_API_KEY']
                
        if 'ANTHROPIC_API_KEY' in os.environ:
            if 'llm' not in self._config.get('extractor', {}):
                self._config['extractor']['llm'] = {}
            self._config['extractor']['llm']['anthropic_api_key'] = \
                os.environ['ANTHROPIC_API_KEY']
                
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
        """获取采集器配置"""
        return self._config.get('harvester', {})
        
    def get_extractor_config(self) -> Dict[str, Any]:
        """获取抽取器配置"""
        return self._config.get('extractor', {})
        
    def get_kgraph_config(self) -> Dict[str, Any]:
        """获取知识图谱配置"""
        return self._config.get('kgraph', {})
        
    def get_planner_config(self) -> Dict[str, Any]:
        """获取规划器配置"""
        return self._config.get('planner', {})
        
    def get_evolver_config(self) -> Dict[str, Any]:
        """获取进化器配置"""
        return self._config.get('evolver', {})


# 全局配置实例
config = Config()
