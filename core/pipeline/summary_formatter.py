"""
Summary formatter for pipeline phase results.

Provides rich, formatted summaries for each pipeline phase matching
the standalone script output format.
"""
from typing import Dict, Any
from .display_utils import (
    print_separator,
    print_section_header,
    print_stat_line,
    print_bar_chart,
    print_paper_list,
    print_phase_header,
    format_duration,
    print_next_step,
    print_file_location,
    print_capability_check,
    print_key_insights
)


class SummaryFormatter:
    """Formats phase summaries with rich output matching standalone scripts."""

    def format_harvest(self, result: Dict[str, Any]) -> str:
        """Format harvest phase summary.

        Args:
            result: Harvest result dictionary

        Returns:
            Formatted summary string
        """
        output = []

        # Header
        print_phase_header(1, "Paper Collection")

        # Collection Statistics
        print_section_header("📊", "Collection Statistics:")
        query = result.get('query', {})
        keywords = query.get('keywords', [])
        domains = query.get('domains', [])
        print_stat_line("Keywords", keywords)
        print_stat_line("Domains", domains)
        print_stat_line("Max results", query.get('max_results', 0))
        print_stat_line("Sort by", query.get('sort_by', 'relevance'))

        # Papers Found
        print_section_header("📚", "Papers Found:")
        source_dist = result.get('source_distribution', {})
        total_found = sum(source_dist.values())
        print_stat_line("Total discovered", total_found)
        print_stat_line("After deduplication", result.get('num_papers', 0))
        print_stat_line("New papers collected", result.get('num_papers', 0))

        # Quality Distribution
        print_section_header("📈", "Quality Distribution:")
        quality_stats = result.get('quality_stats', {})
        high_quality = quality_stats.get('high_quality', 0)
        medium_quality = quality_stats.get('medium_quality', 0)
        low_quality = quality_stats.get('low_quality', 0)
        total_papers = high_quality + medium_quality + low_quality

        if total_papers > 0:
            print_bar_chart("High quality (≥0.7)", high_quality, total_papers)
            print_bar_chart("Medium quality (0.5-0.7)", medium_quality, total_papers)
            print_bar_chart("Low quality (<0.5)", low_quality, total_papers)
        print_stat_line("Average quality", quality_stats.get('avg_quality', 0.0))

        # Top Papers
        print_section_header("🏆", f"Top 3 Papers:")
        top_paper = quality_stats.get('top_paper', {})
        if top_paper:
            print(f"  1. \"{top_paper.get('title', 'Unknown')}\" (ID: {top_paper.get('id', 'N/A')})")
            print(f"     Quality: {top_paper.get('score', 0.0):.2f} | Citations: {top_paper.get('citations', 0)}")

        # Data Saved
        print_section_header("💾", "Data Saved:")
        print_file_location("Location", result.get('metadata_file', 'data/papers/metadata.json'))
        print_stat_line("Total papers in database", result.get('num_papers', 0))

        # Time
        elapsed = result.get('time_elapsed', 0.0)
        print(f"\n⏱️  Time: {format_duration(elapsed)}")

        # Next steps
        num_papers = result.get('num_papers', 0)
        print_next_step(f"Extracting research experiences from {num_papers} papers...")

        return "\n".join(output)

    def format_extraction(self, result: Dict[str, Any]) -> str:
        """Format extraction phase summary.

        Args:
            result: Extraction result dictionary

        Returns:
            Formatted summary string
        """
        output = []

        # Header
        print_phase_header(2, "Experience Extraction")

        # Extraction Configuration
        print_section_header("🔬", "Extraction Configuration:")
        print_stat_line("Mode", "Sequential (stable)")
        print_stat_line("Papers to process", result.get('papers_processed', 0))

        llm_stats = result.get('llm_stats', {})
        provider = llm_stats.get('provider', 'unknown')
        model = llm_stats.get('model', 'unknown')
        if provider == 'anthropic':
            print_stat_line("LLM Provider", f"Anthropic ({model})")
        else:
            print_stat_line("LLM Provider", f"{provider} ({model})")

        # Processing Results
        print_section_header("📊", "Processing Results:")
        print_stat_line("Papers processed", f"{result.get('papers_successful', 0)}/{result.get('papers_processed', 0)}")
        print_stat_line("Successful", result.get('papers_successful', 0))
        print_stat_line("Failed", result.get('papers_failed', 0))

        total_processed = result.get('papers_processed', 0)
        success_rate = (result.get('papers_successful', 0) / total_processed * 100) if total_processed > 0 else 0
        print_stat_line("Success rate", f"{success_rate:.1f}%")

        # Experiences Extracted
        print_section_header("🧪", "Experiences Extracted:")
        breakdown = result.get('experience_breakdown', {})
        total_exp = result.get('num_experiences', 0)

        if breakdown:
            print_bar_chart("Methodology", breakdown.get('methodology', 0), total_exp)
            print_bar_chart("Problem Decomposition", breakdown.get('problem_decomposition', 0), total_exp)
            print_bar_chart("Experiment Design", breakdown.get('experiment_design', 0), total_exp)
            print_bar_chart("Failure Experience", breakdown.get('failure_experience', 0), total_exp)
            print_bar_chart("Domain Knowledge", breakdown.get('domain_knowledge', 0), total_exp)
            print_bar_chart("Reasoning Pattern", breakdown.get('reasoning_pattern', 0), total_exp)

        print_stat_line("Total experiences", total_exp)

        # LLM Usage
        print_section_header("💰", "LLM Usage:")
        print_stat_line("Total tokens", llm_stats.get('total_tokens', 0))
        print_stat_line("Estimated cost", f"${llm_stats.get('estimated_cost', 0.0):.2f}")

        avg_tokens = llm_stats.get('total_tokens', 0) / max(result.get('papers_processed', 1), 1)
        print_stat_line("Average per paper", f"{avg_tokens:.0f} tokens")

        # Performance
        print_section_header("⏱️", "Performance:")
        processing_time = result.get('processing_time', 0.0)
        print_stat_line("Total time", format_duration(processing_time))
        print_stat_line("Average per paper", f"{result.get('avg_time_per_paper', 0.0):.1f} seconds")

        # Data Saved
        print_section_header("💾", "Data Saved:")
        print_file_location("Location", result.get('output_dir', 'data/experiences/'))
        print_stat_line("Files created", result.get('papers_successful', 0))

        # Failed papers (if any)
        failed = result.get('papers_failed', 0)
        if failed > 0:
            print_section_header("⚠️", f"Failed Papers ({failed}):")
            print("  (See individual error logs in output directory)")

        # Next steps
        print_next_step(f"Indexing {total_exp} experiences for search...")

        return "\n".join(output)

    def format_search(self, result: Dict[str, Any]) -> str:
        """Format search/indexing phase summary.

        Args:
            result: Search result dictionary

        Returns:
            Formatted summary string
        """
        output = []

        # Header
        print_phase_header(3, "Experience Indexing")

        # Search Configuration
        print_section_header("🔧", "Search Configuration:")
        indexing_config = result.get('indexing_config', {})
        provider = indexing_config.get('provider', 'tfidf')
        dimension = indexing_config.get('dimension', 512)

        if provider == 'tfidf':
            print_stat_line("Provider", f"TF-IDF (no API required)")
        else:
            print_stat_line("Provider", provider)

        print_stat_line("Dimension", dimension)

        vector_weight = indexing_config.get('vector_weight', 0.7)
        keyword_weight = indexing_config.get('keyword_weight', 0.3)
        print(f"  Vector weight: {vector_weight} | Keyword weight: {keyword_weight}")

        # Index Statistics
        print_section_header("📚", "Index Statistics:")
        print_stat_line("Total experiences indexed", result.get('num_indexed', 0))

        experience_stats = result.get('experience_stats', {})
        search_engine_stats = result.get('search_engine_stats', {})

        print_stat_line("Source papers", search_engine_stats.get('unique_papers', 0))
        print_stat_line("Index size", f"{experience_stats.get('index_size_mb', 0.0):.1f} MB")

        # Experience Breakdown
        print_section_header("📊", "Experience Breakdown:")
        breakdown = experience_stats.get('by_type', {})
        total = result.get('num_indexed', 0)

        if breakdown and total > 0:
            for exp_type, count in breakdown.items():
                percentage = (count / total * 100) if total > 0 else 0
                print(f"  {exp_type.replace('_', ' ').title()}: {count} ({percentage:.1f}%)")

        # Search Capabilities
        print_section_header("🔍", "Search Capabilities:")
        print("  Hybrid search: Vector + Keywords")
        print("  Query types: Semantic, Keyword, Hybrid")
        print("  Ranking: Relevance score (0-1)")

        # Index Saved
        print_section_header("💾", "Index Saved:")
        print_file_location("Location", result.get('index_file', 'data/search/index.pkl'))
        print_file_location("Metadata", 'data/search/meta.json')

        # Time
        elapsed = result.get('time_elapsed', 0.0)
        print(f"\n⏱️  Time: {format_duration(elapsed)}")

        # Next steps
        print_next_step("Generating research plan...")

        return "\n".join(output)

    def format_planning(self, result: Dict[str, Any]) -> str:
        """Format planning phase summary.

        Args:
            result: Planning result dictionary

        Returns:
            Formatted summary string
        """
        output = []

        # Header
        print_phase_header(4, "Research Planning")

        # Research Problem
        print_section_header("🎯", "Research Problem:")
        print(f"  \"{result.get('problem', 'Unknown problem')}\"")

        # Problem Analysis
        print_section_header("🔍", "Problem Analysis:")
        problem_analysis = result.get('problem_analysis', {})
        print_stat_line("Type", problem_analysis.get('problem_type', 'Unknown'))
        print_stat_line("Domain", problem_analysis.get('domain', 'Unknown'))
        print_stat_line("Difficulty", problem_analysis.get('difficulty_level', 'Unknown'))

        key_concepts = problem_analysis.get('key_concepts', [])
        if key_concepts:
            print("  Key concepts:")
            for concept in key_concepts:
                print(f"    • {concept}")

        # Selected Strategy
        print_section_header("💡", "Selected Strategy:")
        strategy = result.get('strategy', {})
        print(f"  Name: \"{strategy.get('strategy_name', 'Unknown')}\"")
        print_stat_line("Suitability", strategy.get('suitability_score', 0.0))

        approach = strategy.get('approach', '')
        if approach:
            print(f"  Approach: {approach}")

        key_insights = strategy.get('key_insights', [])
        if key_insights:
            print("\n  Key Insights:")
            print_key_insights(key_insights, indent=4)

        # Execution Plan
        print_section_header("📋", "Execution Plan:")
        execution_plan = result.get('execution_plan', {})
        print_stat_line("Phases", execution_plan.get('num_phases', 0))
        print_stat_line("Estimated duration", execution_plan.get('estimated_duration', 'Unknown'))
        print_stat_line("Total steps", execution_plan.get('total_steps', 0))

        phases = execution_plan.get('phases', [])
        if phases:
            print("\n  Phase Overview:")
            for i, phase in enumerate(phases, 1):
                print(f"  {i}. {phase}")

        # Experiences Referenced
        print_section_header("📚", "Experiences Referenced:")
        print_stat_line("Used", f"{result.get('experiences_used', 0)} experiences")

        alt_strategies = result.get('alternative_strategies', 0)
        if alt_strategies > 0:
            print(f"  {alt_strategies} additional strategies available")
            print("  View all in plan file")

        # Plan Saved
        print_section_header("💾", "Plan Saved:")
        print_file_location("Location", result.get('plan_file', 'data/plans/unknown.json'))
        print_file_location("Plan ID", result.get('plan_id', 'unknown'))

        # Time
        elapsed = result.get('time_elapsed', 0.0)
        print(f"\n⏱️  Time: {format_duration(elapsed)}")

        # Next steps
        print_next_step("Setting up evolution system...")

        return "\n".join(output)

    def format_evolution(self, result: Dict[str, Any]) -> str:
        """Format evolution phase summary.

        Args:
            result: Evolution result dictionary

        Returns:
            Formatted summary string
        """
        output = []

        # Header
        print_phase_header(5, "Evolution System Setup")

        # Evolution Configuration
        print_section_header("🔄", "Evolution Configuration:")
        config = result.get('config', {})
        print_capability_check("Feedback collection", config.get('feedback_enabled', True))
        print_capability_check("Auto-evolution", config.get('auto_evolution', True))
        print_stat_line("Learning rate", config.get('learning_rate', 0.1))
        print_stat_line("Decay factor", config.get('decay_factor', 0.95))
        print_stat_line("Evolution trigger", f"{config.get('evolution_trigger_threshold', 5)} feedbacks")
        print_stat_line("Cleanup interval", f"{config.get('cleanup_interval_days', 30)} days")

        # Initial State
        print_section_header("📊", "Initial State:")
        initial_state = result.get('initial_state', {})
        print_stat_line("Registered experiences", initial_state.get('registered_experiences', 0))
        print_stat_line("Feedback buffer", f"{initial_state.get('feedback_buffer_size', 0)} items")
        print_stat_line("Learning cycles", initial_state.get('learning_cycles', 0))

        # Active Capabilities
        print_section_header("⚙️", "Active Capabilities:")
        capabilities = result.get('capabilities', {})
        print_capability_check("Feedback collection", capabilities.get('feedback_collection', True))
        print_capability_check("Effectiveness tracking", capabilities.get('effectiveness_tracking', True))
        print_capability_check("Knowledge merging", capabilities.get('knowledge_merging', True))
        print_capability_check("Forgetting mechanism", capabilities.get('forgetting_mechanism', True))

        # How Evolution Works
        print_section_header("🎯", "How Evolution Works:")
        print("  1. Execute research plan")
        print("  2. Record feedback (what worked/failed)")
        print("  3. Auto-trigger learning cycle (after N feedbacks)")
        print("  4. Update experience effectiveness scores")
        print("  5. Merge redundant experiences")
        print("  6. Forget low-quality/unused content")
        print("  7. Improve future recommendations")

        # Storage Locations
        print_section_header("💾", "Storage Locations:")
        storage = result.get('storage', {})
        print_file_location("Feedback database", storage.get('feedback_db', 'data/evolution/feedback.json'))
        print_file_location("Effectiveness tracking", storage.get('effectiveness_db', 'data/evolution/effectiveness.json'))
        print_file_location("Learning history", storage.get('learning_history', 'data/evolution/cycles.json'))

        # Time
        elapsed = result.get('time_elapsed', 0.0)
        print(f"\n⏱️  Time: {format_duration(elapsed)}")

        # Next Steps
        print_section_header("💡", "Next Steps:")
        print("  1. Review the research plan")
        print("  2. Execute plan manually or automated")
        print("  3. Provide feedback to enable evolution")
        print("  4. System will auto-improve based on feedback")

        return "\n".join(output)
