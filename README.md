# AI Cost Optimizer CLI

**Real-time AI cost tracking, token attribution, GPU utilization monitoring, and intelligent model routing — all from your terminal.**

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CLI: click](https://img.shields.io/badge/CLI-click-green)](https://click.palletsprojects.com/)
[![VS Code](https://img.shields.io/badge/VS%20Code-Extension-007ACC?logo=visualstudiocode&logoColor=white)](https://marketplace.visualstudio.com/items?itemName=NeoResearchInc.heyneo)
[![Cursor](https://img.shields.io/badge/Cursor-Extension-6C47FF?logo=cursor&logoColor=white)](https://marketplace.cursorapi.com/items/?itemName=NeoResearchInc.heyneo)
[![NEO MCP](https://img.shields.io/badge/NEO-MCP-00E676?logo=serverless&logoColor=white)](https://docs.heyneo.com/neo-mcp)

> **Built autonomously by [NEO](https://www.heyneo.com)** — Your Autonomous AI Engineering Agent.  
> Deploy production AI pipelines, agents, and ML workflows from natural language — 10x faster.

<p align="center">
  <img src="assets/metrics-savings.svg" width="220" height="140" alt="42% savings" style="display:inline-block;margin:4px">
  <img src="assets/metrics-models.svg" width="220" height="140" alt="25 models" style="display:inline-block;margin:4px">
  <img src="assets/metrics-cost.svg" width="220" height="140" alt="Token-level pricing" style="display:inline-block;margin:4px">
  <img src="assets/metrics-gpu.svg" width="220" height="140" alt="GPU monitoring" style="display:inline-block;margin:4px">
  <img src="assets/metrics-shadow.svg" width="220" height="140" alt="Shadow AI scanner" style="display:inline-block;margin:4px">
  <img src="assets/metrics-cli.svg" width="220" height="140" alt="9 CLI commands" style="display:inline-block;margin:4px">
</p>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Features](#-features)
  - [1. Cost Tracker — Token-Level Attribution](#1-cost-tracker--token-level-attribution)
  - [2. GPU Monitor — Utilization & Alerts](#2-gpu-monitor--utilization--alerts)
  - [3. Model Router — Intelligent Routing Engine](#3-model-router--intelligent-routing-engine)
  - [4. Caching Advisor — Cost Savings Analysis](#4-caching-advisor--cost-savings-analysis)
  - [5. Shadow AI Scanner — DNS-Based Detection](#5-shadow-ai-scanner--dns-based-detection)
  - [6. Report Generator — Comprehensive Insights](#6-report-generator--comprehensive-insights)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [Command Reference](#-command-reference)
- [Example Workflows](#-example-workflows)
- [Cost-Savings Methodology](#-cost-savings-methodology)
- [Real-World Use Cases](#-real-world-use-cases)
- [Contributing](#-contributing)
- [License](#-license)

---

## 📌 Overview

NEO AI Cost Optimizer CLI (`neo-cost`) is a command-line toolkit designed for engineering teams who use AI/LLM APIs at scale. It answers critical questions:

- **"How much are we spending on AI per project, per model, per day?"**
- **"Are our GPUs being utilized efficiently?"**
- **"Could a cheaper model handle this task just as well?"**
- **"How much could caching save us?"**
- **"Is anyone in our organization using unauthorized AI services?"**

No external API keys needed. No cloud dependencies. Pricing is computed from a built-in database of 25+ models across 9 providers. GPU monitoring works in simulation mode when no NVIDIA GPU is present.

---

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                           neo-cost CLI (click)                            │
│                                                                          │
│   cost     gpu      route     cache     shadow    report    monitor      │
│   ─────   ─────   ───────   ───────   ───────   ───────   ───────      │
└──────────────────────────────────────────────────────────────────────────┘
         │         │         │          │         │          │
         ▼         ▼         ▼          ▼         ▼          ▼
┌─────────────┐ ┌─────────┐ ┌──────────┐ ┌─────────────┐ ┌────────┐
│ CostTracker │ │GPUMonit │ │ModelRoute│ │CachingAdvis │ │ShadowAI│
│             │ │ or      │ │ r        │ │ or          │ │Scanner │
│  ┌───────┐  │ │        │ │          │ │             │ │        │
│  │SQLite │  │ │pynvml +│ │PricingDB │ │PromptAnalys │ │dpkt +  │
│  │  DB   │  │ │ Demo   │ │ +        │ │ is +         │ │ Pcap   │
│  └───────┘  │ │ Mode   │ │Keyword   │ │SavingsCalc  │ │Parser  │
│             │ └─────────┘ │Classifier│ └─────────────┘ └────────┘
│  Per-call   │            └──────────┘
│  logging    │            ┌─────────────┐
│  Aggregated │            │ PRICING_DB  │
│  reports    │            │ (25 models) │
└─────────────┘            └─────────────┘
                                    ▲
                                    │
                              ┌──────────┐
                              │ config   │
                              │ (YAML)   │
                              └──────────┘
```

### Data Flow

1. **Cost Tracker** logs each API call (model, tokens, project) to a local SQLite database
2. **GPU Monitor** queries NVML for live metrics, or generates realistic simulations
3. **Model Router** classifies task complexity using keyword analysis and recommends the optimal model
4. **Caching Advisor** analyzes prompt patterns and estimates dollar savings from different caching strategies
5. **Shadow AI Scanner** parses DNS packet captures to detect unauthorized AI API usage
6. **Report Generator** aggregates data across all modules into actionable recommendations

---

## ✨ Features

### 1. Cost Tracker — Token-Level Attribution

Track every API call with precise cost attribution:

| Metric | Description |
|--------|-------------|
| **Per-call costing** | Prompt tokens × input price + completion tokens × output price |
| **Session tracking** | Group related calls into sessions for project-level analysis |
| **Model breakdowns** | See exactly what each model costs you |
| **Project breakdowns** | Allocate costs across teams or applications |
| **Time-series** | Daily cost trends over configurable periods |

**Sample output:**
```
💰 Cost Logged — gpt-4o
╭───────────────────┬──────────────╮
│ Metric            │ Value        │
├───────────────────┼──────────────┤
│ Model             │ gpt-4o       │
│ Provider          │ OpenAI       │
│ Project           │ test-project │
│ Prompt Tokens     │ 500          │
│ Completion Tokens │ 150          │
│ Total Tokens      │ 650          │
│ Input Cost        │ $0.001250    │
│ Output Cost       │ $0.001500    │
│ Total Cost        │ $ 0.002750   │
╰───────────────────┴──────────────╯
```

### 2. GPU Monitor — Utilization & Alerts

Monitor GPU health with real-time metrics and threshold-based alerts:

| Metric | Source |
|--------|--------|
| **GPU Utilization** | NVML or simulated random-walk |
| **Memory Usage** | Used / Total GB with percentage |
| **Temperature** | Live sensor reading in °C |
| **Power Draw** | Current and max power in Watts |
| **Alert Thresholds** | Configurable for temp, util, mem, power |

**Demo mode** generates realistic GPU metrics using a random-walk simulation — perfect for development and testing without dedicated hardware.

**Continuous monitoring** with `neo-cost gpu watch` shows a live-updating terminal dashboard with ASCII bar charts.

### 3. Model Router — Intelligent Routing Engine

Classifies task complexity and recommends cost-optimal models:

**Classification dimensions:**
- **Simple**: Summarization, translation, extraction, formatting
- **Complex**: Analysis, comparison, evaluation, troubleshooting
- **Creative**: Writing, composition, brainstorming, marketing
- **Code**: Implementation, debugging, refactoring, architecture

**Routing logic:**
- Low complexity → SLM (saves 60-90% vs frontier)
- Medium complexity → SLM with frontier fallback option
- High complexity → Frontier model for quality

**Cost/Quality Tradeoff Scoring:**
Each model receives a composite score based on:
1. Task-specific quality multiplier (frontier for complex/code, SLM for simple)
2. Per-call cost estimate
3. Token budget prediction

### 4. Caching Advisor — Cost Savings Analysis

Identifies caching opportunities with concrete dollar estimates:

| Strategy | Hit Rate | Best For |
|----------|----------|----------|
| **Exact Match** | ~15% | Repeated identical prompts |
| **Semantic** | ~25% | Similar meaning, different wording |
| **Prompt Caching** | ~40% | Shared system prefixes, templates |
| **TTL-Based** | ~20% | Time-bounded repeated queries |

Each strategy is evaluated with daily, monthly, and yearly savings projections based on your estimated call volume.

### 5. Shadow AI Scanner — DNS-Based Detection

Detects unauthorized AI API usage by analyzing DNS traffic:

**Detection database** includes 25+ known AI API domains across:
- OpenAI (api.openai.com, chatgpt.com)
- Anthropic (api.anthropic.com)
- Google (generativelanguage.googleapis.com)
- Groq (api.groq.com)
- DeepSeek (api.deepseek.com)
- Mistral, Cohere, HuggingFace, Replicate, Perplexity, Together AI, and more

**Risk scoring** considers:
- Number of queries to each AI domain
- Sensitivity of the service (API endpoints = higher risk than web UIs)
- Total unique AI services detected

**Sample PCAP generation** creates realistic test data with mixed benign and AI API DNS queries.

### 6. Report Generator — Comprehensive Insights

Aggregates data from all modules into a single actionable report:

```
╭────────────────────────── 💰 Savings Opportunities ──────────────────────────╮
│ Current Cost: $152.40                                                        │
│ Optimized Cost: $88.39                                                       │
│ Potential Savings: $64.01                                                    │
│ Savings %: 42.0%                                                             │
│ Route 60% of simple/medium tasks from frontier to SLM models                 │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Install from source

```bash
# Clone the repository
git clone https://github.com/your-org/neo-cost-optimizer.git
cd neo-cost-optimizer

# Create and activate virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .

# Verify installation
neo-cost --help
```

### Quick install via pip

```bash
pip install neo-cost
```

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `click` | ≥8.1 | CLI framework |
| `rich` | ≥13.0 | Beautiful terminal output (tables, panels, colors) |
| `nvidia-ml-py` | ≥12.535 | NVIDIA GPU monitoring (optional, graceful fallback) |
| `dpkt` | ≥1.9.8 | DNS packet capture parsing |
| `tabulate` | ≥0.9.0 | Table formatting |
| `PyYAML` | ≥6.0 | Configuration file parsing |

---

## 🚀 Quick Start

```bash
# Track a single API call
neo-cost cost log gpt-4o --prompt-tokens 500 --completion-tokens 150 --project my-app

# View cost summary
neo-cost cost summary

# Check GPU status (simulation mode)
neo-cost gpu status --demo

# Get model routing recommendation
neo-cost route "Write a Python function to sort a list of dictionaries"

# Analyze caching strategy
neo-cost cache "You are a helpful assistant. Summarize the following text:" --volume 5000

# Scan for shadow AI usage (generates sample data automatically)
neo-cost shadow scan

# Generate a comprehensive report
neo-cost report

# List all models with pricing
neo-cost models

# Show current configuration
neo-cost config
```

---

## ⚙ Configuration

Configuration is stored in `~/.config/neo-cost/config.yaml` (or `$XDG_CONFIG_HOME/neo-cost/config.yaml`). Created automatically on first run.

### Default configuration

```yaml
cost_tracker:
  db_path: ~/.neo-cost/cost_tracker.db
  default_project: default

gpu_monitor:
  poll_interval: 2.0
  temp_threshold_c: 85
  util_threshold_pct: 95
  memory_threshold_pct: 90
  power_threshold_w: 400
  demo_mode: false

model_router:
  default_slm: gpt-4o-mini
  default_frontier: gpt-4o
  token_budget_warning_pct: 80

caching_advisor:
  min_similarity: 0.7
  default_ttl_hours: 24
  cache_hit_cost_reduction_pct: 90

shadow_ai:
  sample_pcap_path: ~/.neo-cost/shadow_ai_sample.pcap
  risk_score_threshold: 5

reporting:
  output_dir: ~/.neo-cost/reports
  default_format: terminal
```

### Customizing thresholds

```bash
# Edit config file directly
nano ~/.config/neo-cost/config.yaml

# Or view current config
neo-cost config
```

---

## 📖 Command Reference

### `neo-cost cost`

| Subcommand | Description | Key Options |
|-----------|-------------|-------------|
| `log` | Log an API call | `--prompt-tokens`, `--completion-tokens`, `--project`, `--session` |
| `summary` | Cost summary with breakdowns | `--days` |
| `status` | Current tracker status | `--project` |
| `recent` | Recent cost log entries | `--limit` |

### `neo-cost gpu`

| Subcommand | Description | Key Options |
|-----------|-------------|-------------|
| `status` | Current GPU metrics | `--demo` |
| `watch` | Live monitoring dashboard | `--demo`, `--interval` |

### `neo-cost route`

Direct command for model routing recommendations.

| Option | Description |
|--------|-------------|
| `--tokens` | Estimated token count |
| `--slm` | Preferred SLM model |
| `--frontier` | Preferred frontier model |

### `neo-cost cache`

Direct command for caching strategy analysis.

| Option | Description |
|--------|-------------|
| `--volume` | Daily call volume (default: 1000) |
| `--ttl` | TTL in hours (default: 24) |

### `neo-cost shadow`

| Subcommand | Description | Key Options |
|-----------|-------------|-------------|
| `scan` | Scan pcap for AI domains | `--pcap` |
| `generate` | Generate sample pcap | — |

### Other commands

| Command | Description |
|---------|-------------|
| `report` | Comprehensive cost optimization report |
| `models` | List all models with pricing |
| `config` | Show current configuration |
| `monitor` | Interactive real-time monitoring dashboard |

---

## 💡 Example Workflows

### Workflow 1: Daily Cost Review

```bash
# 1. Log all your API calls (integrate into your app or batch log)
neo-cost cost log gpt-4o --prompt-tokens 15000 --completion-tokens 3000 --project production
neo-cost cost log gpt-4o-mini --prompt-tokens 50000 --completion-tokens 10000 --project production

# 2. Get daily summary
neo-cost cost summary --days 1

# 3. Generate full report
neo-cost report --days 7
```

### Workflow 2: Model Selection Decision

```bash
# Compare routing for different task types
neo-cost route "Translate this document to Spanish"
neo-cost route "Debug this production issue with the microservice"
neo-cost route "Write a marketing campaign for our new product"
```

### Workflow 3: Shadow AI Audit

```bash
# 1. Capture DNS traffic on your network (using tcpdump)
sudo tcpdump -i eth0 port 53 -w network_traffic.pcap

# 2. Scan with neo-cost
neo-cost shadow scan --pcap network_traffic.pcap

# 3. Review the risk report and take action
```

### Workflow 4: Caching ROI Analysis

```bash
# Analyze your most common prompt patterns
neo-cost cache "You are a customer support agent..." --volume 10000
neo-cost cache "Summarize the following article:" --volume 5000
```

### Workflow 5: GPU Capacity Planning

```bash
# Monitor GPU over time
neo-cost gpu watch --interval 5

# Check current status
neo-cost gpu status
```

---

## 📊 Cost-Savings Methodology

### How savings are calculated

The cost-optimization engine uses a multi-factor scoring system:

```
Model Score = QualityMultiplier(TaskType, ModelCategory) / Cost
```

**Quality Multiplier Table:**

| Task Type | Frontier Models | SLM Models |
|-----------|----------------|------------|
| Simple | 1.5× (over-engineered) | 0.6× (efficient) |
| Medium | 0.8× (good fit) | 1.0× (cost-effective) |
| Complex/Code | 0.5× (ideal) | 2.0× (may lack capability) |

**Savings estimation logic:**
1. Current model mix is analyzed from cost tracker data
2. Each task is classified by complexity
3. Alternative SLM routing is proposed for simple/medium tasks
4. Average savings of ~70% per rerouted call is applied
5. Realistic adoption rate of 60% is assumed (not all tasks are suitable)

### Caching savings calculation

```
Savings = DailyVolume × CacheHitRate × CostPerCall × 0.9
```

The 0.9 factor represents the 90% cost reduction when serving from cache (no LLM inference needed).

---

## 🏢 Real-World Use Cases

### Engineering Teams
- **Track per-feature AI costs** across development sprints
- **Optimize model selection** for different product features
- **Monitor GPU utilization** in CI/CD pipelines

### FinOps / Cloud Cost Teams
- **Allocate AI costs** to business units and projects
- **Identify cost anomalies** with daily time-series tracking
- **Audit shadow AI usage** before it becomes a security risk

### AI Platform Teams
- **Build an internal model gateway** with routing recommendations
- **Implement caching** for high-volume inference endpoints
- **Create chargeback reports** for internal AI consumers

### Security Teams
- **Detect unauthorized AI API usage** in corporate networks
- **Identify data exfiltration risks** from shadow AI tools
- **Enforce AI usage policies** with DNS-level monitoring

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. **Fork** the repository
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** with clear commit messages
4. **Run the tests**: `python -m pytest test_suite/`
5. **Submit a pull request**

### Development Setup

```bash
git clone https://github.com/your-org/neo-cost-optimizer.git
cd neo-cost-optimizer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

### Coding Standards

- Follow PEP 8 for Python code
- Use type hints for all function signatures
- Write tests for new features in `test_suite/`
- Update the README if adding or changing CLI commands

### Adding Models

To add a new model to the pricing database, edit `neo_cost/pricing_db.py`:

```python
"model-name": {
    "provider": "Provider Name",
    "input_price_per_mtok": 1.50,
    "output_price_per_mtok": 6.00,
    "context_window": 128000,
    "category": "frontier",  # or "slm"
    "description": "Model description",
},
```

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">
  <sub>Built with ❤️ by NEO Engineering</sub>
</div>