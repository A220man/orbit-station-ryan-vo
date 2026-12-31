# Changelog

## 1.16.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.15.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.14.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

### Added
- New BenchmarkHistory component in the React dashboard displaying past benchmark simulations in a sortable, filterable table.
- Color-coded backend badges (MPS, CUDA, Vulkan, CPU) with replication warnings for DataLoader multiprocessing memory issues.
- Configurable result limit (10/20/50/100) and manual refresh capability.
- Export to JSON and CSV via existing `/api/benchmarks/export` endpoints.
- `fetchBenchmarkHistory()` function in frontend API client consuming `/api/benchmarks/history` backend endpoint.
- All 33 backend tests and 3 frontend tests continue to pass.

## 1.4.0 — work-in-progress checkpoint

### Added
- New `/api/coverage` endpoint returning aggregate operator coverage across all backends (MPS, Vulkan, CPU, CUDA).
- Frontend "Compare All Backends" view in CoverageMatrix with side-by-side table, visual progress bars, and color-coded coverage rates.
- `calculate_all_backends_coverage()` service function in operator_catalog.

### Changed
- Enhanced CoverageMatrix component with toggle between detailed single-backend and comparison views.

Partial code published for continued development. Known issues: STATUS.md.

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.0 - 2026-10-21

### Added
- Comprehensive export endpoints for operators, benchmarks, and workload plans (JSON/CSV).
- End-to-end integration test covering full operator→plan→benchmark→advisory workflow.
- LLM advisory provider tests for OpenAI-compatible, Anthropic, and Gemini with mocked responses.
- Provider error handling test for graceful fallback on LLM service failures.
- Updated version references to 1.1.0 across backend, frontend, and documentation.

### Changed
- Backend test count increased from 17 to 31 tests.
- Portfolio summary updated to reflect implemented capabilities.

## 1.0.0 - 2026-10-12

### Added
- Initial release of Orbit Station: dynamic neural network execution backend evaluation and operator coverage platform.
- Deterministic operator coverage analysis engine supporting MPS, Vulkan, CPU, and CUDA execution targets.
- Benchmark telemetry simulation and profiling suite for latency, throughput, and memory scaling.
- Workload plan evaluation and fallback execution graph resolution.
- OIDC/Keycloak authentication with role-based access control (viewer, operator, admin) and local demo mode.
- Multi-provider LLM advisory adapter support (OpenAI-compatible, Anthropic, Gemini, Ollama) with strict offline fallbacks.
- React + TypeScript dashboard with interactive operator matrix, benchmark runner, and report export.
- Complete Docker and Docker Compose environment with health checks and Keycloak SSO configuration.


The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 1.13.1 — work-in-progress checkpoint

### Added
- `aten::relu` operator to DEFAULT_OPERATORS list in `backend/app/services/operator_catalog.py` with supported status on MPS, Vulkan, CPU, and CUDA backends.

### Fixed
- None

## 1.14.1 — work-in-progress checkpoint

### Added
- New test `test_coverage_rate_with_fallback_mix` in `backend/tests/test_engine.py`
  verifying the weighted coverage rate formula with fallback operators.
- Coverage rate calculation now properly handles operators with "fallback" status,
  weighted at half value per the formula: (supported + 0.5 * fallback) / total * 100.

### Fixed
- None

## 1.14.1 — work-in-progress checkpoint

### Added
- New test `test_coverage_rate_with_fallback_mix` in `backend/tests/test_engine.py`
  verifying the weighted coverage rate formula with fallback operators.
- Coverage rate calculation properly handles operators with "fallback" status,
  weighted at half value per the formula: (supported + 0.5 * fallback) / total * 100.

### Fixed
- None
