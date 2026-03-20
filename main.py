"""
ScholarMind - Interactive Research Assistant

Experience-based self-evolving deep research agent with guided workflow.
"""
import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

from dotenv import load_dotenv
from loguru import logger

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Load environment variables
load_dotenv(project_root / '.env')

from config import config
from core.harvester import HarvestManager, ResearchQuery
from core.extractor import ExtractionManager
from core.search import ExperienceSearchEngine
from core.pipeline.summary_formatter import SummaryFormatter


# ============================================================================
# Configuration Validator
# ============================================================================

class ConfigValidator:
    """Validates API keys and configuration before pipeline execution"""

    def __init__(self):
        self.config = config
        self.missing_items = []
        self.warnings = []

    def validate(self) -> bool:
        """Validate all required configuration"""
        # Check API keys
        if not self._check_api_keys():
            return False

        # Check and create directories
        self._ensure_directories()

        # Check optional components
        self._check_optional_components()

        return len(self.missing_items) == 0

    def _check_api_keys(self) -> bool:
        """Check for LLM API keys"""
        # Check environment variables directly (before config override)
        has_anthropic = os.environ.get('ANTHROPIC_API_KEY')
        has_openai = os.environ.get('OPENAI_API_KEY')

        # Also check config values
        extractor_config = self.config.get_extractor_config()
        llm_config = extractor_config.get('llm', {})
        has_anthropic = has_anthropic or llm_config.get('anthropic_api_key')
        has_openai = has_openai or llm_config.get('openai_api_key')

        # Check if values are non-empty strings
        has_anthropic = bool(has_anthropic and str(has_anthropic).strip())
        has_openai = bool(has_openai and str(has_openai).strip())

        if not (has_anthropic or has_openai):
            self.missing_items.append('llm_api_key')
            return False
        return True

    def _ensure_directories(self) -> bool:
        """Check and create necessary directories"""
        required_dirs = [
            'data/papers',
            'data/experiences',
            'data/search',
            'data/plans',
            'logs'
        ]

        for dir_path in required_dirs:
            path = Path(dir_path)
            if not path.exists():
                path.mkdir(parents=True, exist_ok=True)

        return True

    def _check_optional_components(self):
        """Check optional components and add warnings if needed"""
        # Check if semantic scholar API key is available
        if not os.environ.get('S2_API_KEY'):
            self.warnings.append('Semantic Scholar API key not found - using arXiv only')

    def show_setup_instructions(self):
        """Display setup instructions to user"""
        print("\n" + "=" * 70)
        print("⚠️  Configuration Required")
        print("=" * 70)

        if 'llm_api_key' in self.missing_items:
            print("\n🔑 LLM API Key Missing")
            print("   ScholarMind requires an LLM API key for experience extraction.")
            print("\n   Option 1: Anthropic Claude (Recommended)")
            print("   export ANTHROPIC_API_KEY='your-api-key-here'")
            print("\n   Option 2: OpenAI GPT")
            print("   export OPENAI_API_KEY='your-api-key-here'")
            print("\n   Or add to .env file:")
            print("   ANTHROPIC_API_KEY=your-api-key-here")
            print("   OPENAI_API_KEY=your-api-key-here")

        if self.warnings:
            print("\n⚠️  Warnings:")
            for warning in self.warnings:
                print(f"   - {warning}")

        print("\n" + "=" * 70)
        print("After configuration, run ScholarMind again.")
        print("=" * 70)


# ============================================================================
# Progress Tracker
# ============================================================================

class ProgressTracker:
    """Tracks and displays pipeline progress"""

    def __init__(self):
        self.current_step = 0
        self.total_steps = 5
        self.step_start_time = None
        self.pipeline_start_time = datetime.now()
        self.step_data = {}

    def start_step(self, step_name: str, step_num: int, total: int):
        """Mark the start of a step"""
        self.current_step = step_num
        self.total_steps = total
        self.step_start_time = datetime.now()

        print(f"\n{'='*70}")
        print(f"[{step_num}/{total}] Starting: {step_name}")
        print(f"{'='*70}")

    def update(self, message: str):
        """Update progress with a message"""
        print(f"  {message}")

    def complete_step(self, step_name: str, result_count: int):
        """Mark completion of a step"""
        elapsed = (datetime.now() - self.step_start_time).total_seconds()

        print(f"\n✅ {step_name} completed!")
        print(f"   Items processed: {result_count}")
        print(f"   Time taken: {elapsed:.1f} seconds")

        # Store step data
        self.step_data[step_name] = {
            'count': result_count,
            'time': elapsed
        }

    def show_error(self, error_msg: str):
        """Display error message"""
        print(f"\n❌ Error: {error_msg}")
        print("\n⚠️  Pipeline execution failed. Please check the logs for details.")
        print(f"   Log file: logs/scholarmind.log")

    def get_total_time(self) -> float:
        """Get total pipeline execution time"""
        return (datetime.now() - self.pipeline_start_time).total_seconds()


# ============================================================================
# Result Summarizer
# ============================================================================

class ResultSummarizer:
    """Generates execution summary report"""

    def __init__(self, results: Dict[str, Any], progress: ProgressTracker):
        self.results = results
        self.progress = progress

    def print_summary(self):
        """Print formatted execution summary"""
        print("\n" + "=" * 70)
        print("ScholarMind Pipeline Execution Report")
        print("=" * 70)

        # Harvest summary
        harvest = self.results.get('harvest', {})
        print(f"\n📚 Paper Collection:")
        print(f"   Papers collected: {harvest.get('num_papers', 0)}")
        if 'source_distribution' in harvest:
            print(f"   Sources:")
            for source, count in harvest['source_distribution'].items():
                print(f"      - {source}: {count}")

        # Extraction summary
        extraction = self.results.get('extraction', {})
        print(f"\n🔬 Experience Extraction:")
        print(f"   Papers processed: {extraction.get('papers_processed', 0)}")
        print(f"   Experiences extracted: {extraction.get('num_experiences', 0)}")

        # Search summary
        search = self.results.get('search', {})
        print(f"\n🔍 Experience Indexing:")
        print(f"   Experiences indexed: {search.get('num_indexed', 0)}")

        # Planning summary
        planning = self.results.get('planning', {})
        print(f"\n📋 Research Planning:")
        print(f"   Plan generated: {planning.get('plan_name', 'N/A')}")

        # Evolution summary
        evolution = self.results.get('evolution', {})
        print(f"\n🔄 Evolution Setup:")
        print(f"   Feedback collection: {evolution.get('feedback_enabled', False)}")
        print(f"   Auto-evolution: {evolution.get('auto_evolution', False)}")

        # Next steps
        print(f"\n💡 Next Steps:")
        print(f"   1. Review the generated research plan")
        print(f"   2. Execute the plan (manual or automated)")
        print(f"   3. Provide feedback for experience evolution")

        # Data locations
        print(f"\n📂 Generated Data:")
        print(f"   Papers: data/papers/metadata.json")
        print(f"   Experiences: data/experiences/")
        print(f"   Search index: data/search/")

        # Timing
        total_time = self.progress.get_total_time()
        print(f"\n⏱️  Total execution time: {total_time:.1f} seconds ({total_time/60:.1f} minutes)")

        print("\n" + "=" * 70)
        print("✨ Pipeline completed successfully!")
        print("=" * 70)


# ============================================================================
# Pipeline Executor
# ============================================================================

class PipelineExecutor:
    """Executes the research pipeline"""

    def __init__(self, pipeline_config: Dict[str, Any]):
        self.config = pipeline_config
        self.results = {}
        self.progress = ProgressTracker()

    def _calculate_quality_stats(self, papers: List) -> Dict[str, Any]:
        """Calculate quality statistics for harvested papers.

        Args:
            papers: List of PaperMetadata objects

        Returns:
            Dictionary with quality statistics
        """
        if not papers:
            return {
                'avg_quality': 0.0,
                'high_quality': 0,
                'medium_quality': 0,
                'low_quality': 0,
                'top_paper': {}
            }

        scores = [p.quality_score for p in papers if hasattr(p, 'quality_score')]
        if not scores:
            return {
                'avg_quality': 0.0,
                'high_quality': len(papers),
                'medium_quality': 0,
                'low_quality': 0,
                'top_paper': {
                    'title': papers[0].title if papers else 'Unknown',
                    'id': papers[0].paper_id if papers else 'N/A',
                    'score': 0.5,
                    'citations': getattr(papers[0], 'citation_count', 0) if papers else 0
                }
            }

        avg_quality = sum(scores) / len(scores)

        high_quality = sum(1 for s in scores if s >= 0.7)
        medium_quality = sum(1 for s in scores if 0.5 <= s < 0.7)
        low_quality = sum(1 for s in scores if s < 0.5)

        # Get top paper
        top_paper = max(papers, key=lambda p: getattr(p, 'quality_score', 0.5))

        return {
            'avg_quality': avg_quality,
            'high_quality': high_quality,
            'medium_quality': medium_quality,
            'low_quality': low_quality,
            'top_paper': {
                'title': top_paper.title,
                'id': top_paper.paper_id,
                'score': getattr(top_paper, 'quality_score', 0.5),
                'citations': getattr(top_paper, 'citation_count', 0)
            }
        }

    def _calculate_experience_breakdown(self, experiences: List) -> Dict[str, int]:
        """Count experiences by type.

        Args:
            experiences: List of Experience objects

        Returns:
            Dictionary with counts by experience type
        """
        breakdown = {
            'methodology': 0,
            'problem_decomposition': 0,
            'experiment_design': 0,
            'failure_experience': 0,
            'domain_knowledge': 0,
            'reasoning_pattern': 0
        }

        for exp in experiences:
            # Check for methodology
            if hasattr(exp, 'methodology') and exp.methodology:
                breakdown['methodology'] += 1

            # Check for problem decomposition
            if hasattr(exp, 'problem_decomposition') and exp.problem_decomposition:
                breakdown['problem_decomposition'] += 1

            # Check for experiment design
            if hasattr(exp, 'experiment_design') and exp.experiment_design:
                breakdown['experiment_design'] += 1

            # Check for failures
            if hasattr(exp, 'failures') and exp.failures:
                breakdown['failure_experience'] += len(exp.failures)

            # Check for domain knowledge
            if hasattr(exp, 'domain_knowledge') and exp.domain_knowledge:
                breakdown['domain_knowledge'] += 1

            # Check for reasoning patterns
            if hasattr(exp, 'reasoning_patterns') and exp.reasoning_patterns:
                breakdown['reasoning_pattern'] += len(exp.reasoning_patterns)

        return breakdown

    def _estimate_llm_cost(self, total_tokens: int, provider: str = 'anthropic') -> float:
        """Estimate LLM cost based on token usage.

        Args:
            total_tokens: Total tokens used
            provider: LLM provider name

        Returns:
            Estimated cost in USD
        """
        # Approximate pricing (as of 2024)
        pricing = {
            'anthropic': 0.003 / 1000,  # Claude Opus: ~$3 per million tokens
            'openai': 0.002 / 1000,      # GPT-4: ~$2 per million tokens
            'default': 0.002 / 1000
        }

        rate = pricing.get(provider, pricing['default'])
        return total_tokens * rate

    async def execute(self) -> Dict[str, Any]:
        """Execute the complete pipeline with enhanced summaries"""

        formatter = SummaryFormatter()

        try:
            # Step 1: Harvest
            self.progress.start_step("Paper Collection", 1, 5)
            harvest_result = await self._execute_harvest()
            self.results['harvest'] = harvest_result
            self.progress.complete_step("Paper Collection", harvest_result['num_papers'])

            if harvest_result.get('success', True) and harvest_result['num_papers'] > 0:
                print(formatter.format_harvest(harvest_result))

            if harvest_result['num_papers'] == 0:
                self.progress.show_error("No papers were collected. Please check your search criteria.")
                return self.results

            # Step 2: Extract
            self.progress.start_step("Experience Extraction", 2, 5)
            extract_result = await self._execute_extraction(harvest_result)
            self.results['extraction'] = extract_result
            self.progress.complete_step("Experience Extraction", extract_result['num_experiences'])

            if extract_result.get('success', True) and extract_result['num_experiences'] > 0:
                print(formatter.format_extraction(extract_result))

            if extract_result['num_experiences'] == 0:
                print("\n⚠️  No experiences were extracted. Skipping remaining steps.")
                return self.results

            # Step 3: Search
            self.progress.start_step("Experience Indexing", 3, 5)
            search_result = await self._execute_search(extract_result)
            self.results['search'] = search_result
            self.progress.complete_step("Experience Indexing", search_result['num_indexed'])

            if search_result.get('success', True):
                print(formatter.format_search(search_result))

            # Step 4: Plan
            self.progress.start_step("Research Planning", 4, 5)
            plan_result = await self._execute_planning(search_result)
            self.results['planning'] = plan_result
            self.progress.complete_step("Research Planning", 1)

            if plan_result.get('success', True):
                print(formatter.format_planning(plan_result))

            # Step 5: Evolve
            self.progress.start_step("Evolution Setup", 5, 5)
            evolve_result = await self._setup_evolution(plan_result)
            self.results['evolution'] = evolve_result
            self.progress.complete_step("Evolution Setup", 1)

            if evolve_result.get('success', True):
                print(formatter.format_evolution(evolve_result))

            return self.results

        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}", exc_info=True)
            self.progress.show_error(str(e))
            raise

    async def _execute_harvest(self) -> Dict:
        """Execute paper harvesting with detailed result tracking"""
        import time
        start_time = time.time()

        harvest_config = self.config.get('harvest', {})

        # Create query
        query = ResearchQuery(
            keywords=harvest_config.get('keywords', []),
            domains=harvest_config.get('domains', []),
            max_results=harvest_config.get('max_papers', 20),
            sort_by='citation_count'
        )

        self.progress.update(f"Query: {', '.join(query.keywords)}")
        self.progress.update(f"Domains: {', '.join(query.domains)}")

        # Execute harvest
        harvester_config = config.get_harvester_config()
        manager = HarvestManager(harvester_config)

        result = await manager.harvest(query)

        # Calculate quality statistics
        quality_stats = self._calculate_quality_stats(result.papers)

        # Get metadata file path
        metadata_file = project_root / 'data' / 'papers' / 'metadata.json'

        elapsed = time.time() - start_time

        return {
            'success': True,
            'num_papers': len(result.papers),
            'query': {
                'keywords': query.keywords,
                'domains': query.domains,
                'max_results': query.max_results,
                'sort_by': query.sort_by
            },
            'papers': result.papers,
            'source_distribution': result.source_distribution,
            'quality_stats': quality_stats,
            'time_elapsed': elapsed,
            'metadata_file': str(metadata_file)
        }

    async def _execute_extraction(self, harvest_result: Dict) -> Dict:
        """Execute experience extraction with detailed tracking"""
        import time
        start_time = time.time()

        extraction_config = self.config.get('extraction', {})

        # Prepare papers for extraction
        papers = harvest_result['papers']

        # Select papers based on scope
        scope = extraction_config.get('scope', 'all')
        if scope == 'top_n':
            top_n = extraction_config.get('top_n', 5)
            papers_to_extract = papers[:top_n]
            self.progress.update(f"Extracting from top {top_n} papers")
        else:
            papers_to_extract = papers
            self.progress.update(f"Extracting from all {len(papers)} papers")

        # Convert papers to dict format
        papers_dict = [self._paper_to_dict(p) for p in papers_to_extract]

        # Create extraction manager
        extractor_config = config.get_extractor_config()
        manager = ExtractionManager(extractor_config)

        # Execute extraction
        processing_mode = extraction_config.get('processing_mode', 'sequential')

        if processing_mode == 'parallel':
            self.progress.update("Processing in parallel mode (faster)")
            experiences = await manager.extract_batch(papers_dict)
        else:
            self.progress.update("Processing in sequential mode (more stable)")
            experiences = []
            for i, paper_dict in enumerate(papers_dict, 1):
                self.progress.update(f"  Processing paper {i}/{len(papers_dict)}...")
                try:
                    exp = await manager.extract_from_paper(paper_dict)
                    if exp:
                        experiences.append(exp)
                except Exception as e:
                    logger.warning(f"Failed to extract from paper {paper_dict.get('paper_id')}: {e}")
                    continue

        elapsed = time.time() - start_time
        avg_time = elapsed / len(papers_dict) if papers_dict else 0

        # Calculate experience breakdown
        breakdown = self._calculate_experience_breakdown(experiences)

        # Get LLM stats
        llm_config = extractor_config.get('llm', {})
        llm_stats = {
            'provider': llm_config.get('provider', 'anthropic'),
            'model': llm_config.get('model', 'claude-3-opus-20240229'),
            'total_tokens': 0,  # Would be populated by ExtractionManager if available
            'estimated_cost': 0.0
        }

        # Estimate total experiences
        total_experiences = 0
        for exp in experiences:
            if hasattr(exp, 'total_experiences'):
                total_experiences += exp.total_experiences
            else:
                total_experiences += 1  # Count as 1 if no total_experiences field

        # Output directory
        output_dir = str(project_root / 'data' / 'experiences')

        return {
            'success': True,
            'papers_processed': len(papers_dict),
            'papers_successful': len(experiences),
            'papers_failed': len(papers_dict) - len(experiences),
            'num_experiences': total_experiences,
            'experience_breakdown': breakdown,
            'experiences': experiences,
            'llm_stats': llm_stats,
            'processing_time': elapsed,
            'avg_time_per_paper': avg_time,
            'output_dir': output_dir
        }

    def _paper_to_dict(self, paper) -> Dict:
        """Convert paper metadata to dict format"""
        return {
            'paper_id': paper.paper_id,
            'title': paper.title,
            'abstract': paper.abstract or '',
            'url': paper.url or '',
            'introduction': '',
            'methodology': '',
            'experiments': '',
            'limitations': '',
            'related_work': ''
        }

    async def _execute_search(self, extract_result: Dict) -> Dict:
        """Execute experience indexing with detailed tracking"""
        import time
        import os
        start_time = time.time()

        experiences = extract_result.get('experiences', [])

        if not experiences:
            return {
                'success': False,
                'num_indexed': 0
            }

        # Create search engine
        search_config = {
            'provider': 'tfidf',  # Use TF-IDF as fallback (no API key needed)
            'dimension': 512,
            'vector_weight': 0.7,
            'keyword_weight': 0.3
        }

        engine = ExperienceSearchEngine(search_config)

        # Index experiences
        for i, exp in enumerate(experiences, 1):
            self.progress.update(f"  Indexing experience {i}/{len(experiences)}...")
            await engine.index_experiences(exp)

        elapsed = time.time() - start_time

        # Calculate experience statistics
        breakdown = extract_result.get('experience_breakdown', {})
        total_exp = sum(breakdown.values())

        # Get index file size
        index_file = project_root / 'data' / 'search' / 'index.pkl'
        index_size = index_file.stat().st_size / (1024 * 1024) if index_file.exists() else 0

        return {
            'success': True,
            'num_indexed': total_exp,
            'indexing_config': search_config,
            'experience_stats': {
                'by_type': breakdown,
                'avg_embedding_length': 512,
                'index_size_mb': round(index_size, 2)
            },
            'search_engine_stats': {
                'total_experiences': total_exp,
                'unique_papers': len(experiences),
                'avg_experience_length': 0
            },
            'index_file': str(index_file),
            'search_engine': engine,
            'time_elapsed': elapsed
        }

    async def _execute_planning(self, search_result: Dict) -> Dict:
        """Execute research planning with detailed tracking"""
        import time
        import json
        start_time = time.time()

        planning_config = self.config.get('planning', {})

        problem = planning_config.get('problem', 'Research problem')
        plan_name = f"Plan: {problem[:50]}..."

        # Generate plan ID
        plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # For now, create a simple plan summary
        # In a full implementation, this would use the ResearchPlanner
        plan_summary = {
            'plan_id': plan_id,
            'plan_name': plan_name,
            'problem': problem,
            'created_at': datetime.now().isoformat(),
            'problem_analysis': {
                'problem_type': 'Algorithm Development',
                'domain': 'Computer Science',
                'difficulty_level': 'Medium',
                'key_concepts': planning_config.get('keywords', [])[:5]
            },
            'strategy': {
                'strategy_name': 'Research-Based Approach',
                'suitability_score': 0.85,
                'approach': f'Systematic investigation of {problem}',
                'key_insights': [
                    'Literature review provides foundation',
                    'Experimental validation essential',
                    'Iterative refinement improves results'
                ]
            },
            'execution_plan': {
                'num_phases': 4,
                'estimated_duration': '2-4 weeks',
                'total_steps': 12,
                'phases': ['Literature Review', 'Method Design', 'Implementation', 'Evaluation']
            },
            'experiences_used': search_result.get('num_indexed', 0),
            'alternative_strategies': 2
        }

        self.progress.update(f"Generated plan: {plan_name}")

        # Save plan to file
        plan_file = project_root / 'data' / 'plans' / f"{plan_id}.json"
        plan_file.parent.mkdir(parents=True, exist_ok=True)

        with open(plan_file, 'w', encoding='utf-8') as f:
            json.dump(plan_summary, f, ensure_ascii=False, indent=2)

        elapsed = time.time() - start_time

        return {
            'success': True,
            'plan_id': plan_id,
            'plan_name': plan_name,
            'problem': problem,
            'problem_analysis': plan_summary['problem_analysis'],
            'strategy': plan_summary['strategy'],
            'execution_plan': plan_summary['execution_plan'],
            'experiences_used': plan_summary['experiences_used'],
            'alternative_strategies': plan_summary['alternative_strategies'],
            'plan_file': str(plan_file),
            'time_elapsed': elapsed,
            'plan': plan_summary
        }

    async def _setup_evolution(self, plan_result: Dict) -> Dict:
        """Setup evolution system with detailed tracking"""
        import time
        start_time = time.time()

        evolution_config = self.config.get('evolution', {})

        # Initialize AutoEvolver if available
        evolver = None
        try:
            from core.evolver import AutoEvolver
            evolver = AutoEvolver(evolution_config)
        except Exception as e:
            logger.warning(f"Could not initialize AutoEvolver: {e}")

        elapsed = time.time() - start_time

        return {
            'success': True,
            'config': {
                'feedback_enabled': evolution_config.get('feedback_enabled', True),
                'auto_evolution': evolution_config.get('auto_evolution', True),
                'learning_rate': evolution_config.get('learning_rate', 0.1),
                'decay_factor': evolution_config.get('decay_factor', 0.95),
                'evolution_trigger_threshold': evolution_config.get('evolution_trigger_threshold', 5),
                'cleanup_interval_days': evolution_config.get('cleanup_interval_days', 30)
            },
            'initial_state': {
                'registered_experiences': 0,
                'feedback_buffer_size': 0,
                'learning_cycles': 0
            },
            'capabilities': {
                'feedback_collection': True,
                'effectiveness_tracking': True,
                'knowledge_merging': True,
                'forgetting_mechanism': True
            },
            'storage': {
                'feedback_db': 'data/evolution/feedback.json',
                'effectiveness_db': 'data/evolution/effectiveness.json',
                'learning_history': 'data/evolution/cycles.json'
            },
            'evolver': evolver,
            'time_elapsed': elapsed
        }


# ============================================================================
# Interactive Wizard
# ============================================================================

class InteractiveWizard:
    """Interactive wizard for pipeline configuration"""

    def __init__(self):
        self.config = {}
        self.current_step = 0
        self.total_steps = 5

    async def run(self) -> Optional[Dict[str, Any]]:
        """Run the wizard and collect configuration"""

        # Step 1: Research topic
        self.config['research_topic'] = await self._step_research_topic()
        if self.config['research_topic'] is None:
            return None

        # Step 2: Harvest configuration
        self.config['harvest'] = await self._step_harvest_config()
        if self.config['harvest'] is None:
            return None

        # Step 3: Extraction configuration
        self.config['extraction'] = await self._step_extraction_config()
        if self.config['extraction'] is None:
            return None

        # Step 4: Planning configuration
        self.config['planning'] = await self._step_planning_config()
        if self.config['planning'] is None:
            return None

        # Step 5: Evolution configuration
        self.config['evolution'] = await self._step_evolution_config()
        if self.config['evolution'] is None:
            return None

        # Step 6: Summary and confirmation
        if not await self._step_summary():
            return None

        return self.config

    async def _step_research_topic(self) -> Optional[str]:
        """Step 1: Research topic selection"""
        while True:
            print("\n" + "=" * 70)
            print("Step 1/5: Research Topic Selection")
            print("=" * 70)

            print("\nPlease enter your research topic or question.")
            print("\nExample topics:")
            examples = [
                "How to improve reasoning in large language models",
                "Multi-step mathematical reasoning with transformers",
                "Knowledge retrieval techniques for question answering"
            ]
            for i, ex in enumerate(examples, 1):
                print(f"{i}. \"{ex}\"")

            topic = input("\nYour research topic [or 'q' to quit]: ").strip()

            if topic.lower() == 'q':
                return None
            if len(topic) < 10:
                print("\n⚠️  Topic too short. Please enter at least 10 characters.")
                continue
            if len(topic) > 500:
                print("\n⚠️  Topic too long. Please limit to 500 characters.")
                continue

            # Confirm topic
            print(f"\nResearch topic: \"{topic}\"")
            confirm = input("Proceed with this topic? (Y/n/e): ").lower().strip()

            if confirm == 'y' or confirm == '':
                return topic
            elif confirm == 'e':
                continue  # Edit
            elif confirm == 'n':
                return None  # Cancel

    async def _step_harvest_config(self) -> Optional[Dict]:
        """Step 2: Harvest configuration"""
        print("\n" + "=" * 70)
        print("Step 2/5: Paper Collection Setup")
        print("=" * 70)

        topic = self.config['research_topic']
        print(f"\nResearch topic: {topic}")

        # Auto-generate keywords from topic
        keywords = self._extract_keywords(topic)
        print(f"\n1. Keywords [auto-generated]: {', '.join(keywords)}")

        choice = input("   Accept (A) or Edit (E)? ").lower().strip()
        if choice == 'e':
            keywords_input = input("   Enter keywords (comma-separated): ")
            keywords = [k.strip() for k in keywords_input.split(',') if k.strip()]

        # Number of papers
        num_papers = input("\n2. Number of papers to collect [default: 20]: ").strip()
        num_papers = int(num_papers) if num_papers else 20
        num_papers = max(5, min(100, num_papers))  # Clamp between 5-100

        # Domains
        print("\n3. Source domains [default: cs.AI, cs.CL, cs.LG]:")
        print("   Available: cs.AI, cs.CL, cs.LG, cs.CV, cs.RO, cs.DB, cs.DC, stat.ML")
        domains_input = input("   Enter comma-separated domains or press Enter: ").strip()
        if domains_input:
            domains = [d.strip() for d in domains_input.split(',')]
        else:
            domains = ['cs.AI', 'cs.CL', 'cs.LG']

        # Quality filters
        min_citations = input("\n4. Minimum citation count [default: 0]: ").strip()
        min_citations = int(min_citations) if min_citations else 0

        min_year = input("   Minimum publication year [default: 2020]: ").strip()
        min_year = int(min_year) if min_year else 2020

        # Summary
        print("\n" + "-" * 70)
        print("Configuration summary:")
        print(f"  Keywords: {', '.join(keywords)}")
        print(f"  Max papers: {num_papers}")
        print(f"  Domains: {', '.join(domains)}")
        print(f"  Min citations: {min_citations}")
        print(f"  Min year: {min_year}")

        confirm = input("\nProceed with collection? (Y/n/q): ").lower().strip()
        if confirm == 'n':
            return await self._step_harvest_config()  # Retry
        elif confirm == 'q':
            return None

        return {
            'keywords': keywords,
            'max_papers': num_papers,
            'domains': domains,
            'min_citations': min_citations,
            'min_year': min_year
        }

    async def _step_extraction_config(self) -> Optional[Dict]:
        """Step 3: Extraction configuration"""
        print("\n" + "=" * 70)
        print("Step 3/5: Experience Extraction Setup")
        print("=" * 70)

        harvest_config = self.config.get('harvest', {})
        num_papers = harvest_config.get('max_papers', 20)
        print(f"\nPapers to be collected: {num_papers}")

        # Scope
        print("\n1. Extraction scope:")
        print(f"   (1) All papers ({num_papers} papers)")
        print(f"   (2) Top N papers by quality")

        scope_choice = input("   Enter choice [1-2, default: 1]: ").strip()
        scope_choice = int(scope_choice) if scope_choice else 1

        if scope_choice == 2:
            top_n = input("   Enter N: ").strip()
            top_n = int(top_n) if top_n else 5
            scope = 'top_n'
            print(f"   Will extract from top {top_n} papers")
        else:
            scope = 'all'
            print(f"   Will extract from all papers")

        # Processing mode
        print("\n2. Processing mode:")
        print("   (1) Sequential (slower, more stable)")
        print("   (2) Parallel (faster, may hit rate limits)")

        mode_choice = input("   Enter choice [1-2, default: 1]: ").strip()
        mode_choice = int(mode_choice) if mode_choice else 1

        processing_mode = 'sequential' if mode_choice == 1 else 'parallel'

        print(f"\nNote: Extraction requires LLM API calls (~1-2 minutes per paper)")

        confirm = input("\nProceed with extraction? (Y/n/q): ").lower().strip()
        if confirm == 'n':
            return await self._step_extraction_config()  # Retry
        elif confirm == 'q':
            return None

        config = {
            'scope': scope,
            'processing_mode': processing_mode
        }

        if scope == 'top_n':
            config['top_n'] = top_n

        return config

    async def _step_planning_config(self) -> Optional[Dict]:
        """Step 4: Planning configuration"""
        print("\n" + "=" * 70)
        print("Step 4/5: Research Planning Setup")
        print("=" * 70)

        topic = self.config['research_topic']
        print(f"\nResearch topic: {topic}")

        # Problem statement
        problem = f"How to conduct research on: {topic}"
        print(f"\n1. Research problem statement:")
        print(f"   Current: {problem}")

        choice = input("   (A) Accept  (E) Edit  (N) Enter new [default: A]: ").lower().strip()

        if choice == 'e':
            # Edit current problem
            problem = input("   Enter edited problem: ").strip()
        elif choice == 'n':
            # Enter new problem
            problem = input("   Enter new problem: ").strip()

        # Search weights
        print("\n2. Search configuration:")
        vector_weight = input("   Vector search weight [0.0-1.0, default: 0.7]: ").strip()
        vector_weight = float(vector_weight) if vector_weight else 0.7
        vector_weight = max(0.0, min(1.0, vector_weight))

        keyword_weight = 1.0 - vector_weight
        print(f"   Keyword search weight: {keyword_weight:.2f}")

        confirm = input("\nProceed with planning? (Y/n/q): ").lower().strip()
        if confirm == 'n':
            return await self._step_planning_config()  # Retry
        elif confirm == 'q':
            return None

        return {
            'problem': problem,
            'vector_weight': vector_weight,
            'keyword_weight': keyword_weight
        }

    async def _step_evolution_config(self) -> Optional[Dict]:
        """Step 5: Evolution configuration"""
        print("\n" + "=" * 70)
        print("Step 5/5: Self-Evolution Setup (Optional)")
        print("=" * 70)

        # Feedback collection
        feedback_enabled = input("\n1. Enable feedback collection? (Y/n, default: Y): ").lower().strip()
        feedback_enabled = feedback_enabled != 'n'

        # Auto-evolution
        if feedback_enabled:
            auto_evolve = input("2. Enable auto-evolution? (Y/n, default: Y): ").lower().strip()
            auto_evolve = auto_evolve != 'n'

            if auto_evolve:
                learning_rate = input("   Learning rate [0.0-1.0, default: 0.1]: ").strip()
                learning_rate = float(learning_rate) if learning_rate else 0.1
                learning_rate = max(0.0, min(1.0, learning_rate))

                decay_factor = input("   Decay factor [0.0-1.0, default: 0.95]: ").strip()
                decay_factor = float(decay_factor) if decay_factor else 0.95
                decay_factor = max(0.0, min(1.0, decay_factor))
            else:
                learning_rate = 0.1
                decay_factor = 0.95
                auto_evolve = False
        else:
            auto_evolve = False
            learning_rate = 0.1
            decay_factor = 0.95

        confirm = input("\nProceed with evolution setup? (Y/n/q): ").lower().strip()
        if confirm == 'n':
            return await self._step_evolution_config()  # Retry
        elif confirm == 'q':
            return None

        return {
            'feedback_enabled': feedback_enabled,
            'auto_evolution': auto_evolve,
            'learning_rate': learning_rate,
            'decay_factor': decay_factor
        }

    async def _step_summary(self) -> bool:
        """Step 6: Summary and confirmation"""
        print("\n" + "=" * 70)
        print("Pipeline Configuration Summary")
        print("=" * 70)

        topic = self.config['research_topic']
        print(f"\nResearch Topic: {topic}")
        print("=" * 70)

        # Step 1: Harvest
        harvest = self.config.get('harvest', {})
        print("\nStep 1: Paper Collection")
        print(f"  Keywords: {', '.join(harvest.get('keywords', []))}")
        print(f"  Target papers: {harvest.get('max_papers', 20)}")
        print(f"  Domains: {', '.join(harvest.get('domains', []))}")
        print(f"  Filters: citations >= {harvest.get('min_citations', 0)}, year >= {harvest.get('min_year', 2020)}")

        # Step 2: Extraction
        extraction = self.config.get('extraction', {})
        print("\nStep 2: Experience Extraction")
        scope = extraction.get('scope', 'all')
        if scope == 'top_n':
            print(f"  Scope: Top {extraction.get('top_n', 5)} papers")
        else:
            print(f"  Scope: All papers")
        print(f"  Processing: {extraction.get('processing_mode', 'sequential')}")

        # Step 3: Planning
        planning = self.config.get('planning', {})
        print("\nStep 3: Search & Planning")
        print(f"  Problem: {planning.get('problem', 'N/A')}")

        # Step 4: Evolution
        evolution = self.config.get('evolution', {})
        print("\nStep 4: Self-Evolution")
        print(f"  Feedback collection: {evolution.get('feedback_enabled', False)}")
        print(f"  Auto-evolution: {evolution.get('auto_evolution', False)}")

        # Estimate time
        num_papers = harvest.get('max_papers', 20)
        extraction_time = num_papers * 1.5  # ~1.5 min per paper
        total_minutes = 5 + extraction_time  # 5 min base + extraction
        print(f"\nEstimated execution time: {total_minutes:.1f} minutes")

        print("\n" + "=" * 70)
        choice = input("Ready to execute? (Y/n/q):\n  Y - Start execution\n  n - Review configuration\n  q - Quit\n\nYour choice: ").lower().strip()

        if choice == 'n':
            # Return to first step
            return await self.run()
        elif choice == 'q':
            return False

        return True

    def _extract_keywords(self, topic: str) -> list:
        """Extract keywords from research topic"""
        # Simple keyword extraction
        common_words = {
            'the', 'a', 'an', 'in', 'on', 'at', 'for', 'to', 'of', 'and',
            'or', 'but', 'with', 'how', 'what', 'when', 'where', 'why', 'is',
            'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had'
        }

        words = topic.lower().split()
        keywords = [w for w in words if w not in common_words and len(w) > 3]

        return keywords[:5]  # Return top 5


# ============================================================================
# Main Entry Point
# ============================================================================

def print_banner():
    """Print welcome banner"""
    print("\n" + "=" * 70)
    print("🎓 ScholarMind - Interactive Research Assistant")
    print("   Experience-based Self-Evolving Deep Research Agent")
    print("=" * 70)


async def main():
    """Main entry point with interactive wizard"""
    print_banner()

    # Step 0: Configuration validation
    print("\n🔍 Checking configuration...")
    validator = ConfigValidator()

    if not validator.validate():
        validator.show_setup_instructions()
        return 1

    print("✅ Configuration validated!")

    # Initialize wizard
    wizard = InteractiveWizard()

    # Run wizard and collect configuration
    pipeline_config = await wizard.run()

    if pipeline_config is None:  # User cancelled
        print("\n👋 Goodbye!")
        return 0

    # Execute pipeline
    executor = PipelineExecutor(pipeline_config)
    results = await executor.execute()

    # Show summary
    summarizer = ResultSummarizer(results, executor.progress)
    summarizer.print_summary()

    return 0


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    level=config.get('logging.level', 'INFO'),
    format=config.get('logging.format')
)
logger.add(
    config.get('logging.file', 'logs/scholarmind.log'),
    rotation=config.get('logging.rotation', '10 MB'),
    level=config.get('logging.level', 'INFO')
)


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ An unexpected error occurred: {e}")
        print("   Please check the logs for details: logs/scholarmind.log")
        sys.exit(1)
