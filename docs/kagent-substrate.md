# kagent Enterprise + Agent Substrate (omni-viper)

This is the **Omni** path for kagent and Agent Substrate on cluster
`omni-viper`. It is **not** the older k3s / Docker install documented on
[sebbycorp/k8s-viper](https://github.com/sebbycorp/k8s-viper). Use that
repo only as a cross-link for historical k3s-viper notes or for FortiGate
manifest originals ([fortigate-agent-omni.md](fortigate-agent-omni.md)).

## Cluster / access

| Fact | Value |
| --- | --- |
| Cluster | `omni-viper` |
| Omni UI | https://maniak.na-west-1.omni.siderolabs.io/ |
| Node | `talos-cyv-ekb` @ `172.16.10.59` (moved from `172.16.10.178` on 2026-11-02) |
| Versions | Talos **v1.13.10**, Kubernetes **v1.36.4** (upgrade 2026-09-16) |
| Feature gates | `PodCertificateRequest` + `ClusterTrustBundle` (required for Agent Substrate) |
| kagent | Solo Enterprise for kagent **2027.1.0-nightly-2027-01-01-654a22c5a** (nonprod nightly of 2027-01-01; in-place from the 2026-12-31 nightly) |
| Agent Substrate | Substrate Enterprise **1.1.0** (paired with this kagent nightly; was 1.1.0-alpha2-c5e788ef) |
| Argo CD | https://172.16.10.59:30443 and :30080 |
| kagent UI (HTTPS, preferred) | https://viper.maniak.lab:30501/ |
| kagent UI (HTTP, fallback) | http://172.16.10.59:30500 |
| Host placement | Should live on Proxmox **iceman** (`172.16.10.5`); guests are migrating off **viper** (`172.16.10.6`) |

### Namespaces

| Namespace | Role |
| --- | --- |
| `kagent` | kagent controller, agents, MCP servers, WorkerPools |
| `ate-system` | Agent Substrate (ATE) |
| `podcertificate-controller-system` | Substrate pod-certificate signer (`substrate-podcert`) |
| `postgres` | In-cluster Postgres for kagent + Substrate (lab grade, **no backups**) |

Kubeconfigs and Omni service-account tokens stay on the operator
workstation. **Never commit them.**

## kagent UI (HTTPS)

**Primary URL:** https://viper.maniak.lab:30501/

hosts / DNS (required for the hostname URL):

```text
172.16.10.59 viper.maniak.lab
```

Use **`viper.maniak.lab`**, not `kagent.viper.lab` or `kagent.maniak.lab`.
The live `kagent-ui-tls` certificate has SANs DNS `viper.maniak.lab` and IP
`172.16.10.178`, which is the node's **old** address (checked 2026-11-24, valid
to 2027-09-17). The hostname URL is therefore fine, but
https://172.16.10.59:30501/ gives a name mismatch until infra re-issues the
cert with the new IP SAN. Do not re-issue it from this repo.

This is an **intentional lab self-signed / internal CA**, not Let’s
Encrypt. The UI needs a browser **secure context** so
`crypto.randomUUID` works (for example `/schedules/new`). A
`crypto.randomUUID` polyfill on plain HTTP was a temporary workaround;
HTTPS is the proper fix.

HTTP NodePort **30500** remains as a fallback (plain HTTP; not a
secure context). Prefer HTTPS for UI features that need a secure
context. The chart cannot pin a nodePort, so the chart Service
`kagent-ui` stays ClusterIP and
[apps/kagent/ui-nodeport.yaml](../apps/kagent/ui-nodeport.yaml) pins 30500.

### Already live (do not redeploy)

These objects are already on the cluster. This page is operator docs
only — do not reinstall cert-manager or re-issue the lab CA from this
repo.

| Object | Where / what |
| --- | --- |
| cert-manager | Namespace `cert-manager` |
| ClusterIssuer | `selfsigned-cluster-issuer` |
| Lab CA Certificate | `kagent-lab-ca` |
| Lab CA ClusterIssuer | `kagent-lab-ca-issuer` |
| UI Certificate | `kagent-ui-tls` in namespace `kagent` (secret `kagent-ui-tls`). Live SANs: DNS `viper.maniak.lab`, IP `172.16.10.178` (old node IP; should become `172.16.10.59` when infra re-issues) |
| TLS front | Deployment `kagent-ui-tls` (nginx) + Service NodePort **30501** terminating TLS → `kagent-ui:8080` |
| HTTP front | Service `kagent-ui-nodeport` NodePort **30500** (GitOps, `apps/kagent/ui-nodeport.yaml`) |

### Trust the lab CA

Browsers warn on first visit because this is a lab CA, not a public CA.

1. **Browser exception** — accept the warning on
   https://viper.maniak.lab:30501/ (enough for most lab use).
2. **Import the lab CA** — export the public CA cert from the cluster
   and add it to the OS / browser trust store:

```bash
kubectl -n cert-manager get secret kagent-lab-ca-secret \
  -o jsonpath='{.data.ca\.crt}' | base64 -d > kagent-lab-ca.crt
```

That file is a **public CA certificate** for trust, not a private key.
Do not commit it (`.gitignore` already excludes `*.crt`). Do not export
or commit TLS private keys.

## Install (Argo CD)

kagent 1.0.0-alpha10 was a re-platform of alpha3: the API group moved from
`kagent.dev` to **`api.kagent.dev/v1alpha3`**, Postgres is no longer bundled
and Agent Substrate is no longer a subchart.

Argo CD installs the charts (CRDs, Substrate, kagent) from
[values/](../values/). The licenses and connection strings come from Vault
through ESO. See [agentic-stack.md](agentic-stack.md) for the Applications,
the Vault layout and the one-time move off the hand-installed Helm releases.
Postgres (StatefulSet `postgres/postgres`, `pgvector/pgvector:pg16`, DBs
`kagent` and `substrate`) is still created by hand and has no backups.

### Upgrading kagent (alpha10 → alpha12, 2026-10-30)

- alpha11 split the database login: the controller takes
  `kagent-postgres-owner` (migrations, `SET ROLE kagent_owner`) and
  `kagent-postgres-readwrite` (`SET ROLE kagent_readwrite`). The old
  `connectionStringSecretRef` is ignored silently. Both Secrets carry the
  `kagent_user` login, so Vault needed no new value.
- The pre-1.0 migrations are compacted baselines ("databases must be
  recreated when it changes"), so an alpha bump needs fresh `kagent` and
  `enterprise` schemas. Sessions, memory and Postgres evals are lost; CRDs are
  not. Recreate them with the two `setup.sql` scripts from
  `solo-io/enterprise-kagent` at the release tag, as `postgres`:
  `go/core/pkg/postgressetup/setup.sql` (`kagent_owner_user=kagent_user`,
  its existing password; `kagent_readwrite_user=kagent_readwrite_user`, empty
  password), then `GRANT kagent_readwrite TO kagent_user` and
  `GRANT USAGE ON SCHEMA extensions TO kagent_readwrite` (pgvector), then
  `enterprise/services/solo-enterprise/migrations/postgres/setup/setup.sql`
  (`agentevals_user=`).
- Substrate must match the Substrate version in the kagent release's `go/go.mod` (alpha12 → 0.6.0).
- The ApplicationSet app `kagent` (Harnesses, WorkerPools) has no auto-sync:
  sync it by hand after a merge.
- Stop the old controller before the new one migrates: pause auto-sync on
  `kagent-enterprise` and scale `kagent-controller` to 0. During a rolling
  update the old pod keeps running while the new one isn't Ready, and on
  2026-10-30 alpha10 re-migrated the fresh schemas, so they had to be wiped twice.
- alpha12 dropped the `controller.substrate.enabled` alias. Without
  `controller.substrateClientCertificate.enabled: true` the controller dials
  ate-api with no CA or client cert and fails with "context deadline exceeded".
- The ClickHouse warning "schema version 11 is ahead of embedded 1" is expected:
  alpha12 compacted the ClickHouse baseline. Existing data stays and the
  controller runs in compatibility mode.

### Upgrading Substrate (0.5 → 0.6, 2026-10-30)

Values in `values/substrate.yaml`: `ateApi.authorization.bootstrapOwners` must
list `spiffe://cluster.local/ns/kagent/sa/kagent-controller`, because ate-api
authorizes every call through OpenFGA; without it agents fail with
`RuntimePreparationFailed (PermissionDenied)`. Also set
`preview: [PerTemplateSnapshotLocation]`, because the Harnesses set their own
snapshot location. `kagent install` sets both. Other changes:

- The worker image is renamed to `ateworker-gvisor`. WorkerPools take
  `spec.sandboxClasses: [{name: gvisor, configRef: {name: gvisor-default}}]`
  instead of `sandboxClass`.
- Stale Helm field ownership: the pre-Argo Helm releases' `helm` field
  manager keeps fields that 0.6 moved, such as `ATE_STORAGE_BACKEND` and the
  `AWS_*` variables on atelet and ate-api-server, and atelet's old 8085 `grpc`
  port. 0.6 refuses to start with them. Remove the `helm` entries from
  `managedFields` on Argo-tracked workloads, then drop the stale fields once.
- Reset by hand (not in git):
  - Recreate `ate-system/actor-id-jwt-pool` with
    `kubectl ate admin make-jwt-pool` (v0.6.0), which now also needs a `jwks` key.
  - Remove `actorIdentityJWTProvider` from the `ate-api-authentication`
    ConfigMap.
  - Delete `/var/lib/ate/image-cache` on the node (its layout changed from v1 to v2).
  - Recreate the `substrate` schema with the v0.6.0
    `pkg/postgressetup/setup.sql`, because 0.5 worker rows don't parse in 0.6.
- Argo kept a stale schema for the changed CRDs (`ComparisonError ... field not
  declared in schema`) until the `argocd-application-controller` restarted.

### Upgrading kagent and Substrate (alpha12 / 0.6 → 2026.11.2 / 1.1, 2026-11-23)

kagent 2026.11.2 is built against Substrate 1.1.0-alpha1 (chart
`1.1.0-alpha1-7354c972`; the kagent release notes list the pair). Substrate has
no upgrade path from 0.6 ("reinstall"), its CRDs moved from `ate.dev/v1alpha1`
to `ate.dev/v1`, and kagent's baseline migration changed again, so this was a
reinstall of Substrate and fresh `kagent`, `enterprise` and `substrate` schemas.
From 2026.11.x on, the documented in-place upgrade keeps the data
(<https://docs.solo.io/kagent/latest/operations/upgrade/>).

What was done, in order:

1. Back up: `pg_dump --format=custom` of `kagent` and `substrate`, every
   kagent/`ate.dev` object, and the `kagent.scheduled_run` rows. Schedules live
   only in Postgres; their `data` column is the `ScheduledRun` protobuf.
   `kubectl exec ... pg_dump > file` and `kubectl cp` both truncated the 20 MB
   dump, so dump inside the pod and pull it in 2 MB `dd` chunks, then compare
   sha256.
2. Pause auto-sync on `omni-viper-root` and on `kagent-crds`,
   `kagent-enterprise`, `substrate`, `substrate-crds`, `substrate-podcert`
   (remove `spec.syncPolicy.automated`). With the root paused, set each child's
   `targetRevision` by hand and sync it with an `operation` patch. Merge the PR.
3. Scale `kagent-controller` to 0. Delete the WorkerPools, scale the
   `ate-system` Deployments to 0 and delete the `atelet` DaemonSet.
4. Delete the `workerpools`, `sandboxconfigs` and `csidriverconfigs` `ate.dev`
   CRDs. `SandboxConfig/gvisor-default` keeps a
   `sandboxconfig.ate.dev/workerpool-protection` finalizer that nothing removes
   once ate-controller is down; clear it by hand.
5. Recreate the three schemas as `postgres` without touching roles or
   passwords: `DROP SCHEMA x CASCADE; CREATE SCHEMA x AUTHORIZATION <owner>;`
   then the `REVOKE`/`GRANT USAGE`/four `ALTER DEFAULT PRIVILEGES` statements
   from `setup.sql`. Running `setup.sql` itself resets the login passwords to
   its variables, and an empty one clears the password.
6. On the node, delete `/var/lib/ate/image-cache` (required), plus `actors`
   and `snapshot-cache` (orphans of the wiped database).
7. Sync `substrate-podcert`, `substrate-crds`, `substrate`. The sync fails on
   the completed `rustfs-bucket-init` Job (immutable); delete the Job and sync
   again.
8. Sync `kagent-crds`, `kagent-enterprise`, then `kagent` (no auto-sync). All
   Agents went Ready in about a minute.
9. Put `automated` back on `omni-viper-root`; it restores the children.
10. Recreate the schedules through `ScheduledRunService/CreateScheduledRun`
    (gRPC-web on controller 8083, token from the autoauth sidecar on 5556).

Values that changed (`kagent install` 2026.11.2 sets the same):

- `values/substrate.yaml`: `preview` adds `GoldenEgressPolicy`;
  `bootstrapOwners` adds `system:serviceaccount:ate-system:ate-client`;
  `atenetRouter.ingressAllowedSPIFFEIDs` lists the kagent controller, because
  the router serves mTLS on 443 and kagent now dials
  `https://atenet-router.ate-system.svc:443`.
- Harnesses carry no `workload.image`: the controller uses the release's
  built-in runtime images (`config.harnessImages`, pinned by digest).
- The chart no longer deploys the `solo-enterprise-k8sobjects` collector by
  default, and it drops the `runtimes.kagent-enterprise.solo.io` CRD (still on
  the cluster, because `kagent-crds` does not prune).

Left for later: atelet still ships inside the `substrate` release
(`atelet.enabled`, deprecated). New installs use the separate
`substrate-atelet` chart, which the documented upgrade order needs (podcert,
atelet, WorkerPool image, CRDs, substrate, kagent). The 1.1.0-alpha2 chart
still defaults `atelet.enabled` to true, so this upgrade does not split it out.

### Upgrading kagent and Substrate (2026.11.2 / 1.1.0-alpha1 → 2026.12.0 / 1.1.0-alpha2, 2026-12-10)

kagent **2026.12.0** (published 2026-12-08) is built on upstream kagent
1.1.0-alpha1 plus 4 commits and pins Agent Substrate
**1.1.0-alpha2-c5e788ef**. From 2026.11.x the in-place upgrade keeps Postgres
data. The controller applies schema migrations on startup
(`config.database.skipMigrations` is false here). This is not a schema wipe.

No Helm values changed except the gVisor worker image, now
`ateworker-gvisor:v1.1.0-alpha2-c5e788ef` on `kagent-default` and on
`kagent-high`, `kagent-medium`, and `kagent-coding`. `helm template` of
`values/kagent-enterprise.yaml` and `values/substrate.yaml` against the new
charts succeeds. APIs stay `api.kagent.dev/v1alpha3` and `ate.dev/v1`.

omni-viper is Kubernetes 1.36.4 with the `PodCertificateRequest` and
`ClusterTrustBundle` feature gates. The alpha2 substrate chart still requires
`certificates.k8s.io/v1beta1`. Keep `usePodCertificateAPI: true`. Do not switch
this cluster to certificate compatibility mode for this bump.

Before merging, back up the `kagent` and `substrate` Postgres databases. A
downgrade needs that backup. The 2026.12.0 changelog does not move the bundled
ClickHouse line.

Argo CD auto-sync rolls `kagent-crds`, `kagent-enterprise`, `substrate-crds`,
`substrate-podcert`, and `substrate` together. Application `kagent` (Harnesses
and the high, medium, and coding WorkerPools) has no auto-sync. After the
merge, sync `kagent` so those pools leave `v1.1.0-alpha1-7354c972`. A
WorkerPool left on the previous image cannot start or restore Actors once the
substrate control plane is newer.

The upstream guide upgrades a separate `substrate-atelet` release and the
worker image before the substrate control plane. Atelet still ships inside
`substrate` here, so one sync rolls atelet and ate-api together. Afterward
check `kubectl -n ate-system rollout status daemonset/atelet`,
`kubectl -n kagent rollout status deployment/kagent-controller`, and
`kubectl get workerpools,agents -n kagent`.

Not turned on by this install: Agent Builder, `enterprise.rbac` CEL claim
mapping, and `enterprise.database.clickhouse.skipMigrations`. Session runtimes
suspend after 5 minutes without work (`config.runtimeDefaults.idleTimeout`,
default 300s) and may drain an in-flight turn for up to 20 minutes.
agentevals 0.16.2 is generally available; `agentevals.enabled` stays true.
That upgrade left the default on Spark Qwen. The chart default is now
OpenAI `gpt-5.4` via the agentgateway (`apiFormat: responses`). Spark
Nemotron (`nemotron-3.5-super-vl` via `dgx-spark.kagent.svc:8000`) remains available.

The 2026-12-10 automation could not open a TCP connection to the lab LAN
(`172.16.10.173:8000`, `172.16.10.59:30500`), so it did not confirm that DGX
Spark or the cluster was up. From the lab, `curl -s http://172.16.10.173:8000/v1/models`
should list `nemotron-3.5-super-vl`.

### Upgrading kagent and Substrate (2026.12.0 / 1.1.0-alpha2 → 2026.12.2 / 1.1.0, 2026-12-26)

Latest Solo Enterprise for kagent is **v2026.12.2** (published 2026-12-24).
It is a patch on the 2026.12 line, so the documented path is to go from
2026.12.0 to 2026.12.2 without stopping on 2026.12.1. 2026.12.2 is built on
upstream kagent 1.1.0 plus 22 commits and pins Agent Substrate **1.1.0**.
The in-place upgrade keeps Postgres data. The controller applies schema
migrations on startup (`config.database.skipMigrations` is false here).
Core migrations 000006 and 000007 are forward-only; a downgrade needs the
Postgres backup, not `kagent db migrate down`.

Helm values stay the same except the gVisor worker image, now
`ateworker-gvisor:1.1.0` (no `v` prefix) on `kagent-default` and on
`kagent-high`, `kagent-medium`, and `kagent-coding`. `helm template` of
`values/kagent-enterprise.yaml` and `values/substrate.yaml` against the new
charts succeeds. APIs stay `api.kagent.dev/v1alpha3` and `ate.dev/v1`.
2026.12.2 adds the `EnterpriseEgressPolicy` CRD.

omni-viper is Kubernetes 1.36.4 with the `PodCertificateRequest` and
`ClusterTrustBundle` feature gates. The 1.1.0 substrate chart still requires
`certificates.k8s.io/v1beta1`. Keep `usePodCertificateAPI: true`. Do not
switch this cluster to certificate compatibility mode for this bump. Current
Solo docs list native mode as Kubernetes 1.37+ (`certificates.k8s.io/v1`);
this lab stays on the 1.36 feature-gate path the chart still documents.

This install uses the bundled autoauth identity provider, not an external
OIDC issuer, so the 2026.12.2 OIDC TLS-verify default and JWKS checks do not
change sign-in here. The bundled ClickHouse moves to 26.8.71-alpine (same
26.8 line). ClickHouse data is an `emptyDir` unless a persistent volume is
added; this repo does not enable one. Request spans now carry
`a2a.method.name` in place of `a2a.method`. A custom OpenAI `baseUrl` no
longer allows egress to the public OpenAI host; agents here already call the
in-cluster agentgateway.

Argo CD auto-sync rolls `kagent-crds`, `kagent-enterprise`, `substrate-crds`,
`substrate-podcert`, and `substrate` together. ApplicationSet
`omni-viper-apps` also enables automated sync for Application `kagent`
(Harnesses and the high, medium, and coding WorkerPools). After the merge,
confirm those pools leave `v1.1.0-alpha2-c5e788ef`. If auto-sync on `kagent`
is paused on the live Application, sync it by hand.

The upstream guide upgrades a separate `substrate-atelet` release and the
worker image before the substrate control plane. Atelet still ships inside
`substrate` here (`atelet.enabled` defaults to true), so one sync rolls
atelet and ate-api together. Afterward check
`kubectl -n ate-system rollout status daemonset/atelet`,
`kubectl -n kagent rollout status deployment/kagent-controller`, and
`kubectl get workerpools,agents -n kagent`. Then ask `k8s-assistant` a
question and confirm the controller image is `2026.12.2`.

The 2026-12-26 automation could not open a TCP connection to the lab LAN
(`172.16.10.59:30500`, `172.16.10.59:30443`, `172.16.10.173:8000`), so it
did not confirm that the cluster or DGX Spark was up. The public UI
`https://kagent.agentpwned.ai` answered HTTP 302 (Cloudflare Access). From
the lab, check Agents Ready and send one `k8s-assistant` turn.

### Upgrading kagent to the nightly (2026.12.2 → 2026.12.3-nightly-2026-12-29-edc5c801d, 2026-12-29)

This lab tracks Solo Enterprise for kagent **nightlies**, not only GitHub
releases. The latest successful nightly is
**2026.12.3-nightly-2026-12-29-edc5c801d**, built from `solo-main`
`edc5c801d` by [Enterprise Nightly Release run 52432393179](https://github.com/solo-io/enterprise-kagent/actions/runs/52432393179)
(published 2026-12-29). The latest GitHub release is still **v2026.12.2**.

Nightly charts live at
`oci://us-docker.pkg.dev/developers-369321/kagent-enterprise-public-nonprod/charts`.
The controller, harness, and sandbox-guest images use
`us-docker.pkg.dev/developers-369321/kagent-enterprise-public-nonprod`.
The UI image uses
`us-docker.pkg.dev/developers-369321/solo-enterprise-public-nonprod`.
Anonymous pulls of those nonprod artifacts succeed. Agent Substrate stays
on the public **1.1.0** charts and `ateworker-gvisor:1.1.0`; this nightly
still pins that Substrate line (`rds-iam-proxy:1.1.0`). CRD names are
unchanged from 2026.12.2. `helm template` of the current values against
the nightly charts succeeds. APIs stay `api.kagent.dev/v1alpha3`.

Argo CD auto-sync rolls `kagent-crds` and `kagent-enterprise` onto the
nightly. Substrate Applications stay on 1.1.0. After the merge, confirm
the controller image tag is `2026.12.3-nightly-2026-12-29-edc5c801d`,
Agents are Ready, and `k8s-assistant` answers one turn.

### Upgrading kagent nightly (2026.12.3-nightly-2026-12-29-edc5c801d → 2026.12.3-nightly-2026-12-30-d3b29f7ef, 2026-12-30)

The latest successful nightly is
**2026.12.3-nightly-2026-12-30-d3b29f7ef**, built from `solo-main`
`d3b29f7ef` by [Enterprise Nightly Release run 52661023890](https://github.com/solo-io/enterprise-kagent/actions/runs/52661023890)
(published 2026-12-30). The latest GitHub release is still **v2026.12.2**.
The only source change since the 2026-12-29 nightly is a Makefile target
that installs review skills; first-party images were rebuilt.

Charts stay on the nonprod registry. Agent Substrate stays on **1.1.0**
(`rds-iam-proxy:1.1.0`, `ateworker-gvisor:1.1.0`). CRD names are
unchanged. `helm template` of the current values against the new charts
succeeds. APIs stay `api.kagent.dev/v1alpha3`.

Argo CD auto-sync rolls `kagent-crds` and `kagent-enterprise` onto the
new nightly. After the merge, confirm the controller image tag is
`2026.12.3-nightly-2026-12-30-d3b29f7ef`, Agents are Ready, and
`k8s-assistant` answers one turn.

### Upgrading kagent nightly (2026.12.3-nightly-2026-12-30-d3b29f7ef → 2026.12.3-nightly-2026-12-31-c9120a481, 2026-12-31)

The latest successful nightly is
**2026.12.3-nightly-2026-12-31-c9120a481**, built from `solo-main`
`c9120a481` by [Enterprise Nightly Release run 52884635526](https://github.com/solo-io/enterprise-kagent/actions/runs/52884635526)
(published 2026-12-31). The latest GitHub release is still **v2026.12.2**.
Since the 2026-12-30 nightly the source changes are a controller token-sweep
fix, UI product-version display, eval-trace linking, and live UI CI tests.
First-party images were rebuilt; the chart default sandbox-guest digest
moved with that rebuild.

Charts stay on the nonprod registry. Agent Substrate stays on **1.1.0**
(`rds-iam-proxy:1.1.0`, `ateworker-gvisor:1.1.0`). CRD names are
unchanged. `helm template` of the current values against the new charts
succeeds. APIs stay `api.kagent.dev/v1alpha3`.

Argo CD auto-sync rolls `kagent-crds` and `kagent-enterprise` onto the
new nightly. After the merge, confirm the controller image tag is
`2026.12.3-nightly-2026-12-31-c9120a481`, Agents are Ready, and
`k8s-assistant` answers one turn.

### Upgrading kagent nightly (2026.12.3-nightly-2026-12-31-c9120a481 → 2027.1.0-nightly-2027-01-01-654a22c5a, 2027-01-01)

The latest successful nightly is
**2027.1.0-nightly-2027-01-01-654a22c5a**, built from `solo-main`
`654a22c5a` by [Enterprise Nightly Release run 53074336108](https://github.com/solo-io/enterprise-kagent/actions/runs/53074336108)
(published 2027-01-01). The latest GitHub release is still **v2026.12.2**.
January starts the next calver line, so the nightly tag moved from
`2026.12.3-nightly-…` to `2027.1.0-nightly-…`. Since the 2026-12-31 nightly
the source changes include an upstream kagent sync, CVE dependency bumps,
OpenAI `reasoningEffort: max`, controller log bridging, checkpoint cleanup
interval, Postgres TLS client-certificate handling, and UI conversation
extensions. First-party images were rebuilt; the chart default sandbox-guest
digest moved with that rebuild. Bundled kagent-tools moved from 0.3.2 to 0.3.3.

Charts stay on the nonprod registry. Agent Substrate stays on **1.1.0**
(`rds-iam-proxy:1.1.0`, `ateworker-gvisor:1.1.0`). CRD names are
unchanged; ModelConfig and EnterpriseModelConfig now accept
`reasoningEffort: max`. `helm template` of the current values against the
new charts succeeds. APIs stay `api.kagent.dev/v1alpha3`.

Argo CD auto-sync rolls `kagent-crds` and `kagent-enterprise` onto the
new nightly. After the merge, confirm the controller image tag is
`2027.1.0-nightly-2027-01-01-654a22c5a`, Agents are Ready, and
`k8s-assistant` answers one turn.

## Agent Substrate

| Preference | Value |
| --- | --- |
| Charts | `oci://us-docker.pkg.dev/solo-public/enterprise-substrate-helm` 1.1.0 |
| Worker image | `us-docker.pkg.dev/solo-public/substrate-enterprise/ateworker-gvisor:1.1.0` (renamed from `ateom-gvisor` in 0.6) |
| WorkerPools | `kagent-default` (chart), `kagent-high`, `kagent-medium`, `kagent-coding` (Argo) in namespace `kagent` |
| ate-api | `dns:///api.ate-system.svc:443` |

The old from-source install (`hack/install-ate.sh`, ko images on the
node registry `127.0.0.1:5000`) is retired; do not reference
`127.0.0.1:5000` images any more.

### Agents, Harnesses and tiers

In alpha10 an **Agent** (`api.kagent.dev/v1alpha3`) pairs one Harness
(`spec.harnessRef`) with one AgentTemplate (`spec.template.ref`). The
alpha3 `kagent.dev/harness` label and `Harness.spec.allowedAgentTemplates`
are gone. Substrate has no priority queue: a Harness points at exactly
one WorkerPool, so a "tier" is a Harness + its own WorkerPool. Manifests:
[apps/kagent](../apps/kagent/) (Argo CD app `kagent`) and
[apps/remarkable-diary/k8s-assistant.yaml](../apps/remarkable-diary/k8s-assistant.yaml).

| Tier | Harness | WorkerPool | Workers | PriorityClass | Agents |
| --- | --- | --- | --- | --- | --- |
| High | `high` | `kagent-high` | 2 (reserved) | `substrate-high` (100000, `preemptionPolicy: Never`) | `k8s-assistant-priority` |
| Medium | `medium` | `kagent-medium` | 2 (reserved) | `substrate-medium` (50000, `preemptionPolicy: Never`) | none yet |
| Low | `default` | `kagent-default` (chart `substrateWorkerPool.replicas`) | 3 | none | `k8s-assistant`, `fortigate` |
| Coding | `coding` (Codex runtime) | `kagent-coding` | 3 | none | `codex-coder` (ModelConfig `codex-gpt-5-4`) |

To move an agent to another tier, change `spec.harnessRef` on its Agent.
Worker pods request no CPU, so the extra pools fit on the CPU-bound node;
the PriorityClass only decides eviction order and never preempts other pods.
Under node pressure low-tier workers (no PriorityClass) are evicted first,
then medium, then high.

Harnesses set no `workload.image`. Since 2026.11.x the release ships its own
runtime images (`golang-adk`, `codex-harness`, `claude-harness` in
`us-docker.pkg.dev/solo-public/kagent-enterprise`, pinned by digest in the
controller's `config.harnessImages`), so the runtime always matches the
controller. Codex speaks the OpenAI
Responses API, so ModelConfig `codex-gpt-5-4` uses `apiFormat: responses`
and calls the in-cluster agentgateway over HTTP (`/openai/v1`). The
`/openai` backend has `policies.ai.routes` so `/v1/responses` isn't parsed
as Chat Completions. `default-model-config` uses that same URL and
`apiFormat: responses` for `gpt-5.4`.

## Models (kagent)

| ModelConfig | Provider | Notes |
| --- | --- | --- |
| `default-model-config` | OpenAI `gpt-5.4` (chart `providers.openAI`) | agentgateway `http://agentgateway-proxy.agentgateway-system.svc.cluster.local:8080/openai/v1`, `apiFormat: responses`. Gateway injects the real key from `openai-secret`; placeholder Secret `kagent-spark-openai` |
| `codex-gpt-5-4` | OpenAI `gpt-5.4` via agentgateway | Same gateway path. Gateway injects the real OpenAI key (Vault `secret/lab/oss-gateways/openai` or `secret/lab/openai`) |

Spark Nemotron remains available on Service `kagent/dgx-spark`
(`http://172.16.10.173:8000/v1`, served model `nemotron-3.5-super-vl` =
`nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4`, context 1048576)
and the agentgateway `/spark` route.

Wire keys with ExternalSecret → Kubernetes Secret. Do not paste key
values into this repo. Example Vault *path* (not a value):

```text
secret/lab/oss-gateways/openai
secret/lab/openai
```

If the ESO AppRole policy is scoped to `secret/data/lab/viper/*` only,
either copy a reference object under `secret/lab/viper/...` or extend
the policy out-of-band. Do not commit AppRole ids.

## Agent plans on this cluster

| Agent | Namespace | Docs | Status (docs write) |
| --- | --- | --- | --- |
| TypeSafe / Jev | `kagent` (not `ate-system`) | [typesafe-jev.md](typesafe-jev.md) | Vault key present; apply when cluster Ready |
| FortiGate | `kagent`, Harness `default` (WorkerPool `kagent-default`) | [fortigate-agent-omni.md](fortigate-agent-omni.md) | Applied by hand as `api.kagent.dev/v1alpha3` RemoteMCPServer `fortigate-mcp` + AgentTemplate/Agent `fortigate` (not in Argo) |

## Related surfaces

- Lab Homepage cards: [lab-homepage.md](lab-homepage.md)
- GitOps / Vault model: [root README](../README.md)
- Cluster overlay notes: [clusters/omni-viper](../clusters/omni-viper/README.md)
