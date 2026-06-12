"""
NEO AI Cost Optimizer CLI — Main entry point.
Click-based CLI with rich output formatting.
"""

import sys
import time
import json
import os as _os
from datetime import datetime
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich import box

from neo_cost import __version__, __app_name__
from neo_cost.cost_tracker import CostTracker
from neo_cost.gpu_monitor import GPUMonitor
from neo_cost.model_router import ModelRouter
from neo_cost.caching_advisor import CachingAdvisor
from neo_cost.shadow_ai import ShadowAIScanner
from neo_cost.reporting import ReportGenerator
from neo_cost.pricing_db import list_models, calculate_call_cost, get_model_info
from neo_cost.config import load_config, init_config

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name=__app_name__)
def cli():
    """NEO AI Cost Optimizer — Track, monitor, and optimize your AI costs."""
    pass


# ─── COST COMMANDS ───────────────────────────────────────────────────────────


@cli.group()
def cost():
    """Track and attribute AI API call costs."""
    pass


@cost.command()
@click.argument("model_id")
@click.option("--prompt-tokens", "-p", type=int, required=True, help="Number of prompt tokens")
@click.option("--completion-tokens", "-c", type=int, required=True, help="Number of completion tokens")
@click.option("--project", "-j", default="default", help="Project name")
@click.option("--session", "-s", default=None, help="Session ID")
def log(model_id, prompt_tokens, completion_tokens, project, session):
    """Log an API call and record its cost."""
    tracker = CostTracker()
    result = tracker.log_call(model_id, prompt_tokens, completion_tokens, project, session)

    if "error" in result:
        console.print(f"[red]Error:[/red] {result['error']}")
        return

    table = Table(title=f"💰 Cost Logged — {model_id}", box=box.ROUNDED)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Model", result["model_id"])
    table.add_row("Provider", result["provider"])
    table.add_row("Project", project)
    table.add_row("Prompt Tokens", str(result["prompt_tokens"]))
    table.add_row("Completion Tokens", str(result["completion_tokens"]))
    table.add_row("Total Tokens", str(result["total_tokens"]))
    table.add_row("Input Cost", f"${result['input_cost']:.6f}")
    table.add_row("Output Cost", f"${result['output_cost']:.6f}")
    table.add_row("Total Cost", f"[bold]$ {result['total_cost']:.6f}[/bold]")

    console.print(table)


@cost.command()
@click.option("--days", "-d", type=int, default=None, help="Number of days to summarize")
def summary(days):
    """Show cost summary with model and project breakdowns."""
    tracker = CostTracker()
    summary_data = tracker.summary(days=days)

    if summary_data["total_calls"] == 0:
        console.print("[yellow]No cost data recorded yet. Use 'neo-cost cost log' to add data.[/yellow]")
        return

    # Overview
    overview = Table(title="📊 Cost Summary Overview", box=box.ROUNDED)
    overview.add_column("Metric", style="cyan")
    overview.add_column("Value", style="green")

    overview.add_row("Total Calls", str(summary_data["total_calls"]))
    overview.add_row("Total Tokens", f"{summary_data['total_tokens']:,}")
    overview.add_row("  Prompt", f"{summary_data['total_prompt_tokens']:,}")
    overview.add_row("  Completion", f"{summary_data['total_completion_tokens']:,}")
    overview.add_row("Total Input Cost", f"${summary_data['total_input_cost']:.4f}")
    overview.add_row("Total Output Cost", f"${summary_data['total_output_cost']:.4f}")
    overview.add_row("Total Cost", f"[bold]$ {summary_data['total_cost']:.4f}[/bold]")

    console.print(overview)

    # Per-model breakdown
    if summary_data["by_model"]:
        model_table = Table(title="📈 Cost by Model", box=box.ROUNDED)
        model_table.add_column("Model", style="cyan")
        model_table.add_column("Provider", style="blue")
        model_table.add_column("Calls", justify="right")
        model_table.add_column("Prompt Tokens", justify="right")
        model_table.add_column("Completion Tokens", justify="right")
        model_table.add_column("Cost", justify="right")

        for m in summary_data["by_model"]:
            model_table.add_row(
                m["model_id"],
                m["provider"],
                str(m["calls"]),
                f"{m['prompt_tokens']:,}",
                f"{m['completion_tokens']:,}",
                f"${m['cost']:.4f}",
            )

        console.print(model_table)

    # Per-project breakdown
    if summary_data["by_project"]:
        proj_table = Table(title="📁 Cost by Project", box=box.ROUNDED)
        proj_table.add_column("Project", style="cyan")
        proj_table.add_column("Calls", justify="right")
        proj_table.add_column("Total Tokens", justify="right")
        proj_table.add_column("Cost", justify="right")

        for p in summary_data["by_project"]:
            proj_table.add_row(
                p["project"],
                str(p["calls"]),
                f"{p['total_tokens']:,}",
                f"${p['cost']:.4f}",
            )

        console.print(proj_table)


@cost.command()
@click.option("--limit", "-n", type=int, default=10, help="Number of recent calls")
def recent(limit):
    """Show recent cost log entries."""
    tracker = CostTracker()
    calls = tracker.get_calls(limit=limit)

    if not calls:
        console.print("[yellow]No cost data recorded yet.[/yellow]")
        return

    table = Table(title=f"🕐 Recent {limit} Calls", box=box.ROUNDED)
    table.add_column("Time", style="cyan")
    table.add_column("Model", style="blue")
    table.add_column("Project")
    table.add_column("Tokens", justify="right")
    table.add_column("Cost", justify="right")

    for c in calls:
        table.add_row(
            c["timestamp"][:19] if c["timestamp"] else "",
            c["model_id"],
            c.get("project", "default"),
            f"{c['total_tokens']:,}",
            f"${c['total_cost']:.6f}",
        )

    console.print(table)


@cost.command()
@click.option("--project", "-j", default=None, help="Project name")
def status(project):
    """Show current cost tracking status."""
    tracker = CostTracker()
    if project:
        data = tracker.get_project_stats(project)
        console.print(f"[green]Project:[/green] {data['project']}")
        console.print(f"  Calls: {data['calls']}")
        console.print(f"  Prompt Tokens: {data['prompt_tokens']:,}")
        console.print(f"  Completion Tokens: {data['completion_tokens']:,}")
        console.print(f"  Cost: [bold]${data['cost']:.4f}[/bold]")
    else:
        summary_data = tracker.summary()
        console.print(f"[green]Cost Tracker Status[/green]")
        console.print(f"  Database: {tracker.db_path}")
        console.print(f"  Total Calls: {summary_data['total_calls']}")
        console.print(f"  Total Cost: ${summary_data['total_cost']:.4f}")


# ─── GPU COMMANDS ────────────────────────────────────────────────────────────


@cli.group()
def gpu():
    """Monitor GPU utilization and metrics."""
    pass


@gpu.command()
@click.option("--demo", is_flag=True, default=False, help="Use demo/simulation mode")
def status(demo):
    """Show current GPU metrics."""
    monitor = GPUMonitor(demo=demo)
    metrics = monitor.get_metrics()

    for gpu_data in metrics["gpus"]:
        table = Table(title=f"🖥 GPU {gpu_data['gpu_index']} — {gpu_data.get('name', 'Unknown')}", box=box.ROUNDED)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        if "error" in gpu_data:
            table.add_row("Error", f"[red]{gpu_data['error']}[/red]")
        else:
            table.add_row("GPU Utilization", f"{gpu_data['gpu_util_pct']:.1f}%")
            table.add_row("Memory Used", f"{gpu_data['mem_used_gb']:.2f} GB / {gpu_data['mem_total_gb']:.0f} GB")
            table.add_row("Memory %", f"{gpu_data['mem_pct']:.1f}%")
            table.add_row("Temperature", f"{gpu_data['temp_c']}°C")
            table.add_row("Power Draw", f"{gpu_data['power_w']:.1f}W / {gpu_data.get('power_max_w', 'N/A')}W")
            table.add_row("Mode", metrics.get("mode", "real"))

        console.print(table)

    if metrics.get("alerts"):
        console.print("\n[red]⚠ ALERTS:[/red]")
        for alert in metrics["alerts"]:
            console.print(f"  🔴 {alert}")

    if not metrics.get("alerts") and not any("error" in g for g in metrics["gpus"]):
        console.print("\n[green]✓ All metrics within normal range[/green]")


@gpu.command()
@click.option("--demo", is_flag=True, default=False, help="Use demo/simulation mode")
@click.option("--interval", "-i", type=float, default=2.0, help="Poll interval in seconds")
def watch(demo, interval):
    """Continuously monitor GPU in real-time."""
    monitor = GPUMonitor(demo=demo, poll_interval=interval)
    monitor.watch(duration=None)


# ─── ROUTE COMMAND ────────────────────────────────────────────────────────────


@cli.command()
@click.argument("prompt", nargs=-1, required=True)
@click.option("--tokens", "-t", type=int, default=None, help="Estimated tokens")
@click.option("--slm", default=None, help="Preferred SLM model")
@click.option("--frontier", default=None, help="Preferred frontier model")
def route(prompt, tokens, slm, frontier):
    """Get model routing recommendation for a task."""
    prompt_text = " ".join(prompt)
    router = ModelRouter()

    result = router.route(
        prompt_text,
        estimated_tokens=tokens,
        preferred_slm=slm,
        preferred_frontier=frontier,
    )

    # Task Classification
    tc = result["task_classification"]
    classify_table = Table(title="🔍 Task Classification", box=box.ROUNDED)
    classify_table.add_column("Property", style="cyan")
    classify_table.add_column("Value", style="green")

    classify_table.add_row("Type", tc["primary_type"].upper())
    classify_table.add_row("Complexity", tc["complexity"].upper())
    classify_table.add_row("Token Estimate", str(tc["token_estimate"]))
    classify_table.add_row(
        "Scores",
        f"Simple:{tc['scores']['simple']} Complex:{tc['scores']['complex']} "
        f"Creative:{tc['scores']['creative']} Code:{tc['scores']['code']}",
    )

    console.print(classify_table)

    # Token Budget
    tb = result["token_budget"]
    budget_table = Table(title="📏 Estimated Token Budget", box=box.ROUNDED)
    budget_table.add_column("Metric", style="cyan")
    budget_table.add_column("Value", style="green")

    budget_table.add_row("Prompt Tokens", str(tb["prompt_tokens_estimate"]))
    budget_table.add_row("Completion Tokens", str(tb["completion_tokens_estimate"]))
    budget_table.add_row("Total Tokens", str(tb["total_tokens_estimate"]))

    console.print(budget_table)

    # Recommendation
    rec_panel = Panel(
        f"[bold green]Recommended Model:[/bold green] [bold]{result['recommendation']}[/bold]\n\n"
        f"[cyan]Reasoning:[/cyan] {result['reasoning']}\n\n"
        f"[dim]Best SLM:[/dim] {result['best_slm']['model_id']} "
        f"(~${result['best_slm']['estimated_cost']:.8f})\n"
        f"[dim]Best Frontier:[/dim] {result['best_frontier']['model_id']} "
        f"(~${result['best_frontier']['estimated_cost']:.8f})\n\n"
        f"[bold yellow]Savings with SLM:[/bold yellow] "
        f"${result['cost_comparison']['savings_with_slm']:.8f}",
        title="🎯 Routing Decision",
        border_style="green",
    )
    console.print(rec_panel)


# ─── CACHE COMMAND ────────────────────────────────────────────────────────────


@cli.command()
@click.argument("prompt", nargs=-1, required=True)
@click.option("--volume", "-v", type=int, default=1000, help="Daily call volume")
@click.option("--ttl", "-t", type=int, default=24, help="TTL in hours")
def cache(prompt, volume, ttl):
    """Analyze caching strategy for a prompt pattern."""
    prompt_text = " ".join(prompt)
    advisor = CachingAdvisor()

    rec = advisor.analyze(prompt_text, ttl_hours=ttl, daily_volume=volume)

    # Pattern Analysis
    pa = rec["pattern_analysis"]
    pattern_table = Table(title="🔎 Prompt Pattern Analysis", box=box.ROUNDED)
    pattern_table.add_column("Property", style="cyan")
    pattern_table.add_column("Value", style="green")

    pattern_table.add_row("Prompt Length", f"{rec['prompt_length_tokens']} tokens")
    pattern_table.add_row("Cache Eligible", "[bold green]YES[/bold green]" if pa["is_eligible"] else "[red]NO[/red]")
    pattern_table.add_row("Matched Patterns", ", ".join(pa["matched_patterns"].keys()) if pa["matched_patterns"] else "None")
    pattern_table.add_row("Pattern Score", str(pa["total_pattern_score"]))

    console.print(pattern_table)

    # Recommendation
    chosen_strategy = rec["strategies"][rec["recommended_strategy"]]
    savings_panel = Panel(
        f"[bold green]Recommended Strategy:[/bold green] [bold]{rec['recommended_strategy']}[/bold]\n"
        f"[cyan]Confidence:[/cyan] {rec['recommendation_confidence']:.0%}\n"
        f"[cyan]TTL:[/cyan] {rec['ttl_hours']} hours\n\n"
        f"[bold yellow]Estimated Savings:[/bold yellow]\n"
        f"  Daily:   ${chosen_strategy['daily_savings']:.2f}\n"
        f"  Monthly: [bold]${chosen_strategy['monthly_savings']:.2f}[/bold]\n"
        f"  Yearly:  ${chosen_strategy['yearly_savings']:.2f}\n\n"
        f"[dim]Cache hit rate: {chosen_strategy['cache_hit_rate_pct']:.0f}%[/dim]\n"
        f"[dim]{rec['recommendation']}[/dim]",
        title="💾 Caching Strategy",
        border_style="yellow",
    )
    console.print(savings_panel)

    # Strategy comparison
    strat_table = Table(title="📊 Strategy Comparison", box=box.ROUNDED)
    strat_table.add_column("Strategy", style="cyan")
    strat_table.add_column("Hit Rate", justify="right")
    strat_table.add_column("Daily Savings", justify="right")
    strat_table.add_column("Monthly Savings", justify="right")

    for sname, sinfo in rec["strategies"].items():
        strat_table.add_row(
            sname,
            f"{sinfo['cache_hit_rate_pct']:.0f}%",
            f"${sinfo['daily_savings']:.2f}",
            f"${sinfo['monthly_savings']:.2f}",
        )

    console.print(strat_table)


# ─── SHADOW COMMAND ──────────────────────────────────────────────────────────


@cli.group()
def shadow():
    """Scan for shadow AI usage via DNS analysis."""
    pass


@shadow.command()
@click.option("--pcap", "-f", type=click.Path(exists=False), default=None, help="Path to pcap file")
def scan(pcap):
    """Scan DNS traffic for unauthorized AI API usage."""
    scanner = ShadowAIScanner()

    if pcap:
        results = scanner.scan_pcap(pcap)
    else:
        console.print("[yellow]No pcap file specified. Generating sample pcap...[/yellow]")
        results = scanner.generate_sample_and_scan()

    if "error" in results:
        console.print(f"[red]Error:[/red] {results['error']}")
        return

    # Summary
    summary = results["summary"]
    risk_color = {
        "CRITICAL": "red",
        "HIGH": "red",
        "MEDIUM": "yellow",
        "LOW": "green",
        "NONE": "green",
    }.get(summary["risk_level"], "white")

    summary_panel = Panel(
        f"[bold]Total DNS Queries:[/bold] {summary['total_dns_queries']}\n"
        f"[bold]Unique Domains:[/bold] {summary['total_unique_domains']}\n"
        f"[bold]AI API Domains:[/bold] [{'red' if summary['ai_api_domains_detected'] > 0 else 'green'}]"
        f"{summary['ai_api_domains_detected']}[/]\n"
        f"[bold]AI Queries:[/bold] {summary['ai_queries']}\n"
        f"[bold]Risk Score:[/bold] [{risk_color}]{summary['total_risk_score']}[/{risk_color}]\n"
        f"[bold]Risk Level:[/bold] [{risk_color}]{summary['risk_level']}[/{risk_color}]",
        title="🔍 Shadow AI Scan Results",
        border_style="red" if summary["risk_level"] in ("HIGH", "CRITICAL") else "yellow",
    )
    console.print(summary_panel)

    # AI Domains Table
    if results["ai_domains"]:
        ai_table = Table(title="🚨 Detected AI API Domains", box=box.ROUNDED)
        ai_table.add_column("Domain", style="cyan")
        ai_table.add_column("Provider", style="blue")
        ai_table.add_column("Service")
        ai_table.add_column("Queries", justify="right")
        ai_table.add_column("Risk", justify="right")

        for d in results["ai_domains"]:
            risk_str = f"[red]{d['risk_score']}[/red]" if d["risk_score"] >= 5 else str(d["risk_score"])
            ai_table.add_row(
                d["domain"],
                d["provider"] or "Unknown",
                d["service"] or "Unknown",
                str(d["query_count"]),
                risk_str,
            )

        console.print(ai_table)

    # All domains
    if results["domains_found"]:
        all_table = Table(title="📋 All Detected Domains (Top 20)", box=box.ROUNDED)
        all_table.add_column("Domain", style="cyan")
        all_table.add_column("Queries", justify="right")
        all_table.add_column("Type", justify="center")
        all_table.add_column("Risk", justify="right")

        for d in results["domains_found"][:20]:
            dtype = "[red]AI API[/red]" if d["is_ai_api"] else "[dim]Other[/dim]"
            risk_str = str(d["risk_score"]) if d["risk_score"] > 0 else "-"
            all_table.add_row(
                d["domain"],
                str(d["query_count"]),
                dtype,
                risk_str,
            )

        console.print(all_table)


@shadow.command()
def generate():
    """Generate a sample pcap file for testing."""
    scanner = ShadowAIScanner()
    path = scanner.generate_sample_pcap()
    console.print(f"[green]✓ Sample pcap generated:[/green] {path}")
    console.print(f"[dim]Use 'neo-cost shadow scan --pcap {path}' to scan it[/dim]")


# ─── REPORT COMMAND ──────────────────────────────────────────────────────────


@cli.command()
@click.option("--days", "-d", type=int, default=30, help="Reporting period in days")
def report(days):
    """Generate a comprehensive cost optimization report."""
    generator = ReportGenerator()
    report_data = generator.generate_full_report(days=days)

    ca = report_data["cost_analysis"]
    mi = report_data["model_inventory"]
    so = report_data["savings_opportunities"]

    # Header
    console.print(
        Panel(
            f"[bold]NEO AI Cost Optimizer — Comprehensive Report[/bold]\n"
            f"Generated: {report_data['generated_at'][:19]}\n"
            f"Period: Last {days} days",
            border_style="blue",
        )
    )

    # Cost Analysis
    cost_table = Table(title="💰 Cost Analysis", box=box.ROUNDED)
    cost_table.add_column("Metric", style="cyan")
    cost_table.add_column("Value", style="green")

    cost_table.add_row("Total API Calls", str(ca["total_calls"]))
    cost_table.add_row("Total Tokens Consumed", f"{ca['total_tokens']:,}")
    cost_table.add_row("Total Cost", f"[bold]$ {ca['total_cost']:.4f}[/bold]")
    cost_table.add_row("Avg Cost per Call", f"${ca['avg_cost_per_call']:.6f}")
    cost_table.add_row("Avg Tokens per Call", str(ca["avg_tokens_per_call"]))
    cost_table.add_row("Input:Output Cost Ratio", str(ca["input_vs_output_ratio"]))

    console.print(cost_table)

    # Model Inventory
    inv_table = Table(title="📋 Model Inventory", box=box.ROUNDED)
    inv_table.add_column("Category", style="cyan")
    inv_table.add_column("Count", justify="right")

    inv_table.add_row("Total Models", str(mi["total_models"]))
    inv_table.add_row("Frontier Models", f"[yellow]{mi['frontier_count']}[/yellow]")
    inv_table.add_row("SLM Models", f"[green]{mi['slm_count']}[/green]")
    inv_table.add_row("Providers", ", ".join(mi["providers"]))

    console.print(inv_table)

    # Savings Opportunities
    savings_panel = Panel(
        f"[bold]Current Cost:[/bold] ${so['current_cost']:.4f}\n"
        f"[bold]Optimized Cost:[/bold] [green]${so['estimated_optimized_cost']:.4f}[/green]\n"
        f"[bold]Potential Savings:[/bold] [bold yellow]${so['potential_savings']:.4f}[/bold yellow]\n"
        f"[bold]Savings %:[/bold] [green]{so['savings_percentage']}%[/green]\n"
        f"[dim]{so['strategy']}[/dim]",
        title="💰 Savings Opportunities",
        border_style="green",
    )
    console.print(savings_panel)

    # Recommendations
    if report_data["recommendations"]:
        rec_table = Table(title="💡 Recommendations", box=box.ROUNDED)
        rec_table.add_column("Priority", style="cyan")
        rec_table.add_column("Category", style="blue")
        rec_table.add_column("Action")

        for rec in report_data["recommendations"]:
            priority_style = {"HIGH": "red", "MEDIUM": "yellow", "LOW": "green"}.get(
                rec["priority"], "white"
            )
            rec_table.add_row(
                f"[{priority_style}]{rec['priority']}[/{priority_style}]",
                rec["category"],
                rec["message"],
            )

        console.print(rec_table)


# ─── MODELS COMMAND ──────────────────────────────────────────────────────────


@cli.command()
@click.option("--provider", "-p", default=None, help="Filter by provider")
@click.option("--category", "-c", default=None, help="Filter by category (frontier/slm)")
def models(provider, category):
    """List available models and pricing."""
    all_models = list_models()

    if provider:
        all_models = [m for m in all_models if m["provider"].lower() == provider.lower()]
    if category:
        all_models = [m for m in all_models if m["category"] == category]

    table = Table(title=f"📦 Models ({len(all_models)} total)", box=box.ROUNDED)
    table.add_column("Model ID", style="cyan")
    table.add_column("Provider", style="blue")
    table.add_column("Category", justify="center")
    table.add_column("Input $/M", justify="right")
    table.add_column("Output $/M", justify="right")
    table.add_column("Context", justify="right")

    for m in all_models:
        cat_style = "yellow" if m["category"] == "frontier" else "green"
        table.add_row(
            m["model_id"],
            m["provider"],
            f"[{cat_style}]{m['category']}[/{cat_style}]",
            f"${m['input_price']:.2f}",
            f"${m['output_price']:.2f}",
            f"{m['context_window']:,}",
        )

    console.print(table)


# ─── MONITOR COMMAND (Interactive) ────────────────────────────────────────────


@cli.command()
@click.option("--demo", is_flag=True, default=False, help="Use demo mode")
def monitor(demo):
    """Interactive real-time monitoring dashboard."""
    console.print("[bold]NEO Interactive Monitor[/bold]")
    console.print("Monitoring GPU, tracking costs, and preparing routing suggestions...\n")

    gpu_mon = GPUMonitor(demo=demo)
    cost_tracker = CostTracker()
    router = ModelRouter()

    try:
        for i in range(20):  # Show 20 updates then stop
            # Clear screen
            _os.system("clear" if _os.name == "posix" else "cls")

            ts = datetime.now().strftime("%H:%M:%S")
            console.print(f"[bold blue]═══ NEO Monitor — {ts} ═══[/bold blue]\n")

            # GPU Section
            gpu_metrics = gpu_mon.get_metrics()
            for g in gpu_metrics["gpus"]:
                console.print(
                    f"  🖥 [cyan]GPU {g['gpu_index']}:[/cyan] "
                    f"[green]{g['gpu_util_pct']:.1f}%[/green] util | "
                    f"[yellow]{g['mem_used_gb']:.1f}/{g['mem_total_gb']:.0f}GB[/yellow] mem | "
                    f"[red]{g['temp_c']}°C[/red] | "
                    f"[blue]{g['power_w']:.1f}W[/blue]"
                )

            if gpu_metrics.get("alerts"):
                for alert in gpu_metrics["alerts"]:
                    console.print(f"    ⚠ [red]{alert}[/red]")

            # Cost Section
            summary_data = cost_tracker.summary()
            console.print(
                f"\n  💰 [cyan]Costs:[/cyan] "
                f"{summary_data['total_calls']} calls | "
                f"[green]${summary_data['total_cost']:.4f}[/green] total"
            )

            # Router tip
            if i == 0:
                sample_result = router.route("Analyze this data", estimated_tokens=500)
                console.print(
                    f"\n  🎯 [cyan]Routing Tip:[/cyan] "
                    f"Use [bold]{sample_result['recommendation']}[/bold] for analysis tasks "
                    f"(saves ${sample_result['cost_comparison']['savings_with_slm']:.6f})"
                )

            console.print(f"\n  [dim]Refresh {i+1}/20 — Ctrl+C to exit[/dim]")
            time.sleep(2)

    except KeyboardInterrupt:
        console.print("\n[yellow]Monitor stopped.[/yellow]")


# ─── CONFIG COMMAND ─────────────────────────────────────────────────────────


@cli.command()
def config():
    """Show current configuration."""
    cfg = init_config()

    config_table = Table(title="⚙ Configuration", box=box.ROUNDED)
    config_table.add_column("Section", style="cyan")
    config_table.add_column("Key", style="blue")
    config_table.add_column("Value", style="green")

    for section, values in cfg.items():
        for key, val in values.items():
            config_table.add_row(section, key, str(val))

    console.print(config_table)


# Main entry point
if __name__ == "__main__":
    cli()