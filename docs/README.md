# Lab documentation

Operator notes for **omni-viper** (this GitOps repo). These files are
documentation only — they are not synced by Argo CD.

**Never commit secrets.** Vault path names, Kubernetes object names, and
placeholders such as `<REPLACE_ME>` are allowed. Tokens, API keys,
kubeconfigs, and license material are not.

| Doc | What it covers |
| --- | --- |
| [lab-homepage.md](lab-homepage.md) | Lab Homepage LXC (gethomepage) on iceman |
| [agentic-stack.md](agentic-stack.md) | kagent + agentgateway Enterprise via Argo CD: charts, Vault paths, cutover |
| [kagent-substrate.md](kagent-substrate.md) | kagent Enterprise + Agent Substrate on this Omni cluster: access, HTTPS UI `:30501`, upgrade runbooks |
| [reports/kagent-nightly-2027-01-01.md](reports/kagent-nightly-2027-01-01.md) | Daily kagent Enterprise nightly pin check and cluster verification |
| [enablement/kagent-substrate/](enablement/kagent-substrate/README.md) | Team enablement: build agents (models, AgentTemplate, Harness, WorkerPool) + quick live demo |
| [typesafe-jev.md](typesafe-jev.md) | TypeSafe / Jev MCP + gated SRE agent (plan) |
| [fortigate-agent-omni.md](fortigate-agent-omni.md) | FortiGate agent plan adapted from k8s-viper |

Cluster facts and the GitOps / Vault security model live in the
[root README](../README.md) and [clusters/omni-viper](../clusters/omni-viper/README.md).
