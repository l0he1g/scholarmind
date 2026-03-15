"""
经验抽取 Prompts

设计原则：
1. 明确输出格式（JSON）
2. 提供示例说明
3. 强调结构化抽取
4. 要求解释和理由
"""

# ============================================
# 1. 研究方法论抽取 Prompt
# ============================================

METHODOLOGY_EXTRACTION_PROMPT = """You are an expert research methodology analyst. Your task is to extract the research methodology from an academic paper.

## Paper Information

Title: {title}

Abstract: {abstract}

Methodology Section: {methodology_section}

Introduction: {introduction}

## Extraction Task

Please analyze the methodology section and extract the following information in JSON format:

```json
{{
  "paradigm": "The research paradigm (e.g., empirical study, theoretical analysis, mixed methods, simulation, case study)",
  "method_name": "The core method/approach name (e.g., Transformer-based model, GNN, reinforcement learning, statistical analysis)",
  "description": "A clear, concise description of the method (2-3 sentences)",
  "innovation": "What is novel about this method? What makes it different from prior work?",
  "novelty_score": 0.8,
  "components": ["List of technical components or modules used"],
  "applicable_domains": ["Domains where this method can be applied"],
  "applicable_problem_types": ["Types of problems this method is suitable for"],
  "assumptions": ["Key assumptions made by this method"],
  "limitations": ["Limitations of this method"],
  "advantages": ["Advantages of this method"],
  "disadvantages": ["Disadvantages or trade-offs"],
  "reasoning": "Why did the authors choose this method? What is the logical justification?"
}}
```

## Guidelines

1. Be specific and technical - extract actual method names, not generic descriptions
2. Focus on what is NEW in this paper, not what is standard practice
3. Identify the KEY innovation - what is the main contribution?
4. Consider the method's applicability - could it be used for other problems?
5. Note any assumptions or prerequisites for using this method

## Output Requirements

- Return ONLY the JSON object, no other text
- Use concrete technical terms
- If information is not available, use empty strings or arrays
- The novelty_score should be between 0.0 and 1.0
"""


# ============================================
# 2. 问题分解抽取 Prompt
# ============================================

PROBLEM_DECOMPOSITION_PROMPT = """You are an expert at analyzing problem-solving strategies. Your task is to extract how the authors decomposed the main research problem into sub-problems.

## Paper Information

Title: {title}

Abstract: {abstract}

Introduction: {introduction}

Methodology: {methodology}

## Extraction Task

Please analyze the paper structure and extract the problem decomposition pattern in JSON format:

```json
{{
  "original_problem": "The main problem the paper addresses (1-2 sentences)",
  "problem_type": "Category of the problem (e.g., optimization, classification, generation, reasoning, control)",
  "difficulty": 0.7,
  "decomposition_strategy": "Name of the decomposition approach (e.g., divide-and-conquer, hierarchical decomposition, modular design, pipeline)",
  "decomposition_logic": "Explain the reasoning behind this decomposition. Why break it down this way?",
  "sub_problems": [
    {{
      "id": "sp1",
      "description": "First sub-problem",
      "difficulty": 0.6,
      "dependencies": []
    }},
    {{
      "id": "sp2",
      "description": "Second sub-problem",
      "difficulty": 0.5,
      "dependencies": ["sp1"]
    }}
  ],
  "pattern": "The general decomposition pattern (e.g., sequential, parallel, hierarchical, iterative)",
  "solution_order": ["sp1", "sp2"]
}}
```

## Guidelines

1. Identify the MAIN problem the paper is solving
2. Break down how this problem is decomposed into manageable parts
3. Note dependencies between sub-problems (which must be solved first?)
4. Identify the general decomposition pattern that could be reused
5. Consider the difficulty of each component

## Output Requirements

- Return ONLY the JSON object
- Assign meaningful IDs to sub-problems (sp1, sp2, etc.)
- Difficulty scores should reflect relative complexity (0.0-1.0)
- Dependencies should reference other sub-problem IDs
- If the paper doesn't explicitly decompose the problem, create a logical decomposition
"""


# ============================================
# 3. 实验设计抽取 Prompt
# ============================================

EXPERIMENT_DESIGN_PROMPT = """You are an expert experimental design analyst. Your task is to extract the experimental methodology and evaluation strategy from the paper.

## Paper Information

Title: {title}

Abstract: {abstract}

Experiments Section: {experiments_section}

Results Section: {results_section}

## Extraction Task

Please analyze the experimental setup and extract the following in JSON format:

```json
{{
  "objectives": ["List of experimental objectives"],
  "datasets": ["Names of datasets used"],
  "dataset_selection_reason": "Why were these datasets chosen? What properties do they have?",
  "metrics": [
    {{
      "name": "Metric name (e.g., F1 score, BLEU, accuracy, perplexity)",
      "description": "What this metric measures",
      "why_chosen": "Why was this specific metric chosen over alternatives?"
    }}
  ],
  "baselines": [
    {{
      "name": "Baseline method name",
      "reason": "Why compare against this baseline? What does it represent?"
    }}
  ],
  "train_test_split": "Description of data splitting strategy (if applicable)",
  "hyperparameter_settings": "Key hyperparameter choices and how they were set",
  "statistical_tests": ["Statistical significance tests used (if any)"],
  "ablation_design": "Description of ablation studies (if any)"
}}
```

## Guidelines

1. Identify the key evaluation metrics and why they matter for this problem
2. Understand the baseline selection strategy - what are they comparing against?
3. Note any important experimental design decisions (data splits, hyperparameters)
4. Look for ablation studies that validate design choices
5. Consider what makes this evaluation rigorous or trustworthy

## Output Requirements

- Return ONLY the JSON object
- Be specific about dataset names and metric names
- Explain the rationale behind choices (why this dataset? why this metric?)
- If ablation studies exist, describe what they were testing
"""


# ============================================
# 4. 失败经验抽取 Prompt
# ============================================

FAILURE_EXPERIENCE_PROMPT = """You are an expert at learning from failure. Your task is to extract what didn't work in this research and what lessons were learned.

## Paper Information

Title: {title}

Limitations Section: {limitations}

Discussion Section: {discussion}

Methodology Section: {methodology}

## Extraction Task

Please analyze the paper for failed attempts, abandoned approaches, and lessons learned. Extract in JSON format:

```json
{{
  "failures": [
    {{
      "attempted_approach": "What approach was tried that didn't work?",
      "why_failed": "Why did it fail? What was the fundamental issue?",
      "lessons_learned": "What insight was gained from this failure?",
      "alternative_solution": "What was done instead? (if mentioned)"
    }}
  ]
}}
```

## Guidelines

1. Look for explicit mentions of "we tried X but it didn't work"
2. Check limitations section for acknowledged weaknesses
3. Look in discussion for reflections on what could be improved
4. Identify negative results - what was learned from failures?
5. Consider what approaches were NOT taken and why

## Output Requirements

- Return ONLY the JSON object
- Each failure should have a clear cause-effect relationship
- Focus on actionable insights - what can future researchers learn?
- If no failures are explicitly mentioned, look for implicit limitations or challenges
- It's OK to have an empty array if the paper doesn't discuss failures
"""


# ============================================
# 5. 领域知识抽取 Prompt
# ============================================

DOMAIN_KNOWLEDGE_PROMPT = """You are an expert knowledge extractor. Your task is to identify key concepts, theorems, and domain-specific knowledge from the paper.

## Paper Information

Title: {title}

Abstract: {abstract}

Introduction: {introduction}

Methodology: {methodology}

Related Work: {related_work}

## Extraction Task

Please extract domain knowledge in JSON format:

```json
{{
  "domain": "Primary domain/field (e.g., natural language processing, computer vision, reinforcement learning)",
  "key_concepts": [
    {{
      "concept": "Concept name",
      "definition": "Clear definition (1-2 sentences)",
      "importance": 0.8,
      "related_concepts": ["Related concept 1", "Related concept 2"]
    }}
  ],
  "key_theorems": ["Important theorems, laws, or principles cited/used"],
  "common_tools": ["Frameworks, libraries, or tools commonly used in this domain"],
  "best_practices": ["Domain-specific best practices mentioned or implied"]
}}
```

## Guidelines

1. Identify technical terms that are central to the paper
2. Extract definitions of key concepts (how would you explain this to a newcomer?)
3. Note important theorems or theoretical foundations
4. List common tools/frameworks used in this domain
5. Identify implicit best practices - what is considered "standard" or "good practice"?

## Output Requirements

- Return ONLY the JSON object
- Concepts should be fundamental to understanding the paper
- Importance scores should reflect centrality to the paper (0.0-1.0)
- Include definitions that would help someone new to the field
"""


# ============================================
# 6. 推理模式抽取 Prompt
# ============================================

REASONING_PATTERN_PROMPT = """You are an expert at identifying reasoning patterns and thought processes. Your task is to extract the logical reasoning chains used in this research.

## Paper Information

Title: {title}

Abstract: {abstract}

Introduction: {introduction}

Methodology: {methodology}

## Extraction Task

Please extract reasoning patterns in JSON format:

```json
{{
  "patterns": [
    {{
      "pattern_name": "Name of this reasoning pattern",
      "context": "When/where is this pattern applicable?",
      "steps": [
        {{
          "step_number": 1,
          "description": "What is done in this step?",
          "rationale": "Why this step? What is the logical justification?"
        }},
        {{
          "step_number": 2,
          "description": "Next step",
          "rationale": "Reasoning behind this step"
        }}
      ],
      "key_insights": ["Key insights or principles that emerge from this pattern"]
    }}
  ]
}}
```

## Guidelines

1. Identify the logical flow of the research - how do the authors think through the problem?
2. Look for chains of reasoning (A leads to B leads to C)
3. Note any creative problem-solving approaches
4. Extract patterns that could be applied to other problems
5. Focus on the THINKING process, not just the doing

## Output Requirements

- Return ONLY the JSON object
- Each step should have clear rationale - WHY was this step taken?
- Patterns should be generalizable (not specific to exact implementation)
- Key insights should capture the wisdom/intuition behind the approach
- Multiple patterns can be extracted if different reasoning strategies are used
"""


# ============================================
# 汇总
# ============================================

__all__ = [
    'METHODOLOGY_EXTRACTION_PROMPT',
    'PROBLEM_DECOMPOSITION_PROMPT',
    'EXPERIMENT_DESIGN_PROMPT',
    'FAILURE_EXPERIENCE_PROMPT',
    'DOMAIN_KNOWLEDGE_PROMPT',
    'REASONING_PATTERN_PROMPT'
]
