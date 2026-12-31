# Agentic stack: kagent Enterprise + agentgateway Enterprise (Argo CD)

Argo CD installs and configures kagent Enterprise, Agent Substrate and Solo
Enterprise for agentgateway on omni-viper. Earlier these were Helm releases
installed by hand, with values kept in `docs/`. The values now live in
[values/](../values/), and each chart is an Application under [apps/](../apps/).

```
apps/ (root Application omni-viper-root)
   wave -5  helm-repos.yaml               Argo CD OCI repo entries (public, no creds)
   wave -3  gateway-api-crds              kubernetes-sigs/gateway-api v1.6.0 (standard)
   wave -2  agentic-platform              apps/agentic-platform: namespaces + ExternalSecrets
   wave -1  enterprise-agentgateway-crds  kagent-crds  substrate-crds
   wave  0  substrate-podcert  substrate  enterprise-agentgateway  management  kagent-enterprise
   (ApplicationSet)  agentgateway-system  apps/agentgateway-system (Gateways, backends, routes)
                     kagent               apps/kagent (Harnesses, WorkerPools, Agents)
```

## Versions

| Component | Chart (`us-docker.pkg.dev/...`) | Version | Release → namespace | Values |
| --- | --- | --- | --- | --- |
| agentgateway CRDs | `enterprise-agentgateway/charts/enterprise-agentgateway-crds` | v2026.12.0 | `enterprise-agentgateway-crds` → `agentgateway-system` | — |
| agentgateway control plane | `enterprise-agentgateway/charts/enterprise-agentgateway` | v2026.12.0 | `enterprise-agentgateway` → `agentgateway-system` | [enterprise-agentgateway.yaml](../values/enterprise-agentgateway.yaml) |
| Solo Enterprise UI | `solo-enterprise-helm/charts/management` | 0.5.18 | `management` → `agentgateway-system` | [management.yaml](../values/management.yaml) |
| kagent CRDs | `developers-369321/kagent-enterprise-public-nonprod/charts/kagent-enterprise-crds` | 2026.12.3-nightly-2026-12-31-c9120a481 | `kagent-crds` → `kagent` | — |
| kagent | `developers-369321/kagent-enterprise-public-nonprod/charts/kagent-enterprise` | 2026.12.3-nightly-2026-12-31-c9120a481 | `kagent` → `kagent` | [kagent-enterprise.yaml](../values/kagent-enterprise.yaml) |
| Substrate CRDs / podcert / core | `enterprise-substrate-helm/substrate{-crds,-podcert,}` | 1.1.0 | `substrate*` → `ate-system` / `podcertificate-controller-system` | [substrate.yaml](../values/substrate.yaml) |

kagent nightly `2026.12.3-nightly-2026-12-31-c9120a481` (2026-12-31, `solo-main`
`c9120a481`) stays on `api.kagent.dev/v1alpha3` and still pairs with Agent
Substrate 1.1.0. Charts and first-party images come from the nonprod
registries (`kagent-enterprise-public-nonprod` and
`solo-enterprise-public-nonprod`); anonymous pulls work. The gVisor worker
image stays `ateworker-gvisor:1.1.0`. The in-place upgrade from 2026.12.2
keeps Postgres data. See the upgrade note in
[kagent-substrate.md](kagent-substrate.md). ApplicationSet `omni-viper-apps`
enables automated sync for Application `kagent`, so the high, medium, and
coding WorkerPools pick up the new image with the rest of the stack. A
WorkerPool left on the previous image cannot start or restore Actors once the
substrate control plane is newer. Kubernetes 1.36 on this cluster keeps native
pod certificates (`certificates.k8s.io/v1beta1`); the 1.1.0 substrate chart
still requires that API. Do not flip `usePodCertificateAPI`.

Each `releaseName` matches the Helm release that was installed by hand, so
Argo CD renders the same object names and label selectors and takes the live
objects over without recreating them. When Argo adopts the release, it moves
agentgateway from v2026.10.0 to v2026.10.2 in place. v2026.10.2 adds the
`EnterpriseAgentgatewayRbacPolicy` CRD and an optional built-in UI subchart
(`ui.enabled`, off by default). The license Secret name and key are unchanged.

v2026.11.0 (2026-11-14) adds the `EnterpriseAgentgatewayRoleBinding` CRD, an
optional identity service (`identity.enabled`, off) and `licensing.licenseFilePath`,
and drops the `agentgatewayModels.enabled` value. None of these are used here.

v2026.11.1 (2026-11-18) changes no CRDs. It adds per-component Istio ambient
enrollment (`*.istio.ambient.mode`, default `inherit`; the controller pod now
gets `istio.io/dataplane-mode: none`), and the built-in UI subchart's ClickHouse
database defaults to `agwe`. No Istio and no `ui.enabled` here, so neither
matters. The CRD chart sets `installRBACPolicyCRD: false` because the management
chart owns the `EnterpriseAgentgatewayRBACPolicy` CRD.

v2026.11.1-patch.0 (2026-11-18) changes only the image tags; the CRD chart
renders the same. The Solo Enterprise UI moved from 0.5.9 to 0.5.18 on
2026-11-23: new UI, collector (0.163.2) and ClickHouse (26.3.62.3) images, and
the k8sobjects collector now watches `agentgatewaymodels` and `listenersets`
instead of core `Endpoints`. No values changed.

v2026.12.0 (2026-12-02) adds the `EnterpriseAgentgatewayModel` CRD (the
controller Role gains `enterpriseagentgatewaymodels`), and the CRD chart now
renders all CRDs from compact JSON so the Helm release Secret stays small;
`installRBACPolicyCRD: false` still skips the RBACPolicy CRD that management
owns. The control plane chart adds `extensionDeployer.enabled` (default `true`,
same runtime-deployed extensions as before) with opt-in Helm-installed
`extAuth`/`rateLimiter`/`extCache`/`waf`, a `database.url` Postgres Secret
reference, and `budgets.backend` (default `rls`, now deprecated and slated for
removal in the next release; `postgres` needs `database.url` and resets budget
usage). The controller pod gets the restricted security context
(`runAsNonRoot`, `seccompProfile: RuntimeDefault`). Breaking changes in the
release (STS scope narrowing, JWT email as the default `user` attribute,
`PreRouting` rejected with `entRateLimit` or Service targets) touch nothing
configured here. No values changed.

Solo Enterprise UI features (`products.agentgateway.features` in
[management.yaml](../values/management.yaml)): management 0.5.18 has two flags,
both on. `cost-management` shows Cost Management, Budgets, Dimensions and
Virtual Keys, and grants the UI cluster-wide `get/list/watch` on Secrets
(virtual-key metadata). `cost-management-writes` lets the UI create budgets,
dimensions and virtual keys, adding `create/update/patch/delete` on Secrets;
the TD demo (`demos/td-traffic`) uses those pages, so writes stay on. Cost data
comes from the bundled ClickHouse that management already runs.

Equivalent to the upstream install:

```bash
helm upgrade -i -n agentgateway-system --version v2026.12.0 enterprise-agentgateway-crds \
  oci://us-docker.pkg.dev/solo-public/enterprise-agentgateway/charts/enterprise-agentgateway-crds \
  --set installRBACPolicyCRD=false
helm upgrade -i -n agentgateway-system --version v2026.12.0 enterprise-agentgateway \
  oci://us-docker.pkg.dev/solo-public/enterprise-agentgateway/charts/enterprise-agentgateway \
  --set-string licensing.licenseKey=$AGENTGATEWAY_LICENSE_KEY
```

Here the license comes from Vault (`secret/lab/viper/licenses`, property
`agentgateway`) through ESO instead of `--set-string`. Do not run those Helm
commands against omni-viper: Argo CD owns these releases.

To upgrade a chart, bump `targetRevision` in `apps/<name>.yaml` in a PR. Keep
kagent and Substrate in lockstep, and check the harness runtime pairing in
[kagent-substrate.md](kagent-substrate.md).

## Endpoints

| Surface | URL | Defined in |
| --- | --- | --- |
| agentgateway proxy | `http://172.16.10.59:30800` (`/openai`, `/spark`, `/llm`, `/mcp/fortigate`, …) | `apps/agentgateway-system/gateway.yaml` |
| Bedrock proxy | `http://172.16.10.59:30801` | `apps/agentgateway-system/bedrock-gateway.yaml` |
| Solo Enterprise UI | `http://172.16.10.59:30400` | `apps/agentgateway-system/ui-nodeport.yaml` |
| kagent UI | `http://172.16.10.59:30500` (HTTPS `:30501` via nginx `kagent-ui-tls`, not in git) | `apps/kagent/ui-nodeport.yaml` |
| DGX Spark (vLLM) | `dgx-spark.kagent.svc:8000` → `172.16.10.173:8000` | `apps/kagent/dgx-spark.yaml` |

Neither chart can pin a nodePort, so the chart Services are `ClusterIP` and
separate NodePort Services hold the fixed ports.

The Solo UI Models page lists `agentgateway.dev/v1alpha1` `AgentgatewayModel`
(`agentgatewaymodels`). The k8sobjects collector stores those objects, and
`ListAgentgatewayModels` reads them back. `AgentgatewayBackend` routes do not
appear there. The lab models (gpt-4.1, o3, gpt-5.4, gpt-5.5, gpt-4o-mini,
nemotron-3.5-super-vl, Bedrock Haiku) are `AgentgatewayModel` resources on
`HTTPRoute` `llm-models` (`/llm`), in
[agentgateway-models.yaml](../apps/agentgateway-system/agentgateway-models.yaml).
Clients call `http://172.16.10.59:30800/llm/v1` and name the model in the body.
The existing backend routes stay in place.

## Secrets

Every chart runs with `licensing.createSecret: false`. ESO writes each
Secret from Vault through `ClusterSecretStore/vault-lab`. All paths sit under
`secret/lab/viper/`, which the `viper-eso` policy already covers.

| Vault (KV v2) | Properties | Kubernetes Secret(s) |
| --- | --- | --- |
| `secret/lab/viper/licenses` | `kagent` | `kagent/enterprise-kagent-license` (`enterprise-kagent-license-key`) |
| | `agentgateway` | `agentgateway-system/enterprise-agentgateway-license`, `ate-system/enterprise-agentgateway-license` (`enterprise-agentgateway-license-key`) |
| | `management` | `agentgateway-system/management-license` (`license-key`) |
| `secret/lab/viper/postgres` | `kagent`, `substrate_owner`, `substrate_readwrite` | `kagent/kagent-postgres`, `ate-system/substrate-postgres-{owner,readwrite}` |
| `secret/lab/viper/models` | `openai_authorization`, `spark_api_key` | `agentgateway-system/openai-secret`, `kagent/kagent-spark-openai` |
| `secret/lab/bedrock` | `BEDROCK_API_KEY` | `agentgateway-system/bedrock-secret` |

Copy each value from the live Secret so nothing changes:

```bash
export VAULT_ADDR=http://172.16.10.111:8200
get() { kubectl -n "$1" get secret "$2" -o jsonpath="{.data.$3}" | base64 -d; }

vault kv put secret/lab/viper/licenses \
  kagent="$(get kagent enterprise-kagent-license enterprise-kagent-license-key)" \
  agentgateway="$(get agentgateway-system enterprise-agentgateway-license enterprise-agentgateway-license-key)" \
  management="$(get agentgateway-system management-license license-key)"

vault kv put secret/lab/viper/postgres \
  kagent="$(get kagent kagent-postgres connectionString)" \
  substrate_owner="$(get ate-system substrate-postgres-owner ownerConnectionString)" \
  substrate_readwrite="$(get ate-system substrate-postgres-readwrite readWriteConnectionString)"

vault kv put secret/lab/viper/models \
  openai_authorization="$(get agentgateway-system openai-secret Authorization)" \
  spark_api_key="$(get kagent kagent-spark-openai OPENAI_API_KEY)"
```

## Not managed by Argo CD

- **Postgres**: StatefulSet `postgres/postgres`. Its volumeClaimTemplates are
  immutable, so Argo CD does not adopt it.
- **`ate-system/postgres-ca-pool`**: create it once with `kubectl ate admin make-ca-pool`.
- **cert-manager**, the lab CA and the nginx `kagent-ui-tls` front (NodePort 30501).
- **Talos feature gates** `PodCertificateRequest` and `ClusterTrustBundle`, set in Omni.

## Moving off the hand-installed Helm releases

Merging to `main` is the deploy, because the root Application auto-syncs. In order:

1. **Before merge**: run the `vault kv put` commands above. If you merge
   first, ESO cannot create the license Secrets and the controllers fail.
2. **Before merge**: check the installed Gateway API bundle version, to make
   sure v1.6.0 is not a downgrade:
   `kubectl get crd gateways.gateway.networking.k8s.io -o jsonpath='{.metadata.annotations.gateway\.networking\.k8s\.io/bundle-version}'`
3. **Merge.** Then watch: `kubectl -n argocd get applications`.
4. **One-time patch**: the management chart hardcodes `maxSurge: 1`, and the
   node cannot fit two UI pods. Argo CD ignores `/spec/strategy` on that
   Deployment, so patch it once:
   `kubectl -n agentgateway-system patch deploy solo-enterprise-ui -p '{"spec":{"strategy":{"rollingUpdate":{"maxSurge":0,"maxUnavailable":1}}}}'`
5. **Clean up**: after every Application is Synced/Healthy, delete the Helm
   release records (`kubectl -n <ns> delete secret -l owner=helm,name=<release>`)
   so nobody runs `helm upgrade` against Argo-owned objects. **Do not run
   `helm uninstall`**, because it would delete the live objects.

Handover note (2026-10-29): during the takeover the chart UI Services switch
to ClusterIP while the new pinned NodePort Services claim 30400/30500. An app
whose first sync of the new revision fails on "port already allocated" is not
re-attempted for that same commit. If a UI port stays dark, resync the app
(`argocd app sync kagent`) or push any commit. The ApplicationSet now has a
retry policy, so later revisions recover on their own.

Sync waves only order when Applications are created. Argo CD does not wait for
a child Application to be healthy without an Application health check in
`argocd-cm`. Each Application therefore retries with backoff and uses
`SkipDryRunOnMissingResource`. The `*-crds` Applications run with
`prune: false`, because deleting a CRD deletes every object of that kind.

## Making changes

- **Chart values**: edit `values/<chart>.yaml`.
- **Chart version**: edit `targetRevision` in `apps/<name>.yaml`.
- **Gateway and agent config**: edit `apps/agentgateway-system/` and `apps/kagent/`.
- **Check locally**: `./scripts/validate.sh` runs `kustomize build` on every
  folder and `helm template` on every chart. CI runs it on PRs.
