# Hindsight for DeepSeek Harness

Give DeepSeek chats persistent project memory. The plugin recalls relevant facts before a prompt, retains completed exchanges and exposes Hindsight’s eight native tools for pages, documents, reflection and diagnostics. A new chat in the same repository can use what a previous chat learned.

## Install

Paste the following URL into **Plugins → Add plugin** in DeepSeek Harness, or use the CLI.

```sh
dsh plugin --profile web add https://github.com/averyjohnkucan-arch/dsh-hindsight
```

Use Node.js 24.9 or newer. Select the profile you actually use, such as `web`, `tui` or `headless`. Restart that profile and open a chat in your project. The GitHub default branch contains the prebuilt bundle. It installs without a JavaScript build step. If your profile already loads the upstream Hindsight adapter, remove that registration before enabling this bundle. A release tarball also works with `dsh plugin --profile web add /absolute/path/to/dsh-hindsight-0.1.0.tgz`.

## Start the memory server

Hindsight needs a running backend. The plugin connects to `http://127.0.0.1:8888` on a new installation. If your team already runs Hindsight, set `HINDSIGHT_API_URL` and, when required, `HINDSIGHT_API_TOKEN` in the Harness environment. Existing settings in `~/.hindsight/coding-agent.json` take precedence. A Hindsight Cloud token by itself selects Hindsight Cloud.

The local launcher reads process environment variables. You can explicitly load a configuration file with uv’s `--env-file` option.

For a local server, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run one of the following commands on the machine running Harness. The first start downloads Hindsight, local ONNX embedding and reranking models, and initializes PostgreSQL. Keep the server running while you use memory. Restarting it reopens the same database.

**DeepSeek V4.1 Flash 1017**. The server uses the official `deepseek-flash` API alias. Export `DEEPSEEK_API_KEY` or enter it at the hidden prompt. The Harness model picker controls the chat model independently.

```sh
uv run --python 3.12 --script https://raw.githubusercontent.com/averyjohnkucan-arch/dsh-hindsight/dsh-v0.1.0/server.py deepseek
```

**Qwen3.8-Flash-Next**. Run a tool-capable OpenAI-compatible inference server for the open-weight model. The preset uses `http://127.0.0.1:8000/v1` and `Qwen/Qwen3.8-Flash-Next`. Set `QWEN_BASE_URL` and `QWEN_MODEL` when your server advertises a different URL or model ID. Set `QWEN_API_KEY` for an authenticated endpoint.

```sh
uv run --python 3.12 --script https://raw.githubusercontent.com/averyjohnkucan-arch/dsh-hindsight/dsh-v0.1.0/server.py qwen
```

To use the same Qwen model **for chat**, select your existing Qwen provider in Harness. A dedicated profile can also use the included overlay. From a checkout of the plugin distribution, run these commands. For a keyed server supply its real Qwen key. Set `QWEN_API_KEY=local` for a keyless loopback server. The overlay supplies the `llm-pi-ai` provider table for that launch.

```sh
dsh --profile hindsight-qwen --from-default-profile web --dump-config
dsh plugin --profile hindsight-qwen add https://github.com/averyjohnkucan-arch/dsh-hindsight
dsh --profile hindsight-qwen --patch "$PWD/profiles/qwen.patch.yml"
```

## Memory budgets

| Setting | DeepSeek Flash | Qwen Flash Next |
| --- | ---: | ---: |
| Model context used to size the preset | 1M | 262,144 native |
| Hindsight accumulated reflection context | 524,288 | 196,608 |
| Hindsight reflection completion ceiling | 65,536 | 32,768 |
| Answer budget requested by `hindsight_reflect` | 16,384 | 16,384 |
| Facts requested per automatic recall | 32,768 | 32,768 |
| Largest structured conversation turn kept whole during extraction | 16,000 characters | 16,000 characters |
| Neighboring context per side during extraction | 512 tokens | 512 tokens |
| Page search results | 12 | 12 |

The plugin uses high retrieval and reflection budgets. It recalls world facts, experience and observations on the first prompt and every fourth subsequent user turn. Token settings are ceilings. The backend can return fewer facts or finish a response earlier. The Qwen preset fits its native context window, including headroom for instructions and generation. Configure the inference server with the corresponding context capacity. [DeepSeek model specifications](https://api-docs.deepseek.com/quick_start/pricing/) · [Qwen model card](https://huggingface.co/Qwen/Qwen3.8-Flash-Next)

Override memory settings in `~/.hindsight/coding-agent.json` under `harnesses.dsh`. Supported settings include `autoInjectEveryTurns`, `recallOptions.max_tokens`, `reflectMaxTokens`, `pageSearchLimit`, and `reflectToolTimeoutMs`. On the server, `HINDSIGHT_API_REFLECT_MAX_CONTEXT_TOKENS`, `HINDSIGHT_API_REFLECT_MAX_COMPLETION_TOKENS` and `HINDSIGHT_API_RECALL_MAX_TOKENS` override the supplied limits. Server settings apply to the process you start. A managed Hindsight deployment uses its administrator’s server settings.

## Verify on your project

1. Ask Harness to call `hindsight_diagnose` and check the reported workspace, bank and API address. For a local server, `curl -fsS http://127.0.0.1:8888/health` checks readiness.
2. In that project, tell a chat a unique fact, such as a made-up release codename. End the turn and allow Hindsight to finish extraction.
3. Open a fresh chat in the same project and ask it to recall the codename. Ask it to use `hindsight_reflect` for a synthesis backed by the project’s memories.

The plugin retains completed exchanges. Initial project seeding can also import commit messages and recognized coding-agent history for that project. The configured memory service and its LLM process retained text. Set `autoSeed` to `false` to skip background seeding. Project bank routing, opt-in directories and retention controls come from the upstream adapter. The optional Claude-based code survey defaults to off in this fork. To remove the profile bundle, run `dsh plugin --profile web remove dsh-hindsight`. The memory database is independent of the plugin installation.

The [source branch](https://github.com/averyjohnkucan-arch/dsh-hindsight/tree/main/hindsight-integrations/coding-agents/deepseek-harness) contains the build script and the [full Hindsight fork](https://github.com/averyjohnkucan-arch/dsh-hindsight/tree/main). Hindsight is MIT licensed. [Upstream project](https://github.com/hindsightai/hindsight)

## Build from source

On the `main` branch, run the following commands from `hindsight-integrations/coding-agents`. The staging path must be new.

```sh
npm ci
npm run skill:build
npm run build
npm test
node deepseek-harness/stage.mjs ../dsh-hindsight-release
npm pack ../dsh-hindsight-release
```
