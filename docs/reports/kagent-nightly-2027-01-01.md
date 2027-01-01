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

`./scripts/validate.sh` passed locally: every kustomize root rendered, and
every pinned Helm chart rendered, including the new nightly charts.

Live cluster verification is recorded after merge to `main`.
