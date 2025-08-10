import os
from crewai import LLM
from rich import print as rprint

def build_llm() -> LLM:
    # Default to Ollama unless you explicitly set PROVIDER=openai
    provider = (os.getenv("PROVIDER") or "ollama").lower()

    if provider == "ollama":
        model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")           # <- define model
        base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")  # <- define base_url
        rprint(f"[bold green]Provider:[/bold green] Ollama | [bold]Model:[/bold] {model} | [bold]Base URL:[/bold] {base_url}")
        
        return LLM(
            model=f"ollama/{model}",   # e.g., "ollama/llama3.2:1b"
            api_key="ollama",          # satisfies LiteLLM auth check
            base_url=base_url,         # Ollama server
            temperature=0.2,
            timeout=180,
        )