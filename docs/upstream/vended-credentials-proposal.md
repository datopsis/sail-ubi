# Proposal: Iceberg REST vended credentials in Sail

Owner decision 2026-12-20: not posted. When a Sail release containing #3210 ships, upgrade sail-ubi and run the protected-table tests; post this follow-up only if testing finds a real gap.

Researched 2026-12-20. The coordinator drafts; only the owner posts personally.
No Sail changes, engine upgrade, runtime qualification or architecture change
are included. Our pin remains Sail 0.7.3.

## Current upstream findings

The original feature request needs updating: credential vending has now been
implemented on upstream main.

- Latest published release: [v0.8.0](https://github.com/lakehq/sail/releases/tag/v0.8.0),
  published 2026-12-08, tag commit `2880211d67f8e95eba23636080d06e23dcc3efb7`.
  [#3210](https://github.com/lakehq/sail/pull/3210) merged on 2026-12-09 at
  `713d7bd2bba7a38becc48be8914136b749b6247b`, immediately after that tag;
  it is not included in 0.8.0. Main was
  [`da64249b745057df4ad1b565ff0bb0633f55153c`](https://github.com/lakehq/sail/commit/da64249b745057df4ad1b565ff0bb0633f55153c)
  when checked. Do not equate latest release with latest main.
- [#3210's design and limitations](https://github.com/lakehq/sail/pull/3210)
  cover S3, Azure and GCS, read/write routes, refresh, cache scoping and worker
  credential delivery. Main's [Iceberg REST guide](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/docs/guide/catalog/iceberg-rest.md#L19-L20)
  documents `vended_credentials=true`, off by default, and delegation negotiation.
  This is a follow-up design question, not a proposal to reimplement #3210.
- In our [0.7.3 source](https://github.com/lakehq/sail/blob/v0.7.3/crates/sail-iceberg/src/lake_source.rs#L1250-L1259),
  supplied storage credentials trigger the unimplemented warning. The
  [configurable delegation header PR #2920](https://github.com/lakehq/sail/pull/2920)
  merged 2026-11-04 and is in 0.8.0; sending a header alone does not install
  storage credentials.
- [#2932 closed 2026-11-04](https://github.com/lakehq/sail/pull/2932#issuecomment-6626411133):
  linhr requested discussion first and a general design including cluster mode.
  [#2929's rejection](https://github.com/lakehq/sail/pull/2929#issuecomment-6625018093)
  cites partially changed catalogs during concurrent queries and recommends a
  lightweight server per client with different catalogs. Keep that baseline.
- [#2214](https://github.com/lakehq/sail/issues/2214) remains open for per-read S3
  credentials/Lake Formation; linhr's
  [later update](https://github.com/lakehq/sail/issues/2214#issuecomment-7764367808)
  confirms Iceberg REST and Unity support and the merged Glue work in #3321.
  [#1491](https://github.com/lakehq/sail/issues/1491) is an older closed question.
  [#594](https://github.com/lakehq/sail/issues/594) is still an open Tonic-options
  issue, separate from storage credential vending.

Search coverage: GitHub issues and PRs (all states) for `vended`,
`storage credentials`, `X-Iceberg-Access-Delegation`, and credential titles;
all 52 public Discussions, including bodies, for credential/Iceberg/delegation
terms. No dedicated public vending RFC or Discussion was found. The related
[Horizon/Polaris Discussion #3369](https://github.com/lakehq/sail/discussions/3369)
asks about catalog compatibility, not this design. Private Slack/internal
prototypes were not consulted. Search results are a dated observation.

## Object-store source map

These observations describe the inspected code, not new implementation work.

- In [0.7.3](https://github.com/lakehq/sail/blob/v0.7.3/crates/sail-object-store/src/registry.rs#L24-L40)
  and [0.8.0](https://github.com/lakehq/sail/blob/2880211d67f8e95eba23636080d06e23dcc3efb7/crates/sail-object-store/src/registry.rs#L30-L46),
  `ObjectStoreKey` holds URL scheme, authority and optional session fingerprint;
  the path is not part of that key.
- Main's [registry key](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/crates/sail-object-store/src/registry.rs#L37-L49)
  is canonical storage scheme plus authority. Path routing is a separate layer:
  [session-owned `VendedObjectStores`](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/crates/sail-object-store/src/vended/mod.rs#L55-L90)
  installs prefix routes, with a
  [catalog/namespace/table owner](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/crates/sail-object-store/src/vended/types.rs#L20-L31)
  and [canonical scheme/authority/prefix target](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/crates/sail-object-store/src/vended/types.rs#L172-L193).
  Longest matching prefix routing and multipart dispatch already exist; do not
  propose simply registering another bucket-wide client.
- Main's [credential refresh](https://github.com/lakehq/sail/blob/da64249b745057df4ad1b565ff0bb0633f55153c/crates/sail-catalog-iceberg/src/provider.rs#L3015-L3144)
  uses `loadCredentials` and compatibility fallback to `loadTable`.
  #3210 documents ambient fallback when no credentials are vended and
  session-wide URL-prefix routing, including shared-prefix limitations.
  The stricter contract below is proposed behavior, not a claim that main
  already guarantees it or a demonstrated defect in main.

## Ready-to-post text

### Iceberg REST credential vending: strict storage scope and lifecycle follow-up

Thanks for implementing credential vending in [#3210](https://github.com/lakehq/sail/pull/3210).
Our use case is catalog-authorized S3 access with short-lived STS credentials
and no ambient S3 credentials on compute. On our pinned Sail 0.7.3, catalog
metadata succeeds but data access fails with `no credentials found in chain`
on native amd64 and arm64 ([public results](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/evals/phase-d-d09.md)).
This is historical evidence, not a reproduction on main. We see #3210 merged
after 0.8.0; we would like to discuss the remaining contract before offering code.

**Scope.** S3 first for our validation: reads and writes using Iceberg REST
`loadTable` response `config` and per-prefix `storage-credentials`, including
metadata, manifests, data, deletes and multipart writes. Preserve the array's
precedence over legacy config and use `X-Iceberg-Access-Delegation:
vended-credentials` with the existing opt-in. Include create/staged-write
credentials so the first write works. Reuse the general cloud abstraction;
remote signing and per-session catalog reconfiguration are separate work.

**Design question.** Could the existing object-store layer offer an immutable
table-access binding: catalog identity, table identity, validated path prefixes
and read/write intent? Resolve this binding once for a query or operation;
another concurrent table load must not retarget its credentials. Prefer exact
owner bindings and segment-aware prefix routing over a bucket-wide replacement.
Reject ambiguous ownership rather than letting registration order choose.
Credential material may rotate atomically within the same binding; catalog
configuration, identity and scope stay fixed. This follows
[#2929's guidance](https://github.com/lakehq/sail/pull/2929#issuecomment-6625018093)
and works with one lightweight server per client. It builds on #3210's routes
and generations rather than introducing mutable session catalog settings.

Refresh before expiry through the catalog's table credentials endpoint
(`GET /v1/{prefix}/namespaces/{namespace}/tables/{table}/credentials`), with
bounded retries and coordinated refresh per binding. Reuse main's negotiated
`loadTable` compatibility path for catalogs without that endpoint. A refresh
must preserve or narrow the binding's scope. Use an unexpired credential during
a transient failure only until its expiry; fail closed afterward. Treat catalog
authorization denial as authoritative. Define a bounded lease/revalidation
policy for credentials without expiry metadata.

For catalog-vended access, we need a strict policy: no fallback to ambient
credentials on missing, malformed, expired or refused credentials, refresh
failure, or an unmatched path. With strict vending selected, an empty response
is an error too. Keep ordinary ambient access an explicit separate policy for
non-vended workloads. Is a static per-catalog strict option appropriate, given
the compatibility fallback documented in #3210?

**Security and cluster contract.** Keep secrets out of plans, explain output,
logs and serialized cache keys; isolate caches by binding and credential
generation. Invalidate affected entries on rotation, revocation and teardown.
Keep S3 clients on explicit credentials, validate scope before storage access,
and reject cross-binding copy/rename. This does not establish hostile SQL tenant
isolation. Design local and cluster behavior together: reuse driver-mediated
worker acquisition with session ownership checks, equivalent expiry and failure
semantics, and a protected credential channel. #3210 documents unencrypted
internal gRPC; deployment network isolation remains necessary, and transport
protection needs agreement before claiming end-to-end confidentiality.

**Validation offer.** Start with mocked REST/S3 and a controlled clock: array
versus config precedence; two tables sharing a bucket; concurrent queries and
same-prefix ownership; read-to-write upgrade; multipart and staged writes;
rotation, denied/failed refresh and expiry; strict rejection despite ambient
credentials being present; cache isolation and redaction. Repeat read/write and
refresh cases through workers, including session mismatch and teardown. Then
run isolated STS-backed integration on native amd64 and arm64 without ambient
S3 keys. We have not run this plan against main. Would this use case fit your
intended design? We can contribute tests or implementation if maintainers want
it, after agreeing scope and coordination with existing work.

## Public evidence and limits

- [D09 report at the reviewed public revision](https://github.com/datopsis/lakehouse-integration/blob/ed2d640086cac918df65b289032132c161a189b7/docs/evals/phase-d-d09.md):
  the combined diagnostic has metadata HTTP 200 and subsequent storage-chain
  failure on both native CPUs. Its overall profile is RED; it is not successful
  Sail data access or a main-branch test.
- [Combined diagnostic run](https://github.com/datopsis/lakehouse-integration/actions/runs/47110686445),
  native [amd64 job](https://github.com/datopsis/lakehouse-integration/actions/runs/47110686445/job/144268349441)
  and [arm64 job](https://github.com/datopsis/lakehouse-integration/actions/runs/47110686445/job/144268348709).
  The report's later
  [post-merge run](https://github.com/datopsis/lakehouse-integration/actions/runs/50581865934)
  repeats the Sail credential-chain failure but has an additional diagnostic
  harness failure. Do not present that run as failing only for upstream gaps.

Only public references and bounded functional observations are included here.
No new engine runtime, expiry, interoperability or cluster test was performed.
No private material, advisory identifiers or attack details are included.

## Owner posting route

Reply in the existing implementation thread:
**<https://github.com/lakehq/sail/pull/3210>**. It contains the current design and
limitations and avoids reopening the superseded implementation proposal #2932.
Do not attach this to #594 (keepalive) or #2214 (broader S3/Lake Formation scope).

If maintainers prefer a separate venue, use a **GitHub Discussion** at
<https://github.com/lakehq/sail/discussions>, linked back to #3210, because this
asks for agreement on semantics and contribution scope rather than reporting a
verified main-branch bug. No dedicated existing vending Discussion was found;
do not create a duplicate issue asserting vending is unimplemented. Recheck
threads immediately before the owner posts. The owner alone submits or replies;
this document and its sail-ubi PR authorize no upstream action.
