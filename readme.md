# Safe Internet Assistant — Multi-Layered Phishing Detection

**MAGMA Exporecerca Jove 2027 research submission** · Local browser-security prototype, version 0.9.3

[Download the current software and research materials (ZIP)](Safe_Internet_Assistant_0.9.3.zip) · [Türkçe](README.tr.md) · [Archived original repository](https://github.com/oguzhanbilir/guvenli_internet_asistani/tree/legacy-original)

## Research question
Can jointly analysing website domain names, content and screenshots detect phishing more reliably than analysing those modalities separately?

## Method
The current package uses histogram-based gradient boosting for domain and HTML structure, logistic regression for visible text, and pretrained MobileNetV2 screenshot features with a fitted visual classifier. The Phish360 research fusion uses fixed structural/text weights of 25:75 and domain/content–visual weights of 90:10 with a threshold of 0.475. The browser extension provides evidence and local risk assessment; visual analysis is advisory in the default mode, with separate experimental research settings. Missing inputs are explicitly reported.

## Research results
The saved Phish360 evaluation in the downloadable package uses the same 1,312 held-out records for all three models (712 phishing; 600 legitimate).

| Model | Accuracy | Recall | Specificity | F1 |
|---|---:|---:|---:|---:|
| Domain + content | 93.83% | 90.03% | 98.33% | 94.06% |
| Visual only | 88.03% | 92.98% | 82.17% | 89.40% |
| Three-layer fusion | 94.82% | 91.85% | 98.33% | 95.06% |

The package contains the aggregate experimental records, protocols and model-integrity manifest. The fusion produced 13 net additional correct classifications over domain + content (paired exact McNemar p = 0.00098).

### Additional result reported by the project team
The submitted MAGMA report describes a separate balanced 2,000-record test and reports 98.50% accuracy, 98.00% recall, 99.00% specificity and 98.49% F1. The corresponding independent test artefacts and model version have not been supplied with this repository update; these figures are team-reported, not independently reproduced or verified by the downloadable 0.9.3 package. They are not the result of the 1,312-record Phish360 experiment above.

On additional external datasets in the packaged evidence, three-layer fusion achieved 90.21% accuracy on 327 Zenodo records and domain + content achieved 62.23% on 3,352 PhreshPhish records. Input modalities and distributions differ, so these results should not be treated as interchangeable benchmarks.

## Run the current version
1. Download and extract the ZIP in a separate folder. Use Python 3.12 (64-bit on Windows).
2. Windows: run `Baslat.bat`; Linux/macOS: `sh baslat.sh`. First-time setup requires Internet access for dependencies.
3. Open the local service at `http://127.0.0.1:8000/`.
4. Load the package's `frontend_extension/` as an unpacked Chromium extension (Chrome, Brave or Edge) and refresh existing tabs.
5. The archive contains the complete updated source, fitted models, 49 passed unit/integration tests, and hashes for 22 model artefacts verified in the packaging environment. Live Windows/browser behaviour was not independently tested in this packaging check.

**Important:** The GitHub Pages interface is static; the current runtime requires the local Python service. The legacy source tree in this repository is preserved; use the ZIP for the 0.9.3 research implementation. No raw third-party datasets are redistributed.

## Attribution and limitations
The original project and historical TÜBİTAK work are maintained by Oğuzhan Bilir; the earlier implementation and commit history are available in the archive branch. AI tools assisted software work, experiments and documentation. This research prototype is not a guarantee that a website is safe. Generalisation, privacy-safe collection and evaluation under real-world distribution shifts remain limitations. Third-party licence notices are included in the package.
