# Upstream RustSec advisories

Owner decision: 2026-12-14. Our-fixable findings block; only crates from the
hash-verified, unmodified Sail release lock qualify as upstream-only.
No-patch findings remain report-only under the 2026-11-27 policy.
Counts exclude no-patch and build-only/unselected findings.

Tracking: [RustSec issue #9](https://github.com/datopsis/sail-ubi/issues/9).

Generated from both native CI artifacts. Each native gate compares its entire
section and the README badge against fresh audit results.

## amd64

Sail release commit: `ac4690078021cf2a5402dc5c7b38a886f1916c73`.
Cargo.lock SHA-256: `370aed50740f65150156dc463eae82998fa5a59e00f2e27cb53094f9963f1688`.
RustSec database: `95ffa3a6ea9f8b8b614bc6c85eff2937f9cc758b`.
Inventory: exact upstream release Cargo.lock plus release wheel build unit graph; source-derived, not binary attestation.
Upstream advisories: 22

| Advisory | Crate | Shipped | Patched | CVSS / aliases | Upstream tracking |
| --- | --- | --- | --- | --- | --- |
| [RUSTSEC-2026-0194](https://rustsec.org/advisories/RUSTSEC-2026-0194.html) | quick-xml | 0.39.4 | >=0.41.0 | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H; no aliases | https://github.com/tafia/quick-xml/issues/969 |
| [RUSTSEC-2026-0195](https://rustsec.org/advisories/RUSTSEC-2026-0195.html) | quick-xml | 0.39.4 | >=0.41.0 | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H; no aliases | https://github.com/tafia/quick-xml/issues/970 |
| [RUSTSEC-2026-0274](https://rustsec.org/advisories/RUSTSEC-2026-0274.html) | rtrb | 0.3.4 | >=0.4.0, ^0.3.5 | not assigned; no aliases | https://github.com/mgeier/rtrb/issues/185 |
| [RUSTSEC-2026-0385](https://rustsec.org/advisories/RUSTSEC-2026-0385.html) | ctutils | 0.4.2 | >=0.4.4 | not assigned; no aliases | https://github.com/RustCrypto/utils/pull/1569 |
| [RUSTSEC-2026-0391](https://rustsec.org/advisories/RUSTSEC-2026-0391.html) | zstd | 0.13.3 | >=0.14.3, ^0.13.4 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/74ace2dcdca62a2ce0f034895d6079458311e003 |
| [RUSTSEC-2026-0395](https://rustsec.org/advisories/RUSTSEC-2026-0395.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/53a8a290d8cfb52ff5b29fb6e04a40b5a174cc65 |
| [RUSTSEC-2026-0396](https://rustsec.org/advisories/RUSTSEC-2026-0396.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/a9626069d6f2e90b782b8f627f57a361cfe8ef85 |
| [RUSTSEC-2026-0397](https://rustsec.org/advisories/RUSTSEC-2026-0397.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/5827de2459b8ac430e87e860f00c7f3c13023833 |
| [RUSTSEC-2026-0398](https://rustsec.org/advisories/RUSTSEC-2026-0398.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/80506be743fae2ed0c2fe8b21c374c6a2eab0be7 |
| [RUSTSEC-2026-0399](https://rustsec.org/advisories/RUSTSEC-2026-0399.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/e00e7928e3e98953fc43418af6d73f6aae2378fb |
| [RUSTSEC-2026-0400](https://rustsec.org/advisories/RUSTSEC-2026-0400.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/d34502a0ed07f80ab2aa4c65059578e0466f2467 |
| [RUSTSEC-2026-0401](https://rustsec.org/advisories/RUSTSEC-2026-0401.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/781ea454191dbf178d09c1daf6fc896d15fbaa2f |
| [RUSTSEC-2026-0402](https://rustsec.org/advisories/RUSTSEC-2026-0402.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/682b8b2967cf4aba5cfe2d940d1e381a3e23211a |
| [RUSTSEC-2026-0403](https://rustsec.org/advisories/RUSTSEC-2026-0403.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/006e1d1ad1eeaf6b5d4c28329e70217adabcec43 |
| [RUSTSEC-2026-0404](https://rustsec.org/advisories/RUSTSEC-2026-0404.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/cee6529b553ec600a8e152aaca15a91598820ecf |
| [RUSTSEC-2026-0405](https://rustsec.org/advisories/RUSTSEC-2026-0405.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/20d397c0d68d8b4300c5493875ebfa10e355fcdd |
| [RUSTSEC-2026-0406](https://rustsec.org/advisories/RUSTSEC-2026-0406.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/e224018a2389915d68ed17f30109bebad36e9734 |
| [RUSTSEC-2026-0442](https://rustsec.org/advisories/RUSTSEC-2026-0442.html) | arrow-data | 59.2.0 | >=57.3.2, <58.0.0, >=58.4.1, <59.0.0, >=59.3.2, <60.0.0, >=60.1.0 | not assigned; CVE-2026-111959, GHSA-gqmm-qrjq-4c7h | https://github.com/apache/arrow-rs/issues/11587 |
| [RUSTSEC-2026-0486](https://rustsec.org/advisories/RUSTSEC-2026-0486.html) | rustix | 1.1.4 | >=1.1.6 | not assigned; GHSA-jh2m-fhpj-3vr7 | https://github.com/bytecodealliance/rustix/commit/8e6aaa6713d2bb64b1fdd8c472e3a32a10a76d70 |
| [RUSTSEC-2026-0592](https://rustsec.org/advisories/RUSTSEC-2026-0592.html) | url | 2.5.8 | >=2.5.9 | not assigned; GHSA-hrj5-67jp-wqp9 | https://github.com/servo/rust-url/pull/1186 |
| [RUSTSEC-2026-0595](https://rustsec.org/advisories/RUSTSEC-2026-0595.html) | parquet | 59.2.0 | >=57.3.3, <58.0.0, >=58.4.2, <59.0.0, >=59.3.3, <60.0.0, >=60.2.0 | not assigned; CVE-2026-125651, GHSA-8m2j-rv5j-c94f | https://github.com/apache/arrow-rs/pull/12165 |
| [RUSTSEC-2026-0600](https://rustsec.org/advisories/RUSTSEC-2026-0600.html) | kube-client | 4.2.0 | >=4.2.1, <5.0.0, >=5.2.0 | CVSS:3.1/AV:A/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N; GHSA-hm5x-4x3m-4w8m | https://github.com/kube-rs/kube/commit/bc27fdc58380d8ba78347145999193e00fe1b030 |

## arm64

Sail release commit: `ac4690078021cf2a5402dc5c7b38a886f1916c73`.
Cargo.lock SHA-256: `370aed50740f65150156dc463eae82998fa5a59e00f2e27cb53094f9963f1688`.
RustSec database: `95ffa3a6ea9f8b8b614bc6c85eff2937f9cc758b`.
Inventory: exact upstream release Cargo.lock plus release wheel build unit graph; source-derived, not binary attestation.
Upstream advisories: 22

| Advisory | Crate | Shipped | Patched | CVSS / aliases | Upstream tracking |
| --- | --- | --- | --- | --- | --- |
| [RUSTSEC-2026-0194](https://rustsec.org/advisories/RUSTSEC-2026-0194.html) | quick-xml | 0.39.4 | >=0.41.0 | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H; no aliases | https://github.com/tafia/quick-xml/issues/969 |
| [RUSTSEC-2026-0195](https://rustsec.org/advisories/RUSTSEC-2026-0195.html) | quick-xml | 0.39.4 | >=0.41.0 | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H; no aliases | https://github.com/tafia/quick-xml/issues/970 |
| [RUSTSEC-2026-0274](https://rustsec.org/advisories/RUSTSEC-2026-0274.html) | rtrb | 0.3.4 | >=0.4.0, ^0.3.5 | not assigned; no aliases | https://github.com/mgeier/rtrb/issues/185 |
| [RUSTSEC-2026-0385](https://rustsec.org/advisories/RUSTSEC-2026-0385.html) | ctutils | 0.4.2 | >=0.4.4 | not assigned; no aliases | https://github.com/RustCrypto/utils/pull/1569 |
| [RUSTSEC-2026-0391](https://rustsec.org/advisories/RUSTSEC-2026-0391.html) | zstd | 0.13.3 | >=0.14.3, ^0.13.4 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/74ace2dcdca62a2ce0f034895d6079458311e003 |
| [RUSTSEC-2026-0395](https://rustsec.org/advisories/RUSTSEC-2026-0395.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/53a8a290d8cfb52ff5b29fb6e04a40b5a174cc65 |
| [RUSTSEC-2026-0396](https://rustsec.org/advisories/RUSTSEC-2026-0396.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/a9626069d6f2e90b782b8f627f57a361cfe8ef85 |
| [RUSTSEC-2026-0397](https://rustsec.org/advisories/RUSTSEC-2026-0397.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/5827de2459b8ac430e87e860f00c7f3c13023833 |
| [RUSTSEC-2026-0398](https://rustsec.org/advisories/RUSTSEC-2026-0398.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/80506be743fae2ed0c2fe8b21c374c6a2eab0be7 |
| [RUSTSEC-2026-0399](https://rustsec.org/advisories/RUSTSEC-2026-0399.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/e00e7928e3e98953fc43418af6d73f6aae2378fb |
| [RUSTSEC-2026-0400](https://rustsec.org/advisories/RUSTSEC-2026-0400.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/d34502a0ed07f80ab2aa4c65059578e0466f2467 |
| [RUSTSEC-2026-0401](https://rustsec.org/advisories/RUSTSEC-2026-0401.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/781ea454191dbf178d09c1daf6fc896d15fbaa2f |
| [RUSTSEC-2026-0402](https://rustsec.org/advisories/RUSTSEC-2026-0402.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/682b8b2967cf4aba5cfe2d940d1e381a3e23211a |
| [RUSTSEC-2026-0403](https://rustsec.org/advisories/RUSTSEC-2026-0403.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/006e1d1ad1eeaf6b5d4c28329e70217adabcec43 |
| [RUSTSEC-2026-0404](https://rustsec.org/advisories/RUSTSEC-2026-0404.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/cee6529b553ec600a8e152aaca15a91598820ecf |
| [RUSTSEC-2026-0405](https://rustsec.org/advisories/RUSTSEC-2026-0405.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/20d397c0d68d8b4300c5493875ebfa10e355fcdd |
| [RUSTSEC-2026-0406](https://rustsec.org/advisories/RUSTSEC-2026-0406.html) | zstd-safe | 7.2.4 | >=8.2.0, ^7.4.0 | not assigned; no aliases | https://github.com/gyscos/zstd-rs/commit/e224018a2389915d68ed17f30109bebad36e9734 |
| [RUSTSEC-2026-0442](https://rustsec.org/advisories/RUSTSEC-2026-0442.html) | arrow-data | 59.2.0 | >=57.3.2, <58.0.0, >=58.4.1, <59.0.0, >=59.3.2, <60.0.0, >=60.1.0 | not assigned; CVE-2026-111959, GHSA-gqmm-qrjq-4c7h | https://github.com/apache/arrow-rs/issues/11587 |
| [RUSTSEC-2026-0486](https://rustsec.org/advisories/RUSTSEC-2026-0486.html) | rustix | 1.1.4 | >=1.1.6 | not assigned; GHSA-jh2m-fhpj-3vr7 | https://github.com/bytecodealliance/rustix/commit/8e6aaa6713d2bb64b1fdd8c472e3a32a10a76d70 |
| [RUSTSEC-2026-0592](https://rustsec.org/advisories/RUSTSEC-2026-0592.html) | url | 2.5.8 | >=2.5.9 | not assigned; GHSA-hrj5-67jp-wqp9 | https://github.com/servo/rust-url/pull/1186 |
| [RUSTSEC-2026-0595](https://rustsec.org/advisories/RUSTSEC-2026-0595.html) | parquet | 59.2.0 | >=57.3.3, <58.0.0, >=58.4.2, <59.0.0, >=59.3.3, <60.0.0, >=60.2.0 | not assigned; CVE-2026-125651, GHSA-8m2j-rv5j-c94f | https://github.com/apache/arrow-rs/pull/12165 |
| [RUSTSEC-2026-0600](https://rustsec.org/advisories/RUSTSEC-2026-0600.html) | kube-client | 4.2.0 | >=4.2.1, <5.0.0, >=5.2.0 | CVSS:3.1/AV:A/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N; GHSA-hm5x-4x3m-4w8m | https://github.com/kube-rs/kube/commit/bc27fdc58380d8ba78347145999193e00fe1b030 |
