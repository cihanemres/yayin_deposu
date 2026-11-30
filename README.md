# Who Gets Flagged? Six Commercial AI Detectors on Turkish and English Academic Abstracts

> Türkçe sürüm: [README.tr.md](README.tr.md)

This repository contains the **measurement pipeline, raw data, and statistical
analysis scripts** for the study "Who Gets Flagged? Language-Dependent False
Positives and Paraphrase Robustness of Six Commercial AI Detectors on Turkish
and English Academic Abstracts". Every number reported in the manuscript can be
reproduced by running the scripts here on the raw data.

> **Manuscript version:** tag `v1.1-paper`. To reproduce the reported values,
> use this tag rather than the `main` branch.

## Study overview

Six commercial AI detectors (GPTZero, ZeroGPT, Copyleaks, Sapling,
Originality.ai, Pangram) were tested through their official APIs on a balanced
corpus of 300 academic abstracts, using a single measurement protocol.

| Group | True label | n | Content |
|---|---|---|---|
| G1 | Human | 100 (50 TUR + 50 ENG) | Open-access journal abstracts published 2018–2021, DOI-verified |
| G2 | AI | 100 (50 TUR + 50 ENG) | Abstracts generated from G1 titles with a fixed prompt |
| G3 | AI | 100 (50 TUR + 50 ENG) | G2 texts humanized within a ±10% length band |

The analysis uses signal detection theory: sensitivity ($d'$) and the decision
criterion ($c$) are estimated separately.

## Repository structure

```
run.py                     Measurement driver (--olc / --yaz / --dogrula / --kalibrasyon)
ilerleme.py                Live progress panel
metrikler.py               Basic metrics report
yzdetect/                  Pipeline package
  corpus.py                Corpus loader
  detectors.py             Adapter layer for the six tools
  runner.py                Orchestrator (rate limiting, exponential backoff)
  writer.py                JSONL + Excel result writer
  config.py                Configuration (keys are read from .env)
test_detectors.py          Adapter contract tests

analiz_yontem.py           Chi-square/Fisher, McNemar, Cochran Q
analiz_sdt.py              d', c, c', beta, AUC + threshold sensitivity analysis
analiz_uzunluk.py          Cohen's dz, TOST equivalence, within-band replication
analiz_uretici_model.py    Breakdown by generator model (Claude/Gemini)
analiz_alt_kume.py         Robustness check: Turkish education-journal subset

veri/                      Data
  HAM_OLCUMLER.csv         1,624 measurements (text × tool), flat table
  ham_api_yanitlari.jsonl  Raw API responses (fields containing input text removed)
  G2_G3_METINLER.csv       Full texts of G2 and G3 (200 texts)
  G1_KAYNAKCA_DOI.csv      The 100 G1 records: journal, title, DOI (no abstract text)

sonuclar/                  Analysis outputs (JSON summaries + console reports)
ekler/                     Appendix A (generation prompts), Appendix B (humanization
                           protocol), Appendix B-1 (full text of the `humanizer` skill)
```

File, folder, and variable names are in Turkish (the project's working
language): *veri* = data, *sonuclar* = results, *ekler* = appendices,
*analiz* = analysis. The appendix files in `ekler/` are also written in
Turkish.

## Why are the G1 texts not included?

Copyright in the G1 abstracts belongs to the source journals, so the texts are
not reproduced. Instead, all 100 records can be traced by DOI through
`veri/G1_KAYNAKCA_DOI.csv` (100/100 DOIs, 38 journals).

This does **not** limit reproducibility of the analyses. The normalized score of
every (text, tool) measurement and the text-free fields of the raw API responses
are in this repository, so all statistical analyses can be repeated without
access to the texts. The texts are needed only by a researcher who wants to run
*new measurements*, for example to add another detector.

## Data

`veri/ham_api_yanitlari.jsonl` holds the raw API responses with all fields that
contain input text removed. The primary source for analysis is
`veri/HAM_OLCUMLER.csv`. Where a text–tool pair has several records, the last
error-free record is used. Twenty-seven Copyleaks measurements were logged by
hand before the automated protocol began and have no JSONL counterpart (their
origin is marked 'Excel(tarihsiz)', i.e. "Excel, undated", in the CSV). For
English texts, Originality.ai was requested with aiModelVersion=1 and returned
5 in its response.

## Appendices

| File | Content |
|---|---|
| `ekler/EK_A_URETIM_ISTEMLERI.md` | G2 generation prompts |
| `ekler/EK_B_INSANLASTIRMA_YONERGESI.md` | G3 humanization protocol |
| `ekler/EK_B1_HUMANIZER_SKILL.md` | Full text of the `humanizer` skill (v2.8.2) |
| `ekler/EK_C_SDT_TABLOSU.md` | d′, c, c′, β, AUC (tool × language) |
| `ekler/EK_D_ESIK_DUYARLILIK.md` | FPR and TPR at nine thresholds |
| `ekler/EK_E_UZUNLUK_KONTROLU.md` | TOST, within-band McNemar, Spearman, Mann–Whitney |
| `ekler/EK_F_URETICI_MODEL.md` | Breakdown by generator model (Claude/Gemini) |

## Reproducing the analyses

```bash
pip install -r requirements.txt

python analiz_yontem.py          # chi-square/Fisher, McNemar, Cochran Q
python analiz_sdt.py             # d', c, AUC, threshold sensitivity
python analiz_uzunluk.py         # TOST, within-band replication, covariate checks
python analiz_uretici_model.py   # generator-model breakdown
python analiz_alt_kume.py        # education-journal subset (Online Resource 1, Table S6)
```

The scripts read the raw files in `veri/` and regenerate the JSON and text
outputs in `sonuclar/`. No API keys are needed, because no new measurements are
made.

## Running new measurements (optional)

API keys are required to add a detector or refresh the measurements:

```bash
cp .env.example .env      # fill in the keys
python run.py --dogrula   # check that keys are defined
python run.py --kalibrasyon --arac <TOOL>   # check score direction and scale
python run.py --olc --arac <TOOL> --grup G3_Insanlastirilmis
```

The `.env` file is **not** included in the repository and must never be
committed.

**Note:** Commercial detectors change their models and thresholds over time.
New measurements may not match the 2026 values in this repository. To check the
reported findings, use `veri/HAM_OLCUMLER.csv` for scores and
`veri/ham_api_yanitlari.jsonl` for response structure and model versions.

## License

- **Code:** MIT License (`LICENSE`)
- **Data and documentation:** CC BY 4.0 (`LICENSE-data`)

Bibliographic details in the G1 reference list belong to the respective
publishers.

## Citation

Citation details and the DOI will be added after publication.

## Related repository

The humanization protocol (`bote-academic`) is maintained in a separate
repository: https://github.com/cihanemres/bote-academic. Because that repository
may change independently of this study, the binding text for this study is the
frozen version 5 in `ekler/`.

The `humanizer` skill, a component of the protocol, belongs to a third party
(https://github.com/blader/humanizer, MIT). `ekler/EK_B1_HUMANIZER_SKILL.md` is
an exact copy of the version current at generation time (v2.8.2, commit
`1b48564`), reproduced under the MIT license with attribution to its author.
