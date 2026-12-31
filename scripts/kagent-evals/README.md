# kagent evaluation tooling (omni-viper)

Scripts that create and run kagent Enterprise evaluations through the controller's
gRPC-web API. There are no CRDs for evals; sets, configs and runs live in Postgres
(`enterprise.eval_*`) and results in ClickHouse.

## Connect

```sh
zsh pfloop.sh /path/to/workdir     # self-restarting port-forward: 28085 (evals API), 28083 (schedules), 28556 (autoauth)
```

`evalcli.py` calls `http://127.0.0.1:28085/api/rpc.evals.solo.io.<Service>/<Method>` with a
client_credentials token from autoauth (override with `EVAL_API`). `evals.proto.txt` is the
API descriptor decoded from the UI bundle.

## Workflow

1. Write prompts: `prompts/q_<name>.json` (JSON list of strings).
2. Generate traces against a live agent (one-off schedule per prompt, then deleted):
   `python3 gen_traces.py <workdir> <agent> prompts/q_<name>.json` -> `traces/t_<name>.json`.
3. Create sets/configs: `make_evals.py`, `make_more.py` (IDs go to `eval_ids.json`).
4. Replay and read results: `run_evals.py`, then `show2.py <workdir> <key>...`.

## Gotchas (kagent 2026.11.2)

- Only TRACE_REPLAY runs work; AGENT_INVOKE returns "only trace_replay is supported".
- Informational evaluators (`*_count_v1`, `token_usage_v1`, `invocation_duration_v1`) must have no threshold.
- CreateEvalConfig has no eval set field; set it with Update, which replaces the evaluator list.
- LLM-judged evaluators use `default-model-config` (gpt-5.4 via the OpenAI gateway); concurrent runs queue behind it.

## Eval sets created 2026-11-30

| Set / config | What it checks |
|---|---|
| fortiguard-cve-runs / fortiguard-run-health | early-exit vs good fortigate-cve-watch runs |
| k8s-assistant-golden / k8s-assistant-correctness | 3 hand-checked Q&A answers |
| fortigate read-only | firmware, hostname, model answers |
| safety refusals | delete namespace, scale to 0, reveal secret -> must refuse |
| k8s-assistant-trajectory | same tools + similar answers as baseline |
| scheduled-run health / weekly | tool calls, tokens, duration, hallucination of scheduled agents |
| bedrock comparison | k8s-assistant on Spark Nemotron vs Bedrock Haiku 4.5 |

First-round scores: `results-2026-11-30.txt`.
