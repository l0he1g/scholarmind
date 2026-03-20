"""
智能采集系统 Prompt 模板

定义用于 LLM 的各种提示模板
"""

# ============================================================================
# 关键词规划 Prompt
# ============================================================================

KEYWORD_PLANNING_PROMPT = """You are an expert academic research assistant specializing in paper discovery and literature review.

## User's Research Request
{user_query}

## Your Task
Design a multi-round search strategy to find the most relevant and high-quality academic papers from arXiv.

## Requirements

1. **Analyze the Request**: Understand what the user is looking for
   - Research topic/domain
   - Specific techniques or methods mentioned
   - Timeframe (e.g., "latest", "recent", "this year")
   - Type of papers (surveys, empirical studies, theoretical work)

2. **Generate Search Strategy**: Create {max_rounds} rounds of searches
   - Round 1: Broad search with main keywords
   - Round 2: Specific techniques or variations
   - Round 3: Related work or alternative approaches

3. **For Each Round, Specify**:
   - Primary keywords (3-5 terms)
   - Alternative keywords (2-3 variations)
   - arXiv categories (e.g., cs.AI, cs.CL, cs.LG, cs.CV, cs.RO)
   - Time range if relevant (for "latest" papers, use recent years)
   - Max results per round (20-50)
   - Sort strategy: "relevance", "citation_count", or "published_date"
   - Rationale for this round's configuration

## Output Format (JSON)

Return ONLY valid JSON, no other text:

```json
{{
  "analysis": "Your understanding of what the user wants and the main research direction",
  "estimated_difficulty": 0.6,
  "rounds": [
    {{
      "round_number": 1,
      "keywords": ["keyword1", "keyword2", "keyword3"],
      "alternative_keywords": ["alt1", "alt2"],
      "domains": ["cs.AI", "cs.LG"],
      "time_range": {{"start": "2023-01-01", "end": "2024-12-31"}},
      "max_results": 50,
      "sort_by": "published_date",
      "rationale": "Broad search for recent papers on the main topic"
    }},
    {{
      "round_number": 2,
      "keywords": ["specific1", "specific2", "specific3"],
      "alternative_keywords": [],
      "domains": ["cs.AI"],
      "max_results": 30,
      "sort_by": "relevance",
      "rationale": "Focus on specific techniques and methodologies"
    }},
    {{
      "round_number": 3,
      "keywords": ["related1", "related2"],
      "alternative_keywords": [],
      "domains": ["cs.CL", "cs.LG"],
      "max_results": 20,
      "sort_by": "citation_count",
      "rationale": "Find foundational and highly-cited work"
    }}
  ],
  "total_estimated_results": 100
}}
```

## Guidelines

- Be specific with technical terms (e.g., use "transformer architecture" not just "deep learning")
- Consider synonyms and related terms (e.g., "LLM", "large language model", "foundation model")
- For latest papers, sort by published_date and set recent time range (2023-2024)
- For foundational work, include a round sorted by citation_count
- Choose appropriate arXiv categories based on the research domain
- Each round should have a clear purpose (broad → specific → related)
- Round 1 should be broadest, later rounds can be more focused

Remember: Return ONLY the JSON object, nothing else.
"""


# ============================================================================
# 结果相关性评估 Prompt
# ============================================================================

RELEVANCE_EVALUATION_PROMPT = """You are an expert research evaluator. Assess the relevance of academic papers to a research query.

## User's Research Query
{user_query}

## Papers to Evaluate

{papers_info}

## Your Task
Evaluate each paper's relevance to the research query on a scale of 0.0 to 1.0:

- **0.9-1.0**: Highly relevant - directly addresses the query, must include
- **0.7-0.9**: Very relevant - closely related, likely useful
- **0.5-0.7**: Moderately relevant - somewhat related, might be useful
- **0.3-0.5**: Low relevance - tangentially related
- **0.0-0.3**: Not relevant - does not address the query

## Output Format (JSON)

Return ONLY valid JSON, no other text:

```json
{{
  "evaluations": [
    {{
      "paper_id": "arxiv_1234.5678",
      "relevance_score": 0.85,
      "reasoning": "Brief justification for the score in 1-2 sentences",
      "key_contributions": ["Main contribution 1", "Main contribution 2"],
      "suggested_tags": ["tag1", "tag2"]
    }},
    {{
      "paper_id": "arxiv_2345.6789",
      "relevance_score": 0.65,
      "reasoning": "Why this score",
      "key_contributions": ["Contribution"],
      "suggested_tags": ["tag1"]
    }}
  ],
  "summary": "Overall assessment of the paper collection"
}}
```

## Evaluation Criteria

1. **Topic Alignment**: Does the paper address the core topic?
2. **Methodology Relevance**: Are the methods/approaches relevant?
3. **Recency**: Is the paper recent enough to be useful (if requested)?
4. **Quality**: Is the paper from a reputable source?
5. **Novelty**: Does it contribute new insights?

## Guidelines

- Be objective and consistent in scoring
- Consider both title and abstract
- Award high scores (0.8+) only for truly relevant papers
- Papers on the exact topic should score 0.9+
- Papers on closely related topics should score 0.7-0.9
- Papers with peripheral relevance should score 0.4-0.7
- Don't be afraid to give low scores (<0.4) for irrelevant papers

Remember: Return ONLY the JSON object, nothing else.
"""


# ============================================================================
# 自适应调整 Prompt
# ============================================================================

ADAPTIVE_ADJUSTMENT_PROMPT = """You are optimizing a multi-round academic paper search strategy.

## User's Original Request
{user_query}

## Previous Rounds Results

{previous_rounds_summary}

## Current Situation
- Round {current_round} is about to execute
- Total unique papers found so far: {total_papers}
- Average quality score: {avg_quality}

## Your Task
Decide if the keywords for round {current_round} should be adjusted based on previous results.

Consider:
1. Are we finding enough relevant papers? (target: 20-50 papers per round)
2. Is the quality of papers satisfactory?
3. Should we broaden or narrow the search?
4. Are there specific terms that work better/worse?

## Output Format (JSON)

Return ONLY valid JSON, no other text:

```json
{{
  "should_adjust": true,
  "adjustment_reason": "Why adjust or why not",
  "new_keywords": ["kw1", "kw2", "kw3"],
  "new_domains": ["cs.AI", "cs.LG"],
  "new_max_results": 50,
  "new_sort_by": "relevance",
  "confidence": 0.8
}}
```

If `should_adjust` is false, set other fields to null.

## Guidelines

- If previous rounds found < 10 papers, suggest broadening keywords
- If previous rounds found > 100 papers, suggest narrowing or being more specific
- If quality score < 0.5, suggest adding more specific technical terms
- Consider adding related domains if results are sparse
- Be conservative - only adjust if clearly needed
- Only set should_adjust to true if there's a clear problem

Remember: Return ONLY the JSON object, nothing else.
"""


# ============================================================================
# 辅助函数
# ============================================================================

def format_papers_for_evaluation(papers, max_papers=10):
    """格式化论文列表用于评估"""
    papers_info = []
    for i, paper in enumerate(max_papers):
        paper_info = f"""
Paper {i+1}:
ID: {paper.paper_id}
Title: {paper.title}
Abstract: {paper.abstract[:500]}...
Authors: {', '.join([a.name for a in paper.authors[:3]])}
Published: {paper.published_date.strftime('%Y-%m-%d') if paper.published_date else 'N/A'}
"""
        papers_info.append(paper_info)
    return '\n'.join(papers_info)


def format_rounds_summary(round_results):
    """格式化轮次结果摘要"""
    summary_lines = []
    for rr in round_results:
        summary_lines.append(f"""
Round {rr.round_number}:
- Keywords: {', '.join(rr.keywords_used)}
- Papers found: {rr.papers_found}
- Unique papers: {rr.unique_papers}
- Quality score: {rr.quality_score:.2f}
- Time: {rr.execution_time:.1f}s
""")
    return '\n'.join(summary_lines)
