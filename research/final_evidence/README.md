# MAGMA 2027 — Experimental evidence index

These aggregate JSON records are preserved from the 17 December 2026 research package and correspond to the final submission. No reported performance value has been manufactured or adjusted for this publication. The files include additional historical/comparator results; the exact entries cited in the report are listed below.

| Evidence | JSON result key | Records | Accuracy | Sensitivity | Specificity | F1 |
|---|---|---:|---:|---:|---:|---:|
| [Phish360 — domain + content](phish360/test_metrics.json) | `results.new_DH` | 1,312 | 93.83% | 90.03% | 98.33% | 94.06% |
| [Phish360 — visual only](phish360/test_metrics.json) | `results.new_visual` | 1,312 | 88.03% | 92.98% | 82.17% | 89.40% |
| [Phish360 — three-layer fusion](phish360/test_metrics.json) | `results.new_three` | 1,312 | 94.82% | 91.85% | 98.33% | 95.06% |
| [Zenodo — three-layer fusion](brand_transfer/external_metrics.json) | `results.Phish360_three` | 327 | 90.21% | 85.19% | 91.21% | 74.19% |
| [PhreshPhish — domain + content](brand_transfer/phresh_metrics.json) | `results.Phish360_DH` | 3,352 | 62.23% | 41.60% | 88.05% | 55.04% |

Phish360 matched test: 712 phishing and 600 legitimate; fusion TP 654, TN 590, FP 10, FN 58. The paired comparison (`paired.new_DH`) records 14 gains, 1 loss and exact McNemar p = 0.0009765625. External tests use different input modalities and distributions and must not be pooled with the matched Phish360 comparison.

## Reproducibility boundary

These are aggregate experiment records, not fresh inference replays or full independent replications. The [0.9.3 software archive](../../Safe_Internet_Assistant_0.9.3.zip) includes the frozen model artefacts, evaluation code and protocols. Access to the original datasets, authentic per-record predictions, sample/exclusion manifests and split identities is required to independently repeat the exact experiments. See the [validation guide](../../INDEPENDENT_VALIDATION.md). No active phishing URLs, raw HTML/screenshots, private browsing content or dataset passwords are published here. The research three-layer decision and the default deployment policy are distinct; the predetermined release gate was not passed. Results are not a guarantee of protection.
