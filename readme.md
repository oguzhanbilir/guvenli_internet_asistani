# Safe Internet Assistant
### Multi-Layered Phishing Detection

**MAGMA Exporecerca Jove 2027 · Technology research project**  
Local browser-security research prototype · Version 0.9.3

[Download the software, trained models and research materials](Safe_Internet_Assistant_0.9.3.zip) · [Türkçe](README.tr.md) · [Independent validation guide](INDEPENDENT_VALIDATION.md) · [Archived implementation](https://github.com/oguzhanbilir/guvenli_internet_asistani/tree/legacy-original)

## 1. Research question

A phishing page can imitate the appearance and language of a legitimate website while operating on an unrelated domain. Domain signals alone cannot see the imitation; images alone cannot establish a site's legitimacy. Our research investigates whether combining structural, textual and visual evidence improves phishing detection compared with individual modalities.

**Hypothesis:** A multi-layered machine-learning model that jointly evaluates structural, textual and visual website characteristics achieves stronger phishing classification performance than models that evaluate these characteristics separately.

## 2. Architecture

```mermaid
flowchart TD
  A["Website evidence collected through browser"]
  A --> B["Domain & HTML structure"]
  A --> C["Visible text"]
  A --> D["Screenshot"]
  B --> E["Histogram-based gradient boosting"]
  C --> F["Logistic regression"]
  D --> G["MobileNetV2 features + logistic regression"]
  E --> H["Structural/text fusion · 25:75"]
  F --> H
  H --> I["Three-layer research fusion · 90:10"]
  G --> I
  I --> J["Risk score and supporting evidence"]
```

| Layer | Input | Model |
|---|---|---|
| Technical/structural | Domain-name patterns and HTML structure | Histogram-based gradient boosting |
| Textual | Visible page text | Logistic regression |
| Visual | Website screenshot, 224 × 224 pixels | Pretrained MobileNetV2 feature extraction (1,280 features) + logistic regression |

The Phish360 experimental fusion uses fixed structural/text weights of 25:75 and domain/content–visual weights of 90:10, with a frozen decision threshold of 0.475. The research model and default protection mode are distinguished: visual analysis is advisory in the default mode and participates in the specified experimental fusion. The interface explicitly reports missing analysis layers instead of presenting incomplete analysis as a guaranteed verdict.

## 3. Experimental design

- **Dataset:** Phish360 contains 10,748 labelled records consisting of URLs, HTML and screenshots. After exclusions for known domains, duplicate/near-duplicate material and invalid inputs, the experimental split contains 3,931 training, 963 development and 1,312 test records.
- **Leakage controls:** registered-domain grouping and exact/near-duplicate checks; weights and threshold selected on development data and frozen before held-out evaluation.
- **Ablation design:** domain + content, visual-only and three-layer fusion compared on the same test records.
- **Evaluation:** accuracy, recall, specificity and F1; paired exact McNemar test and Wilson confidence intervals.

## 4. Results

### Internal Phish360 evaluation — preserved experimental evidence

| Model | Accuracy | Recall | Specificity | F1 |
|---|---:|---:|---:|---:|
| Domain + content | 93.83% | 90.03% | 98.33% | 94.06% |
| Visual only | 88.03% | 92.98% | 82.17% | 89.40% |
| **Three-layer fusion** | **94.82%** | **91.85%** | **98.33%** | **95.06%** |

On 1,312 held-out records (712 phishing, 600 legitimate), the fusion correctly classified 654 phishing and 590 legitimate examples. Adding vision reduced false negatives from 71 to 58 (18.3% reduction), while false positives remained at 10. There were 14 cases where fusion alone was correct and one where the two-layer model alone was correct. Exact paired McNemar p = 0.00098; 95% Wilson accuracy interval: 93.48–95.89%.

### Additional independent evaluation — results reported by the project team

The MAGMA submission reports a separate balanced evaluation of 2,000 records (1,000 phishing and 1,000 legitimate):

| Accuracy | Recall | Specificity | F1 |
|---:|---:|---:|---:|
| **98.50%** | **98.00%** | **99.00%** | **98.49%** |

The reported confusion matrix implies 980 true positives, 990 true negatives, 20 false negatives and 10 false positives. These values are retained as team-reported results; the corresponding prediction records, frozen model and dataset/split manifest have not yet been supplied to this repository. The downloadable 0.9.3 evidence is not a reproduction of that separate experiment. See the [independent validation guide](INDEPENDENT_VALIDATION.md) for the evidence needed to reproduce it.

### External datasets

| Dataset / model | Records | Accuracy | Recall | Specificity | F1 |
|---|---:|---:|---:|---:|---:|
| Zenodo / three-layer fusion | 327 | 90.21% | 85.19% | 91.21% | 74.19% |
| PhreshPhish / domain + content | 3,352 | 62.23% | 41.60% | 88.05% | 55.04% |

External evaluation uses distinct data distributions and input modalities. The evidence demonstrates an incremental contribution from visual features in the matched experiment, while the external benchmarks identify generalisation as an important research limitation.

## 5. Software implementation

The browser extension and FastAPI service provide local website-risk analysis. The extension requests page evidence under its permission and privacy controls and displays risk signals, analysis-layer status and incomplete evidence. The local service does not fetch arbitrary target pages itself. The Gmail open-message feature is a separate rule-based check, not the three-layer phishing classifier.

### Install and run

1. [Download the current source package](Safe_Internet_Assistant_0.9.3.zip) and extract it into a new folder.
2. Install Python 3.12 (64-bit on Windows). Start with `Baslat.bat` on Windows or `sh baslat.sh` on Linux/macOS. The initial dependency installation requires Internet access.
3. Open the local service at `http://127.0.0.1:8000/`.
4. In Chrome, Edge or Brave, enable developer mode on the browser's extensions page. Load the extracted `frontend_extension/` folder as an unpacked extension. Refresh already-open tabs.
5. Keep the local backend running while using the extension.

The browser extension requires the local Python service; the existing GitHub Pages site is not the current inference backend. The updated implementation is supplied as an archive while the original source tree remains preserved. Do not mix files from the old tree with the archive.

### Package contents

| Directory / file | Purpose |
|---|---|
| `backend/` | API, feature processing, decision models and model-integrity manifest |
| `backend/models/` | Fitted classifiers, MobileNetV2 ONNX and third-party model notices |
| `frontend_extension/` | Chromium Manifest V3 extension |
| `research/` | Training/evaluation scripts, protocols and aggregate evidence |
| `tests/` | Runtime and research tests |
| `Baslat.bat`, `baslat.sh` | Local start-up scripts |

### Validation and reproducibility

- Packaging validation: **49/49** unit and integration tests passed; SHA-256 values matched for **22/22** manifest entries. This check did not retrain models or test a live Windows browser session.
- Research outputs are included in `research/final_evidence/`: the Phish360 metrics, cross-source metrics and model hash manifest. The reproduction procedure is `research/REPRODUCE_PHISH360.md`.
- [Independent result audit tool](verify_independent.py) recomputes metrics from genuine prediction records, checks sample IDs and domain-group overlap, and hashes the supplied evaluation inputs. It does not train a model, manufacture results or establish that predictions were generated by the supplied model.

## 6. Limitations, attribution and responsible use

This is a research prototype, not a security guarantee. Inputs may be unavailable or inappropriate to capture; a risk score must not be treated as proof of safety. Generalisation under distribution shifts and full live-browser performance require further evidence. Raw third-party data are not redistributed; use the original dataset access and licence terms.

Repository maintainer: Oğuzhan Bilir. Previous source and contributor history remain available in the [archive branch](https://github.com/oguzhanbilir/guvenli_internet_asistani/tree/legacy-original). AI-assisted software development, experimentation and documentation are acknowledged; specific authorship and contributions should follow actual records. See `LICENSE` and the model notices inside the software package.

## Selected references

- Almakhamreh & Bozkir. CrossPhire: Benefiting Multimodality for Robust Phishing Web Page Identification. [DOI: 10.3390/app16020751](https://doi.org/10.3390/app16020751).
- Sandler et al. MobileNetV2: Inverted Residuals and Linear Bottlenecks. [DOI: 10.1109/CVPR.2018.00474](https://doi.org/10.1109/CVPR.2018.00474).
- Lin et al. Phishpedia: A Hybrid Deep Learning Based Approach to Visually Identify Phishing Webpages. [USENIX Security 2021](https://www.usenix.org/conference/usenixsecurity21/presentation/lin).
- Dalton et al. PhreshPhish. [arXiv:2507.10854](https://arxiv.org/abs/2507.10854).
- Putra. Phishing Website Dataset. [Zenodo](https://doi.org/10.5281/zenodo.8041387).
