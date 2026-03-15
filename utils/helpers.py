"""
工具函数模块
"""
import re
import hashlib
from typing import List
from datetime import datetime


def clean_text(text: str) -> str:
    """
    清理文本
    
    - 移除多余空白
    - 统一换行符
    - 移除特殊字符
    
    Args:
        text: 原始文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return ""
        
    # 统一换行符
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # 移除多余空白
    text = ' '.join(text.split())
    
    return text


def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """
    截断文本
    
    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀
        
    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, top_k: int = 10) -> List[str]:
    """
    提取关键词（简单实现）
    
    Args:
        text: 文本内容
        top_k: 返回关键词数量
        
    Returns:
        关键词列表
    """
    # 简单分词（实际项目中可使用更复杂的NLP方法）
    words = re.findall(r'\b[A-Za-z]{4,}\b', text.lower())
    
    # 停用词过滤
    stopwords = {
        'this', 'that', 'with', 'from', 'they', 'have', 'been',
        'their', 'were', 'are', 'will', 'would', 'could',
        'should', 'about', 'paper', 'study', 'research'
    }
    
    # 统计词频
    word_freq = {}
    for word in words:
        if word not in stopwords and not word.isdigit():
            word_freq[word] = word_freq.get(word, 0) + 1
            
    # 返回高频词
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, freq in sorted_words[:top_k]]


def calculate_similarity(text1: str, text2: str) -> float:
    """
    计算两段文本的相似度（简单Jaccard实现）
    
    Args:
        text1: 文本1
        text2: 文本2
        
    Returns:
        相似度分数 (0-1)
    """
    set1 = set(text1.lower().split())
    set2 = set(text2.lower().split())
    
    if not set1 or not set2:
        return 0.0
        
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    
    return len(intersection) / len(union)


def generate_id(text: str) -> str:
    """
    生成文本的哈希ID
    
    Args:
        text: 输入文本
        
    Returns:
        哈希ID
    """
    return hashlib.md5(text.encode('utf-8')).hexdigest()[:12]


def format_datetime(dt: datetime) -> str:
    """
    格式化日期时间
    
    Args:
        dt: datetime对象
        
    Returns:
        格式化字符串
    """
    if dt is None:
        return "N/A"
    return dt.strftime("%Y-%m-%d %H:%M")


def merge_dicts(dict1: dict, dict2: dict) -> dict:
    """
    递归合并两个字典
    
    Args:
        dict1: 基础字典
        dict2: 合并字典
        
    Returns:
        合并后的字典
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
            
    return result
