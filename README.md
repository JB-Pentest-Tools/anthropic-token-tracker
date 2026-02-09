# Anthropic Token Tracker

🚀 **LIVE DEPLOYMENT**: http://192.168.1.138:8082 (JB-Pentest-Tools Infrastructure)


**Monitor and optimize your Anthropic API usage across models and sessions.**

## Features

- 📊 **Usage Dashboard** - Real-time token consumption tracking
- 💰 **Cost Analysis** - Model comparison and spending insights  
- 🎯 **Optimization Tips** - Recommendations to maximize token efficiency
- 📈 **Historical Trends** - Usage patterns over time
- 🔄 **OpenClaw Integration** - Track usage within OpenClaw sessions

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY="your-key-here"

# Start the dashboard
python3 dashboard_server.py

# Open browser to http://192.168.1.138:8082
```

## Components

| File | Purpose |
|------|---------|
| `dashboard/index.html` | Web dashboard interface |
| `scripts/usage_tracker.py` | Token usage analysis |
| `scripts/cost_calculator.py` | Model cost comparisons |
| `scripts/optimizer.py` | Usage optimization recommendations |
| `dashboard_server.py` | Local web server |

## Model Comparison (as of 2026-02-09)

| Model | Price (per M tokens) | Use Case | Relative Speed |
|-------|---------------------|----------|----------------|
| **Claude 3 Haiku** | $0.25 / $1.25 | Fast tasks, simple coding | ⚡⚡⚡ |
| **Claude 3.5 Sonnet** | $3.00 / $15.00 | Code, analysis, most tasks | ⚡⚡ |
| **Claude 3 Opus** | $15.00 / $75.00 | Complex reasoning, research | ⚡ |
| **Claude 3.5 Sonnet New** | $3.00 / $15.00 | Latest capabilities | ⚡⚡ |

*Prices: Input / Output*

## Optimization Strategies

### 1. Model Selection
- **Use Haiku for:** Simple tasks, quick responses, bulk processing
- **Use Sonnet for:** Coding, analysis, most general tasks
- **Use Opus for:** Complex reasoning, research, critical thinking

### 2. Prompt Optimization
- Be concise but clear
- Use system prompts for context
- Batch similar requests
- Use conversation memory efficiently

### 3. Context Management
- Monitor context window usage
- Use compaction when needed
- Clear unnecessary context

### 4. Session Management
- Use appropriate model per task
- Switch models mid-session when needed
- Monitor token burn rate

## Installation

```bash
git clone https://github.com/JB-Pentest-Tools/anthropic-token-tracker.git
cd anthropic-token-tracker
pip install -r requirements.txt
```

## Configuration

Create `config.json`:
```json
{
  "anthropic_api_key": "your-key-here",
  "dashboard_port": 8080,
  "update_interval": 60,
  "alert_thresholds": {
    "daily_cost": 10.00,
    "hourly_tokens": 100000
  }
}
```

## Usage with OpenClaw

The tracker can integrate with OpenClaw to monitor usage:

```bash
# Add to OpenClaw config
"tools": {
  "usage_tracking": {
    "enabled": true,
    "tracker_url": "http://192.168.1.138:8082/api/track"
  }
}
```

## Cost Calculation

Current pricing (Feb 2026):
- **Input tokens:** Count prompt + context
- **Output tokens:** Count generated response
- **Context matters:** Large context = higher input costs

## Dashboard Features

- 📊 Real-time usage graphs
- 💰 Cost breakdown by model
- 📈 Usage trends (hourly/daily/weekly)
- 🚨 Spending alerts
- 💡 Optimization suggestions
- 📋 Session breakdowns

---

*Part of [JB-Pentest-Tools](https://github.com/JB-Pentest-Tools)*