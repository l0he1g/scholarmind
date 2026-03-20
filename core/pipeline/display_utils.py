"""
Common display utilities for pipeline phase summaries.

Provides reusable display functions for formatting rich console output.
"""
from typing import Any, List, Dict


def print_separator(char: str = '═', width: int = 70) -> None:
    """Print a separator line.

    Args:
        char: Character to use for separator
        width: Width of separator line
    """
    print(char * width)


def print_section_header(icon: str, title: str) -> None:
    """Print a section header with icon.

    Args:
        icon: Icon/emoji to display
        title: Section title
    """
    print(f"\n{icon} {title}")


def print_stat_line(label: str, value: Any, indent: int = 2) -> None:
    """Print a statistic line with proper formatting.

    Args:
        label: Label for the statistic
        value: Value to display
        indent: Number of spaces for indentation
    """
    spaces = ' ' * indent
    if isinstance(value, float):
        print(f"{spaces}{label}: {value:.2f}")
    elif isinstance(value, list):
        if value:
            formatted = ', '.join(str(v) for v in value)
            print(f"{spaces}{label}: {formatted}")
        else:
            print(f"{spaces}{label}: None")
    else:
        print(f"{spaces}{label}: {value}")


def print_bar_chart(label: str, count: int, total: int, max_bars: int = 20) -> None:
    """Print a simple bar chart for visual distribution.

    Args:
        label: Label for the bar
        count: Count value
        total: Total value for calculating ratio
        max_bars: Maximum number of bars to display
    """
    if total == 0:
        ratio = 0
    else:
        ratio = count / total
    bars = int(ratio * max_bars)
    bar_str = '█' * bars
    print(f"  {label}: {count:3d} {bar_str}")


def print_paper_list(papers: List[Dict[str, Any]], limit: int = 3) -> None:
    """Print a list of papers with key details.

    Args:
        papers: List of paper dictionaries
        limit: Maximum number of papers to display
    """
    for i, paper in enumerate(papers[:limit], 1):
        title = paper.get('title', '')
        paper_id = paper.get('id', '')
        score = paper.get('score', 0.0)
        citations = paper.get('citations', 0)

        # Truncate title if too long
        if len(title) > 60:
            title = title[:60] + '...'

        print(f"  {i}. \"{title}\" (ID: {paper_id})")
        print(f"     Quality: {score:.2f} | Citations: {citations}")


def print_phase_header(phase_num: int, phase_name: str) -> None:
    """Print a phase completion header with separators.

    Args:
        phase_num: Phase number (1-5)
        phase_name: Name of the phase
    """
    print()
    print_separator('═', 70)
    print(f"✅ Phase {phase_num} Complete: {phase_name}")
    print_separator('═', 70)


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable string.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes ({seconds:.1f} seconds)"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours ({seconds:.1f} seconds)"


def print_next_step(message: str) -> None:
    """Print next step guidance.

    Args:
        message: Next step message
    """
    print(f"\n💡 Next: {message}")


def print_file_location(label: str, path: str) -> None:
    """Print file location with label.

    Args:
        label: Label for the file
        path: File path
    """
    print(f"  {label}: {path}")


def print_capability_check(name: str, enabled: bool, indent: int = 2) -> None:
    """Print a capability status with checkmark.

    Args:
        name: Capability name
        enabled: Whether capability is enabled
        indent: Indentation spaces
    """
    spaces = ' ' * indent
    symbol = "✓" if enabled else "✗"
    print(f"{spaces}{symbol} {name}")


def print_key_insights(insights: List[str], indent: int = 2) -> None:
    """Print key insights as bullet points.

    Args:
        insights: List of insight strings
        indent: Indentation spaces
    """
    spaces = ' ' * indent
    for i, insight in enumerate(insights, 1):
        # Truncate long insights
        if len(insight) > 70:
            insight = insight[:70] + '...'
        print(f"{spaces}{i}. {insight}")
