# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["hindsight-api-slim[embedded-db,local-onnx]==1.3.1"]
# ///
"""Run a local Hindsight server with a large-model inference profile."""
import argparse
import getpass
import os
import sys
from urllib.parse import urlsplit


def server_environment(profile, env):
    if profile == "deepseek":
        provider = "deepseek"
        model = "deepseek-flash"
        endpoint = "https://api.deepseek.com"
        credential = "DEEPSEEK_API_KEY"
        context, completion = 524288, 65536
    else:
        provider = "openai"
        model = env.get("QWEN_MODEL") or "Qwen/Qwen3.8-Flash-Next"
        endpoint = (env.get("QWEN_BASE_URL") or "http://127.0.0.1:8000/v1").rstrip("/")
        credential = "QWEN_API_KEY"
        context, completion = 196608, 32768

    url = urlsplit(endpoint)
    if (
        url.scheme not in ("http", "https")
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
    ):
        raise ValueError("Set QWEN_BASE_URL to the OpenAI-compatible API base URL, including /v1.")
    key = env.get(credential)
    if not key and profile == "qwen" and url.hostname in ("localhost", "127.0.0.1", "::1"):
        key = "local"
    if not key and sys.stdin.isatty():
        key = getpass.getpass(f"{credential}: ").strip()
    if not key:
        raise ValueError(f"Set {credential} in the server environment.")

    # A measured memory work area leaves room for prompts, tool schemas, reasoning and the answer.
    defaults = {
        "HINDSIGHT_API_HOST": "127.0.0.1",
        "HINDSIGHT_API_PORT": "8888",
        "HINDSIGHT_API_DATABASE_URL": "pg0://dsh-hindsight:15443",
        "HINDSIGHT_API_EMBEDDINGS_PROVIDER": "onnx",
        "HINDSIGHT_API_RERANKER_PROVIDER": "onnx",
        "HINDSIGHT_API_REFLECT_MAX_CONTEXT_TOKENS": str(context),
        "HINDSIGHT_API_REFLECT_MAX_COMPLETION_TOKENS": str(completion),
        "HINDSIGHT_API_REFLECT_WALL_TIMEOUT": "600",
        "HINDSIGHT_API_RECALL_MAX_TOKENS": "32768",
        # Preserve long turns and give the extractor context across adjacent chunks.
        "HINDSIGHT_API_RETAIN_STRUCTURED_CHUNK_SIZE": "16000",
        "HINDSIGHT_API_RETAIN_CHUNK_CONTEXT_TOKENS": "512",
    }
    result = {**defaults, **env}
    # Select the four route fields as a unit, so a previous provider's base URL or key
    # cannot be inadvertently reused when switching between the two profiles.
    result.update({
        # Hindsight's CLI normally lets a .env found above the working directory override
        # existing variables. This launcher has already paired the requested model and key.
        "PYTHON_DOTENV_DISABLED": "1",
        "HINDSIGHT_API_LLM_PROVIDER": provider,
        "HINDSIGHT_API_LLM_MODEL": model,
        "HINDSIGHT_API_LLM_BASE_URL": endpoint,
        "HINDSIGHT_API_LLM_API_KEY": key,
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("deepseek", "qwen"), default="deepseek", nargs="?")
    args = parser.parse_args()
    try:
        env = server_environment(args.profile, os.environ)
    except ValueError as exc:
        parser.exit(2, f"{exc}\n")
    os.environ.update(env)
    sys.argv = ["hindsight-api"]
    from hindsight_api.main import main as run_server

    run_server()


if __name__ == "__main__":
    main()
