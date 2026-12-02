# Changelog

## [2.0.0] - 2026-12-02

### Added
- `extract_document_status()` with 10 MB upload limit, 25-page PDF cap, encrypted/scanned PDF detection, and multi-column block sorting.
- Genuine 2-document smoothed TF-IDF cosine similarity in `engine/jd_matcher.py` with required vs preferred skill separation and `advisory_only` flag.
- Regression test suite (`tests/test_career_decoder.py`) and GitHub Actions CI (`.github/workflows/ci.yml`).

### Fixed
- Prevented awarding 100% skill coverage when zero JD requirements are detected (`no_requirements_detected: True`, `skill_coverage_pct: 0`).
