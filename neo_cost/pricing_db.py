"""
Pricing database for major AI models (2026 pricing).
All prices in USD per 1 million tokens.
"""

PRICING_DB = {
    # OpenAI models
    "gpt-4o": {
        "provider": "OpenAI",
        "input_price_per_mtok": 2.50,
        "output_price_per_mtok": 10.00,
        "context_window": 128000,
        "category": "frontier",
        "description": "GPT-4o — flagship multimodal model",
    },
    "gpt-4o-mini": {
        "provider": "OpenAI",
        "input_price_per_mtok": 0.15,
        "output_price_per_mtok": 0.60,
        "context_window": 128000,
        "category": "slm",
        "description": "GPT-4o-mini — cost-efficient small model",
    },
    "gpt-4-turbo": {
        "provider": "OpenAI",
        "input_price_per_mtok": 10.00,
        "output_price_per_mtok": 30.00,
        "context_window": 128000,
        "category": "frontier",
        "description": "GPT-4 Turbo — high performance",
    },
    "gpt-3.5-turbo": {
        "provider": "OpenAI",
        "input_price_per_mtok": 0.50,
        "output_price_per_mtok": 1.50,
        "context_window": 16385,
        "category": "slm",
        "description": "GPT-3.5 Turbo — legacy cost-efficient model",
    },
    "o1": {
        "provider": "OpenAI",
        "input_price_per_mtok": 15.00,
        "output_price_per_mtok": 60.00,
        "context_window": 200000,
        "category": "frontier",
        "description": "o1 — reasoning model (chain-of-thought)",
    },
    "o3-mini": {
        "provider": "OpenAI",
        "input_price_per_mtok": 1.10,
        "output_price_per_mtok": 4.40,
        "context_window": 200000,
        "category": "slm",
        "description": "o3-mini — cost-efficient reasoning model",
    },

    # Anthropic models
    "claude-sonnet-4.6": {
        "provider": "Anthropic",
        "input_price_per_mtok": 3.00,
        "output_price_per_mtok": 15.00,
        "context_window": 200000,
        "category": "frontier",
        "description": "Claude Sonnet 4.6 — balanced performance",
    },
    "claude-haiku-3.5": {
        "provider": "Anthropic",
        "input_price_per_mtok": 0.80,
        "output_price_per_mtok": 4.00,
        "context_window": 200000,
        "category": "slm",
        "description": "Claude Haiku 3.5 — fast, cost-efficient",
    },
    "claude-opus-4": {
        "provider": "Anthropic",
        "input_price_per_mtok": 15.00,
        "output_price_per_mtok": 75.00,
        "context_window": 200000,
        "category": "frontier",
        "description": "Claude Opus 4 — highest capability model",
    },

    # Google models
    "gemini-2.5-flash": {
        "provider": "Google",
        "input_price_per_mtok": 0.15,
        "output_price_per_mtok": 0.60,
        "context_window": 1048576,
        "category": "slm",
        "description": "Gemini 2.5 Flash — fast, low-cost, 1M context",
    },
    "gemini-2.5-pro": {
        "provider": "Google",
        "input_price_per_mtok": 1.25,
        "output_price_per_mtok": 5.00,
        "context_window": 1048576,
        "category": "frontier",
        "description": "Gemini 2.5 Pro — frontier model, 1M context",
    },
    "gemini-2.0-flash": {
        "provider": "Google",
        "input_price_per_mtok": 0.10,
        "output_price_per_mtok": 0.40,
        "context_window": 1048576,
        "category": "slm",
        "description": "Gemini 2.0 Flash — ultra low-cost",
    },

    # DeepSeek models
    "deepseek-v3": {
        "provider": "DeepSeek",
        "input_price_per_mtok": 0.27,
        "output_price_per_mtok": 1.10,
        "context_window": 128000,
        "category": "frontier",
        "description": "DeepSeek V3 — open-weight frontier model",
    },
    "deepseek-r1": {
        "provider": "DeepSeek",
        "input_price_per_mtok": 0.55,
        "output_price_per_mtok": 2.19,
        "context_window": 128000,
        "category": "frontier",
        "description": "DeepSeek R1 — reasoning model",
    },

    # Meta models
    "llama-3.1-405b": {
        "provider": "Meta",
        "input_price_per_mtok": 2.50,
        "output_price_per_mtok": 10.00,
        "context_window": 128000,
        "category": "frontier",
        "description": "Llama 3.1 405B — open-weight frontier",
    },
    "llama-3.1-70b": {
        "provider": "Meta",
        "input_price_per_mtok": 0.59,
        "output_price_per_mtok": 0.79,
        "context_window": 128000,
        "category": "slm",
        "description": "Llama 3.1 70B — efficient open model",
    },
    "llama-3.1-8b": {
        "provider": "Meta",
        "input_price_per_mtok": 0.10,
        "output_price_per_mtok": 0.40,
        "context_window": 128000,
        "category": "slm",
        "description": "Llama 3.1 8B — lightweight open model",
    },

    # Mistral models
    "mistral-large-2": {
        "provider": "Mistral",
        "input_price_per_mtok": 2.00,
        "output_price_per_mtok": 6.00,
        "context_window": 128000,
        "category": "frontier",
        "description": "Mistral Large 2 — frontier multilingual",
    },
    "mistral-small-3.1": {
        "provider": "Mistral",
        "input_price_per_mtok": 0.20,
        "output_price_per_mtok": 0.60,
        "context_window": 32000,
        "category": "slm",
        "description": "Mistral Small 3.1 — efficient model",
    },

    # Groq models
    "groq-llama-3.3-70b": {
        "provider": "Groq",
        "input_price_per_mtok": 0.59,
        "output_price_per_mtok": 0.79,
        "context_window": 128000,
        "category": "slm",
        "description": "Llama 3.3 70B on Groq — fast inference",
    },
    "groq-mixtral-8x7b": {
        "provider": "Groq",
        "input_price_per_mtok": 0.24,
        "output_price_per_mtok": 0.24,
        "context_window": 32768,
        "category": "slm",
        "description": "Mixtral 8x7B on Groq — MoE efficiency",
    },

    # Cohere models
    "cohere-command-r-plus": {
        "provider": "Cohere",
        "input_price_per_mtok": 2.50,
        "output_price_per_mtok": 10.00,
        "context_window": 128000,
        "category": "frontier",
        "description": "Command R+ — enterprise RAG model",
    },
    "cohere-command-r": {
        "provider": "Cohere",
        "input_price_per_mtok": 0.50,
        "output_price_per_mtok": 1.50,
        "context_window": 128000,
        "category": "slm",
        "description": "Command R — efficient RAG model",
    },

    # Amazon models
    "nova-pro": {
        "provider": "Amazon",
        "input_price_per_mtok": 0.80,
        "output_price_per_mtok": 3.20,
        "context_window": 128000,
        "category": "frontier",
        "description": "Nova Pro — AWS Bedrock frontier model",
    },
    "nova-lite": {
        "provider": "Amazon",
        "input_price_per_mtok": 0.10,
        "output_price_per_mtok": 0.40,
        "context_window": 128000,
        "category": "slm",
        "description": "Nova Lite — AWS cost-efficient model",
    },
}


def get_model_info(model_id: str) -> dict | None:
    """Get pricing info for a specific model."""
    return PRICING_DB.get(model_id)


def get_models_by_category(category: str) -> dict:
    """Get all models in a category (frontier, slm)."""
    return {k: v for k, v in PRICING_DB.items() if v["category"] == category}


def get_models_by_provider(provider: str) -> dict:
    """Get all models from a specific provider."""
    return {k: v for k, v in PRICING_DB.items() if v["provider"].lower() == provider.lower()}


def list_models() -> list[dict]:
    """Return sorted list of all models with flattened fields."""
    models = []
    for mid, info in PRICING_DB.items():
        models.append({
            "model_id": mid,
            "provider": info["provider"],
            "input_price": info["input_price_per_mtok"],
            "output_price": info["output_price_per_mtok"],
            "context_window": info["context_window"],
            "category": info["category"],
            "description": info["description"],
        })
    return sorted(models, key=lambda x: (x["provider"], x["model_id"]))


def calculate_call_cost(model_id: str, prompt_tokens: int, completion_tokens: int) -> dict:
    """Calculate the cost of a single API call."""
    info = get_model_info(model_id)
    if not info:
        return {"error": f"Unknown model: {model_id}"}

    input_cost = (prompt_tokens / 1_000_000) * info["input_price_per_mtok"]
    output_cost = (completion_tokens / 1_000_000) * info["output_price_per_mtok"]
    total_cost = input_cost + output_cost

    return {
        "model_id": model_id,
        "provider": info["provider"],
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "input_cost": round(input_cost, 6),
        "output_cost": round(output_cost, 6),
        "total_cost": round(total_cost, 6),
    }