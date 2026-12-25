# Shipped Sail RustSec gate

Owner policy: 2026-12-14. Our-fixable shipped advisories with patched versions
block, regardless of severity/type. Only identities from the hash-verified,
unmodified pinned upstream release lock qualify as upstream-only. CI verifies the
installed wheel bytes and exact lock before granting that classification. Unknown
inventory, provenance, malformed findings or audit disagreement fail closed.
Upstream-only fixable findings are reported in [RUSTSEC-UPSTREAM.md](RUSTSEC-UPSTREAM.md)
and [tracking issue #9](https://github.com/datopsis/sail-ubi/issues/9).
Both native gates compare their complete generated report section and the README
badge (unique advisory IDs across both architectures); drift fails CI.
No-patch advisories remain report-only under 2026-11-27. Build-only/proc-macro and
unselected crates remain reported. Crates we choose and OS/RPM packages retain
blocking gates; there are no advisory exemptions.

## Inventory

CI copies `pysail/_native.*.so` from the final image without executing it, then
compares its bytes with the SHA-256/size-verified, publisher-verified release wheel.
It reads ELF `.dep-v0` cargo-auditable metadata when present. Embedded metadata
must distinguish runtime and build dependencies (format >=2), identify the
`sail-python` root and map unambiguously to the exact upstream lock. Malformed or
ambiguous metadata fails closed; it never silently invokes the fallback.

When that section is absent, CI fetches the exact upstream release commit from
`artifacts/sail.lock.json`, checks its Cargo.lock byte-for-byte against the
already locked release Cargo.lock, and resolves the wheel's cdylib build with the
upstream `tool.maturin` manifest/features, defaults and release profile. The
pinned Cargo resolver emits a native target unit graph without compiling Sail.
Traversal excludes build scripts and proc macros and their host dependencies;
packages used in both runtime and build remain runtime. All selected identities,
including sources, must exist in the exact lock. The lock must stay unchanged.

This fallback is a source-derived inventory of the released wheel configuration,
not independently attested proof of binary composition. Upstream used a floating
stable toolchain; our resolver is pinned explicitly to 1.98.1 (the release MSRV)
for reproducibility. No toolchain or image build policy is changed. Resolution
errors fail the gate. The chosen method is recorded in every native summary.

## Pins and evidence

`artifacts/cargo-audit.lock.json` pins official prebuilt cargo-audit 0.23.0
archives by SHA-256 and size for both architectures, plus the RustSec DB Git
commit. CI verifies the executable version and checks out that exact DB commit;
cargo-audit runs with `--no-fetch --no-yanked --deny warnings --json`. The
RustSec check introduces no yanked-crate network lookup. Both the full lock and
shipped inventory are audited against the same snapshot and must agree on every
shipped finding. Audit errors, bad metadata or missing coverage fail closed.

Native `evidence/rustsec/` includes the raw full/shipped audits, generated
inventory, graph/resolution evidence when applicable, binary/lock/tool hashes,
DB/source commits, complete decisions and Markdown summary. The RustSec gate
runs even when preceding runtime or scanner gates fail, provided the image built.
Existing checks, job names, runners and permissions are preserved.

The existing lock-proposal workflow now also proposes a refreshed DB commit using
`scripts/update-rustsec.py`. It only uploads a diff. Refresh via a reviewed PR,
inspect DB changes, both native reports and the tracking issue before merging.
Update cargo-audit by reviewing official release asset size/digest metadata and
editing its lock in the same manner; never compile it or switch to floating DB
updates. No cache hides a stale DB.

Pinned artifact acquisition and scanner installation use at most three attempts
with 1s/2s backoff for connection failures, timeouts, HTTP 429 and 5xx. Other 4xx
and bad size/digest fail immediately; failed downloads leave no admitted file.
Mocked-network unit tests exercise retries, exhaustion and digest/size failure.

## Tracking and limits

One repository RustSec issue records upstream-only and no-patch advisories across both arches,
including build-only/unselected scope. When refreshing the DB or Sail release,
update that issue with changes, newly patched ranges and RustSec remediation or
replacement guidance. Issue #9 is reused after reviewing both native CI artifacts.
Issue maintenance is manual; no new issue-write permissions or
scheduled notification behavior is introduced.

RustSec covers the inventoried Rust crates, not vulnerabilities in vendored C,
Python or OS packages. The existing independent image scanners remain required.
No local image build, artifact acquisition, scanner run or architecture/runtime
test is used for validation: these run in the existing native Actions jobs.

To refresh the report, download one complete native CI run with `gh run download
RUN_ID --dir /tmp/sail-evidence`, then run
`python scripts/rustsec.py render --reports /tmp/sail-evidence`. This requires
exactly one amd64 and one arm64 summary, renders both sections and prints the
README badge to commit. Review the raw full/shipped audits, source/lock hashes,
inventory method and decisions in both artifacts; update issue #9 with any changes.
The report count is the union of fixable upstream advisory IDs across both arches.
The current report was generated from [CI run 51710434264](https://github.com/datopsis/sail-ubi/actions/runs/51710434264),
whose native RustSec collection succeeded; its gate correctly rejected the missing
initial committed report. Native inventory remains source-derived, not an
independently attested composition of the binary.
