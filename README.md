# Temporal Validity Contracts for Continuous Security Telemetry

**Public Reproducibility Code, Benchmark Data, and Publication Figure Artifact (`v1.0.0`)**

Reproducibility scripts, CISA KEV longitudinal benchmark data with paired bootstrap & sensitivity sweeps, and vector figure generators for two-layer temporal validity contracts.

## Quick CPU Start (scikit-learn / NumPy / SciPy — No PyTorch Required)

Verify the archived CISA KEV longitudinal records (`1,815` CVEs × 3 policies), recompute paired Wilcoxon signed-rank contrasts, run 5-fold cross-validated `scikit-learn` SLA breach predictors (`LogisticRegression`, `MLPClassifier`, `Ridge`), and generate summary figures in `outputs_cpu/` on any standard CPU:

```bash
pip install -r requirements_cpu.txt
python run_sklearn_repro.py
```

## Repository Structure

- `experiments/` — Executable simulation, statistical analysis, and verification scripts along with exact CSV/JSON result tables.
- `reproducibility/` — Archived baseline verification scripts and preserved benchmark data records (when applicable).
- `figures_studio/` — Standalone LaTeX/TikZ (`.tikz.tex`) and Python/Matplotlib (`script.py`, `q1_figure_kit.py`) figure generators with traceable `plot_data.csv`, `provenance.json`, PDF, SVG, and 600 DPI PNG outputs.
- `requirements.txt` — Python dependencies required to execute reproducibility and plotting scripts.
- `SHA256SUMS.txt` — Cryptographic integrity manifest for all archived files.
- `CITATION.cff` & `.zenodo.json` — Structured citation and Zenodo archival metadata.

## License & Scope

Released under the [MIT License](LICENSE). This repository contains strictly the standalone academic code, benchmark data, and figure-generation pipelines required to reproduce the published manuscript results.
