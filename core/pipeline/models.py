"""
Enhanced result data models for pipeline phases.

Provides structured data models for tracking detailed results from each pipeline phase.
"""
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class HarvestResult(BaseModel):
    """Enhanced harvest phase result

    Contains detailed information about paper collection including quality statistics,
    source distribution, and query parameters.
    """
    success: bool
    num_papers: int
    query: Dict[str, Any] = Field(default_factory=dict)
    source_distribution: Dict[str, int] = Field(default_factory=dict)
    quality_stats: Dict[str, Any] = Field(default_factory=dict)
    time_elapsed: float = 0.0
    metadata_file: str = ""

    # Optional list of papers for further processing
    papers: List[Any] = Field(default_factory=list)


class ExtractionResult(BaseModel):
    """Enhanced extraction phase result

    Contains detailed information about LLM-based experience extraction including
    LLM usage statistics, experience breakdown by type, and processing metrics.
    """
    success: bool
    papers_processed: int = 0
    papers_successful: int = 0
    papers_failed: int = 0
    num_experiences: int = 0
    experience_breakdown: Dict[str, int] = Field(default_factory=dict)
    llm_stats: Dict[str, Any] = Field(default_factory=dict)
    processing_time: float = 0.0
    avg_time_per_paper: float = 0.0
    output_dir: str = ""

    # Optional list of experiences for further processing
    experiences: List[Any] = Field(default_factory=list)


class SearchResult(BaseModel):
    """Enhanced search/indexing phase result

    Contains detailed information about experience indexing including index statistics,
    experience breakdown, and search engine configuration.
    """
    success: bool
    num_indexed: int = 0
    indexing_config: Dict[str, Any] = Field(default_factory=dict)
    experience_stats: Dict[str, Any] = Field(default_factory=dict)
    search_engine_stats: Dict[str, Any] = Field(default_factory=dict)
    index_file: str = ""
    time_elapsed: float = 0.0

    # Optional search engine instance for further use
    search_engine: Optional[Any] = None


class PlanningResult(BaseModel):
    """Enhanced planning phase result

    Contains detailed information about research plan generation including
    problem analysis, strategy selection, and execution plan details.
    """
    success: bool
    plan_id: str = ""
    plan_name: str = ""
    problem: str = ""
    problem_analysis: Dict[str, Any] = Field(default_factory=dict)
    strategy: Dict[str, Any] = Field(default_factory=dict)
    execution_plan: Dict[str, Any] = Field(default_factory=dict)
    experiences_used: int = 0
    alternative_strategies: int = 0
    plan_file: str = ""
    time_elapsed: float = 0.0

    # Optional plan object for further use
    plan: Optional[Any] = None


class EvolutionResult(BaseModel):
    """Enhanced evolution phase result

    Contains detailed information about evolution system setup including
    configuration, capabilities, and storage locations.
    """
    success: bool
    config: Dict[str, Any] = Field(default_factory=dict)
    initial_state: Dict[str, Any] = Field(default_factory=dict)
    capabilities: Dict[str, bool] = Field(default_factory=dict)
    storage: Dict[str, str] = Field(default_factory=dict)
    time_elapsed: float = 0.0

    # Optional evolver instance for further use
    evolver: Optional[Any] = None
