# NEO-AI-Cost-Optimizer-CLI

## Goal
Build a fully-functional CLI tool (`neo-cost`) with 5 core features: token-level cost attribution, GPU utilization monitoring, intelligent model routing, caching strategy recommendations, and shadow AI detection via DNS. Each feature verified end-to-end.

## Research Summary
- **Model pricing (2026)**: GPT-4o ($2.50/$10 per M tokens), Claude Sonnet 4.6 ($3/$15), Gemini 2.5 Flash ($0.15/$0.60), DeepSeek V3 ($0.27/$1.10), Claude Haiku 3.5 ($0.80/$4), GPT-4o-mini ($0.15/$0.60). Source: prompt-pricing.vercel.app, benchlm.ai
- **GPU monitoring**: pynvml (nvidia-ml-py) is the standard Python binding for NVML. Works on any NVIDIA GPU system. Falls back gracefully when no GPU present.
- **Model routing**: Production systems achieve 40-98% cost reduction using task complexity scoring, token budget estimation, and SLM-first routing with fallback to frontier models.
- **Shadow AI detection**: DNS query analysis via dpkt/scapy on pcap captures, cross-referenced against known AI/LLM API domains.
- **No GPU** in this sandbox — all GPU monitoring code will have graceful fallback and simulated demo mode.

## Approach
Modular Python CLI using `click` for commands, `rich` for beautiful terminal output, `pynvml` for GPU monitoring (fallback gracefully), `dpkt` for DNS parsing. Each feature is a self-contained module. Pricing data built into a JSON database. Report generation with rich tables and exportable JSON/CSV.

## Subtasks
1. **Project scaffolding + pricing database** — Create project structure, setup.py, requirements.txt, pricing_db.py with all major 2026 model pricing, config system
2. **Cost tracker module** — Token-level cost attribution (prompt vs completion), tracking sessions, logging to local SQLite db, cost aggregation reports
3. **GPU monitor module** — pynvml integration for NVIDIA GPU monitoring (utilization, memory, power, temp), graceful fallback when no GPU, simulated demo mode, alerts for threshold breaches
4. **Model router module** — Intelligent routing engine: task complexity classifier, SLM vs Frontier LLM recommendations, cost/quality tradeoff scoring, token budget estimation
5. **Caching advisor module** — Analyzes prompt patterns, recommends semantic caching, prompt caching, TTL-based caching strategies with cost savings estimates
6. **Shadow AI scanner module** — DNS packet capture analysis via dpkt, known AI API domain database, risk scoring, reporting of detected shadow AI usage
7. **CLI entry point + integration** — Wire all modules into click CLI commands, rich output formatting, unified help and error handling, interactive monitoring mode
8. **End-to-end verification** — Run `neo-cost --help`, test every command, verify all 5 features produce realistic output, test error handling, run report generation
9. **Polished README** — Comprehensive README with architecture overview, feature details, use cases, installation, configuration guide, example workflows

## Deliverables
| File Path | Description |
|-----------|-------------|
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/__init__.py` | Package init |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/cli.py` | CLI entry point with click commands |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/pricing_db.py` | Model pricing database |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/cost_tracker.py` | Token-level cost attribution |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/gpu_monitor.py` | GPU utilization monitoring |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/model_router.py` | Intelligent model routing |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/caching_advisor.py` | Caching strategy advisor |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/shadow_ai.py` | Shadow AI DNS scanner |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/reporting.py` | Report generation |
| `/home/azureuser/june12/costoptimiserCLI/neo_cost/config.py` | Configuration management |
| `/home/azureuser/june12/costoptimiserCLI/requirements.txt` | Python dependencies |
| `/home/azureuser/june12/costoptimiserCLI/setup.py` | Package setup |
| `/home/azureuser/june12/costoptimiserCLI/README.md` | Project documentation |

## Evaluation Criteria
- All 5 features produce correct, realistic output when commands are run
- `neo-cost --help` shows all expected commands with descriptions
- Cost tracker correctly attributes prompt vs completion costs across models
- GPU monitor works in demo mode (graceful when no GPU) and real mode
- Model router gives meaningful SLM vs Frontier recommendations for sample tasks
- Caching advisor generates data-driven recommendations with savings estimates
- Shadow AI scanner processes pcap files and identifies known AI API domains
- Report generator produces rich-formatted output
- README is polished, informative, with architecture diagrams and use cases

## Notes
- No NVIDIA GPU in sandbox — GPU monitoring has demo/simulation mode
- All external API calls are simulated (no real API keys needed) — pricing is computed locally from the db
- DNS scanning uses local sample pcap data generation for testing
- CLI uses `click` with `rich` for beautiful terminal output