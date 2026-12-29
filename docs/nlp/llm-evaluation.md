# LLM evaluation

## Sources

Based on the Stanford CME 295 lectures (Autumn 2025) [@stanford_cme295_2025].

## Rule-based metrics

Premises: 

- Natural language may comes up in many versions, which as just as good: we need a flexible metric

Limitations:

- Do not take into account stylistic variations
- Bad empirical correlation with human ratings
- Always requires human ratings


### METEOR

- $\text{METEOR} = F_{\text{mean}} \times (1 - p)$

### BLEU

### ROUGE

## LLM-as-a-Judge

Idea: use LLM to rate the quality of response. 
![LLM-as-a-Judge](img/llm-as-a-judge.png)

!!! note

    Usually, asking the LLM to output motivation before score improve performance of the Judge, since it promotes
    a "Chain-of-Thought" mode

!!! tip "Output enforcement (structured output)"

    Main provider allow to use techniques to enforce output format

Two main versions:
- Pointwise Judges 
- Pairwise Judges (comparison between responses)

### Benefits

- No need for ground truth (in general cases)
- Gives a rationale (interpretability)

### What can go wrong

- Position Bias
- Verbosity Bias
- Self-enhancement bias

### Best practices

- Crisp guidelines
- Binary over granular scores
- Rationale before score
- Careful to biases
- Calibrate with human judgments
- Low temperature for reproducibility

### Factuality

Current practice:

1. Fact Decomposition: going from the original text to a set of facts
2. [optional] Facts Weighting

## Benchmarks

### MMLU