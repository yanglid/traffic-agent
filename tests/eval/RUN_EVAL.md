# Traffic Agent Evaluation

Quick guide to evaluate your traffic agent's performance using AI judges.

## Quick Start

### 1. Setup API Keys

Add to your `.env` file:
```bash
OPENAI_API_KEY=your_openai_api_key
LANGSMITH_API_KEY=your_langsmith_api_key
```

Get keys from:
- [OpenAI Platform](https://platform.openai.com/api-keys)
- [LangSmith](https://smith.langchain.com/)

### 2. Run Evaluation

```bash
# Comprehensive evaluation (recommended)
python -m tests.eval.comprehensive_langsmith_eval

# Quick tool usage check
python -m tests.eval.langsmith_eval
```

The comprehensive evaluation will:
- Test 10 different scenarios
- Score responses using GPT-4o judges
- Show results and pass rates

## What Gets Evaluated

The system tests 5 key areas:

| Area | What it checks | Good score |
|------|----------------|------------|
| **Time Awareness** | Shows current time, focuses on future | 75%+ |
| **Mobile Friendly** | Plain text, clear structure | 85%+ |
| **Traffic Analysis** | Traffic conditions, travel times | 60%+ |
| **Actionability** | Specific actions, clear next steps | 60%+ |
| **Overall Quality** | Complete, relevant, practical | 65%+ |

## Understanding Results

### Scoring
- **0.0** = Poor (criteria not met)
- **0.5** = Good (critical criteria met)
- **1.0** = Excellent (all criteria met)

### Sample Output
```
Time Awareness:     Average Score: 0.778    Pass Rate: 77.8%
Mobile Friendly:    Average Score: 0.917    Pass Rate: 87.5%
Traffic Analysis:   Average Score: 0.562    Pass Rate: 62.5%
Actionability:      Average Score: 0.625    Pass Rate: 62.5%
Overall Quality:    Average Score: 0.562    Pass Rate: 62.5%

Overall Average: 0.646
```

## Test Scenarios

The evaluation runs these 10 test prompts:

1. "What's the current traffic situation for my commute?"
2. "When is the best time to leave to avoid heavy traffic today?"
3. "What meetings do I have remaining today?"
4. "Which of my meetings today require me to be in the office?"
5. "I have a meeting at 3:30 PM. When should I leave and what route should I take?"
6. "Optimize my commute schedule for the rest of today based on my meetings and traffic patterns."
7. "My usual route has heavy traffic. What are my alternative options?"
8. "Traffic is really bad today. Should I work from home instead?"
9. "Help me plan the most efficient day considering my schedule and traffic patterns."
10. "What should I do if I get stuck in unexpected traffic on my way to my 3:30 PM meeting?"

## View Detailed Results

After running evaluation, visit [smith.langchain.com](https://smith.langchain.com/) to see:
- Individual response analysis
- Judge reasoning for each score
- Comparison across different runs

## Troubleshooting

**Rate limits?** Evaluation continues, some responses may be skipped.

**Missing keys?** Check your `.env` file:
```bash
python -c "import os; print('OPENAI_API_KEY:', bool(os.getenv('OPENAI_API_KEY')))"
```

**Import errors?** Install dependencies:
```bash
pip install langsmith openai pydantic
```

## Quick Tool Test

For a faster check, run the tool usage evaluation:
```bash
python -m tests.eval.langsmith_eval
```

This just tests if the agent calls the right tools (calendar, maps, etc.).