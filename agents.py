import os
from crewai import Agent, LLM
from dotenv import load_dotenv
from tools import source_tool

load_dotenv()

SUPPORTED_PREFIXES = ("huggingface/", "groq/", "gemini/", "ollama/")


def _get_api_key(provider: str) -> str | None:
    if provider == "huggingface":
        return (
            os.getenv("HF_API_KEY")
            or os.getenv("HUGGINGFACEHUB_API_TOKEN")
            or os.getenv("HF_TOKEN")
        )
    if provider == "groq":
        return os.getenv("GROQ_API_KEY")
    if provider == "gemini":
        return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if provider == "ollama":
        return None
    return None


def normalize_llm_model(
    raw_model: str | None,
    provider: str | None = None,
) -> tuple[str, str, str | None]:
    """
    Normalize model names for LiteLLM / CrewAI so provider prefixes are never omitted.
    Returns: (normalized_model, resolved_provider, api_key)
    """
    model = (raw_model or "").strip()
    prov = (provider or os.getenv("LLM_PROVIDER") or "").strip().lower()

    lower_model = model.lower()
    for prefix in SUPPORTED_PREFIXES:
        if lower_model.startswith(prefix):
            resolved_provider = prefix.rstrip("/")
            return model, resolved_provider, _get_api_key(resolved_provider)

    if prov in {"hf", "huggingface"}:
        resolved_provider = "huggingface"
        return f"huggingface/{model}", resolved_provider, _get_api_key(resolved_provider)
    if prov in {"groq", "gemini", "ollama"}:
        return f"{prov}/{model}", prov, _get_api_key(prov)

    if lower_model.startswith("gemini"):
        return f"gemini/{model}", "gemini", _get_api_key("gemini")

    if ":" in model and "/" not in model:
        return f"ollama/{model}", "ollama", None

    if os.getenv("GROQ_API_KEY") and not os.getenv("HF_API_KEY") and "/" not in model:
        return f"groq/{model}", "groq", _get_api_key("groq")

    return f"huggingface/{model}", "huggingface", _get_api_key("huggingface")


raw_model = (
    os.getenv("LLM_MODEL")
    or os.getenv("HF_MODEL")
    or "meta-llama/Llama-3.1-8B-Instruct"
)
normalized_model, resolved_provider, api_key = normalize_llm_model(raw_model)

if resolved_provider == "huggingface" and api_key:
    os.environ.setdefault("HF_TOKEN", api_key)

llm_kwargs: dict = {
    "model": normalized_model,
    "context_window_size": int(os.getenv("LLM_CONTEXT_WINDOW", "16384")),
}

if api_key:
    llm_kwargs["api_key"] = api_key

if resolved_provider == "huggingface":
    router_url = os.getenv("HF_BASE_URL", "https://router.huggingface.co/v1")
    llm_kwargs["base_url"] = router_url
    llm_kwargs["api_base"] = router_url
elif resolved_provider == "ollama":
    llm_kwargs["base_url"] = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

llm = LLM(**llm_kwargs)

blog_researcher = Agent(
    role="Multi-Source Tech Researcher",
    goal=(
        "Gather accurate, well-structured information on {topic} from the provided "
        "sources ({sources})—including YouTube videos, articles, or local files."
    ),
    verbose=True,
    backstory=(
        "An expert researcher in AI, Data Science, Machine Learning, and software "
        "engineering who synthesizes transcripts, web articles, and documents clearly."
    ),
    tools=[source_tool],
    llm=llm,
    allow_delegation=True,
)

blog_writer = Agent(
    role="Technical Blog Writer",
    goal=(
        "Write a clear, engaging tech blog post about {topic} grounded strictly in "
        "the research gathered from {sources}."
    ),
    verbose=True,
    memory=True,
    backstory=(
        "A technical writer skilled at turning complex research notes, video "
        "transcripts, and documentation into accessible articles."
    ),
    tools=[source_tool],
    llm=llm,
    allow_delegation=False,
)