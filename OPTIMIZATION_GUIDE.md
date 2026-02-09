# Anthropic Token Optimization Guide

**Maximize efficiency and minimize costs with smart token usage strategies.**

---

## Model Selection Strategy

### When to Use Each Model

| Model | Best For | Avoid For | Cost Factor |
|-------|----------|-----------|-------------|
| **Haiku** | Simple tasks, quick responses, bulk processing | Complex reasoning, creative writing | 1x (baseline) |
| **Sonnet** | Coding, analysis, most general tasks | Simple yes/no questions | 12x more than Haiku |
| **Opus** | Complex reasoning, research, critical analysis | Simple tasks, routine work | 60x more than Haiku |

### Cost Comparison (Input/Output per 1M tokens)

```
Haiku:  $0.25 / $1.25   = $1.50 total
Sonnet: $3.00 / $15.00  = $18.00 total  
Opus:   $15.00 / $75.00 = $90.00 total
```

**Savings opportunity:** Using Haiku instead of Opus for simple tasks = **98% cost reduction**

---

## Prompt Optimization

### 1. Be Concise but Clear

❌ **Inefficient:**
```
I was wondering if you could please help me understand what this Python code does. I'm trying to learn programming and I came across this function but I'm not sure what it's supposed to do. Could you explain it step by step? Here's the code: def factorial(n): ...
```

✅ **Optimized:**
```
Explain this Python function step by step:
def factorial(n): ...
```

**Savings:** ~40 tokens → ~15 tokens (60% reduction)

### 2. Use System Prompts

Instead of repeating context in every message, use system prompts for persistent context.

❌ **Inefficient:** Repeating "You are a Python expert..." in every message
✅ **Optimized:** Set once as system prompt

### 3. Batch Similar Requests

❌ **Inefficient:** 5 separate requests to analyze different functions
✅ **Optimized:** One request with all 5 functions

---

## Context Management

### Understanding Context Windows

| Model | Context Limit | Typical Usage | When to Compact |
|-------|---------------|---------------|-----------------|
| Haiku | 200K tokens | ~150 pages | At 80% capacity |
| Sonnet | 200K tokens | ~150 pages | At 80% capacity |
| Opus | 200K tokens | ~150 pages | At 80% capacity |

### Context Efficiency Tips

1. **Monitor Usage:** Check `context: X/200k` in session status
2. **Compact Early:** Don't wait for 100% - compact at 80%
3. **Clear Unnecessary:** Remove old conversation threads
4. **Summarize:** Replace long discussions with summaries

### Context Cost Impact

```
At 80% context (160K tokens):
- Every message includes 160K input tokens
- Simple "hello" costs $0.48 in input tokens alone (Sonnet)
```

**Strategy:** Compact frequently to keep context lean.

---

## Advanced Optimization

### 1. Model Switching Mid-Session

```python
# Start with Haiku for simple tasks
"Can you write a simple Python function to add two numbers?"

# Switch to Sonnet for complex work
/model sonnet
"Now optimize this function for performance and add error handling"

# Switch back to Haiku for simple follow-up
/model haiku  
"Does this look correct?"
```

### 2. Task-Specific Model Choice

| Task Type | Recommended Model | Reasoning |
|-----------|------------------|-----------|
| Code review | Sonnet | Good balance of capability/cost |
| Bug fixing | Sonnet | Needs reasoning but not max complexity |
| Architecture design | Opus | Complex reasoning required |
| Simple questions | Haiku | Fast and cheap |
| Documentation | Sonnet | Good writing, moderate complexity |
| Research | Opus | Deep analysis needed |

### 3. Output Length Optimization

**Remember:** Output tokens cost more than input tokens.

❌ **Wasteful:** "Give me a detailed explanation with examples..."
✅ **Efficient:** "Explain briefly with one example"

**Cost difference:**
- Brief response (100 tokens): $0.10 (Sonnet)
- Detailed response (500 tokens): $0.75 (Sonnet)

---

## Cost Monitoring

### Daily Budget Guidelines

| Usage Level | Daily Budget | Models to Focus On |
|-------------|--------------|-------------------|
| Light | $5 | Mostly Haiku, some Sonnet |
| Moderate | $15 | Sonnet primary, limited Opus |
| Heavy | $30+ | All models as needed |

### Warning Signs

🚨 **High Cost Indicators:**
- Daily spending > $20
- Opus usage > 30% of total
- Context usage consistently > 70%
- Average cost per request > $0.50

### Monitoring Commands

```bash
# Check current usage
python cli.py status

# Model breakdown
python cli.py models --days 7

# Get optimization suggestions
python cli.py suggestions
```

---

## Integration with OpenClaw

### Session Model Override

```bash
# Override session model
/model haiku    # Switch to cheaper model
/model sonnet   # Switch to balanced model
/model opus     # Switch to most capable model
/model default  # Reset to default
```

### Tracking Integration

The tracker can integrate with OpenClaw to automatically log usage:

```python
# In OpenClaw config
"tools": {
  "usage_tracking": {
    "enabled": true,
    "tracker_url": "http://localhost:8080/api/track"
  }
}
```

---

## Real-World Scenarios

### Scenario 1: Code Development

```
1. Planning (Opus): "Design architecture for REST API"
2. Implementation (Sonnet): "Write Python Flask endpoints" 
3. Testing (Haiku): "Write unit tests for this function"
4. Documentation (Sonnet): "Create API documentation"
```

**Estimated cost:** $2.50 vs $15.00 (all Opus)

### Scenario 2: Research Project

```
1. Initial research (Opus): Complex analysis
2. Data processing (Sonnet): Code for data handling
3. Simple queries (Haiku): Quick fact checking
4. Final writeup (Sonnet): Structured output
```

### Scenario 3: Learning/Education

```
1. Concept explanation (Sonnet): Balanced depth
2. Code examples (Haiku): Simple demonstrations  
3. Advanced topics (Opus): Deep understanding
4. Q&A (Haiku): Quick clarifications
```

---

## Automation Tips

### Automatic Model Selection

Create rules based on keywords:

```python
KEYWORD_MODEL_MAP = {
    'explain': 'haiku',
    'analyze': 'sonnet', 
    'research': 'opus',
    'code': 'sonnet',
    'debug': 'sonnet',
    'design': 'opus'
}
```

### Cost Alerts

Set up automatic alerts:
- Daily spending > $15
- Single request > $2
- Context usage > 80%
- Unusual model usage patterns

---

## Best Practices Summary

1. **Start with Haiku** for new tasks, escalate if needed
2. **Use Sonnet** as the workhorse for most development
3. **Reserve Opus** for complex reasoning and research
4. **Monitor context usage** regularly
5. **Batch similar requests** when possible
6. **Be specific in prompts** to avoid back-and-forth
7. **Use the dashboard** to track patterns
8. **Set daily budgets** and stick to them

---

## Cost Calculations

### Example Daily Usage

```
Morning planning (Opus):     $2.50
Code development (Sonnet):   $8.00
Testing/debugging (Haiku):   $0.50
Documentation (Sonnet):      $1.50
Ad-hoc questions (Haiku):    $0.25

Total daily cost:           $12.75
```

### Optimization Impact

```
Before optimization:  $45/day (all Opus)
After optimization:   $12/day (mixed models)
Savings:             73% reduction
```

---

**Remember:** The goal is to match model capabilities to task complexity. Don't use a sledgehammer to crack a nut! 🔨🥜