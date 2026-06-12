"""
Configuration management for NEO AI Cost Optimizer CLI.
Supports YAML config files with sensible defaults.
"""

import os
import yaml
from pathlib import Path

DEFAULT_CONFIG = {
    "cost_tracker": {
        "db_path": "~/.neo-cost/cost_tracker.db",
        "default_project": "default",
    },
    "gpu_monitor": {
        "poll_interval": 2.0,
        "temp_threshold_c": 85,
        "util_threshold_pct": 95,
        "memory_threshold_pct": 90,
        "power_threshold_w": 400,
        "demo_mode": False,
    },
    "model_router": {
        "default_slm": "gpt-4o-mini",
        "default_frontier": "gpt-4o",
        "token_budget_warning_pct": 80,
    },
    "caching_advisor": {
        "min_similarity": 0.7,
        "default_ttl_hours": 24,
        "cache_hit_cost_reduction_pct": 90,
    },
    "shadow_ai": {
        "sample_pcap_path": "~/.neo-cost/shadow_ai_sample.pcap",
        "risk_score_threshold": 5,
    },
    "reporting": {
        "output_dir": "~/.neo-cost/reports",
        "default_format": "terminal",
    },
}


def get_config_path() -> Path:
    """Get the config file path."""
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config:
        base = Path(xdg_config)
    else:
        base = Path.home() / ".config"
    return base / "neo-cost" / "config.yaml"


def get_data_dir() -> Path:
    """Get the data directory, creating it if needed."""
    data_dir = Path.home() / ".neo-cost"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def load_config(config_path: str | None = None) -> dict:
    """Load configuration from YAML file, merging with defaults."""
    config = dict(DEFAULT_CONFIG)

    if config_path:
        cfg_path = Path(config_path)
    else:
        cfg_path = get_config_path()

    if cfg_path.exists():
        with open(cfg_path, "r") as f:
            user_config = yaml.safe_load(f) or {}
        _deep_merge(config, user_config)

    return config


def _deep_merge(base: dict, override: dict) -> None:
    """Recursively merge override dict into base dict."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


def save_config(config: dict, config_path: str | None = None) -> None:
    """Save configuration to YAML file."""
    if config_path:
        cfg_path = Path(config_path)
    else:
        cfg_path = get_config_path()

    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cfg_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def init_config() -> dict:
    """Initialize default config file if it doesn't exist."""
    cfg_path = get_config_path()
    if not cfg_path.exists():
        save_config(DEFAULT_CONFIG, str(cfg_path))
    return load_config()