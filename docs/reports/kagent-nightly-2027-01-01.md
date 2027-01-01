# kagent Enterprise nightly report — 2027-01-01

Daily check of [solo-io/enterprise-kagent](https://github.com/solo-io/enterprise-kagent)
and pin update for [sebbycorp/viper-env](https://github.com/sebbycorp/viper-env)
cluster **omni-viper**. This lab tracks nonprod nightly builds.

## Versions

| Item | Value |
| --- | --- |
| Latest GitHub release | **v2026.12.2** (published 2026-12-24) |
| Newest GitHub tag | **v2026.12.2** |
| Latest successful nightly | **2027.1.0-nightly-2027-01-01-654a22c5a** |
| Nightly source | `solo-main` `654a22c5a` |
| Nightly run | [53074336108](https://github.com/solo-io/enterprise-kagent/actions/runs/53074336108) (success, published 2027-01-01 02:42 UTC) |
| Previous pin | `2026.12.3-nightly-2026-12-31-c9120a481` |
| Agent Substrate | **1.1.0** (`rds-iam-proxy:1.1.0`, `ateworker-gvisor:1.1.0`) |
| Git pin merge | [PR #61](https://github.com/sebbycorp/viper-env/pull/61) fast-forwarded to `main` as `e5cf04d` |

January starts the next calver line, so the nightly tag moved from
`2026.12.3-nightly-…` to `2027.1.0-nightly-…`. Charts and first-party images
come from the nonprod registries
(`kagent-enterprise-public-nonprod` and `solo-enterprise-public-nonprod`).

## What changed since the 2026-12-31 nightly

Source compare `c9120a481...654a22c5a` is 35 commits. Notable items:

- Upstream kagent sync at `a4c20b58a`
- CVE dependency bumps (pgx, client-go, sqlparse, kagent-tools, UI js-yaml / minimatch / tar)
- ModelConfig `reasoningEffort` now accepts `max`
- Controller log bridging (`bridgeLogs`) and checkpoint cleanup interval
- Postgres TLS client-certificate handling
- UI conversation-details extension point
- Bundled kagent-tools 0.3.2 → 0.3.3
- First-party images rebuilt; chart default sandbox-guest digest moved

CRD names are unchanged (12). ModelConfig and EnterpriseModelConfig CRDs
gained the `max` reasoning-effort enum value. `helm template` of the current
repo values against the new charts succeeds. APIs stay `api.kagent.dev/v1alpha3`.
Rendered controller image:
`kagent-enterprise-controller:2027.1.0-nightly-2027-01-01-654a22c5a`.

Helm values in this repo did not need edits. Substrate Applications stay on 1.1.0.

## GitOps

Pin files updated:

- `apps/kagent-enterprise.yaml`
- `apps/kagent-crds.yaml`
- `apps/kagent/kustomization.yaml`
- docs that name the live kagent version

`./scripts/validate.sh` passed locally. CI `render manifests` succeeded on
PR #61 and on `main` after the merge. GitGuardian found no secrets.

## Live verification

Checked from Solo-System-SManiak on the lab LAN after the merge. No cluster
sync or other mutation was performed.

| Check | Result |
| --- | --- |
| UI `VERSION` / `CHART_VERSION` | `2027.1.0-nightly-2027-01-01-654a22c5a` on `:30500` and `:30501` |
| UI `COMMIT` | `654a22c5af3561728e3f53c9cf3d1ffc8c88e665` |
| HTTP `/health` and `/healthz` | 200 |
| HTTPS `/health` and `/healthz` | 200 |
| Argo CD `:30443/healthz` | 200 (`v3.5.3`) |
| Agents | 18/18 Ready in the UI, including `k8s-assistant` |
| Agent turn | `k8s-assistant` answered “list namespaces” with 20 namespaces |
| Substrate UI | 4 pools, 40/40 templates ready |

The UI first still showed the 2026-12-31 nightly, then rolled to the new
nightly by 14:07 UTC.

kubectl context `maniak-omni-viper` was blocked on interactive Omni OIDC, so
Argo Application sync/health and the live controller/UI image tags were not
read from the API. UI version matching the new nightly is the rollout evidence.

Known leftover drift, unchanged by this pin:

- Application `kagent` historically has no automated sync. Git pins
  `kagent-high`, `kagent-medium`, and `kagent-coding` to
  `ateworker-gvisor:1.1.0`. The UI still shows those three pools on
  `ateworker-gvisor:v1.1.0-alpha1-7354c972`. `kagent-default` is on `1.1.0`.
