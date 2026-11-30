# Evidence Pipeline Scaling Plan

**Status:** Performance design; no parallel implementation approved or benchmarked  
**Updated:** 2026-11-30  
**Target environment:** Windows 11, Python 3.13, 8 GB RAM class laptop  
**Related:** `LITERATURE_PIPELINE.md`, `ARCHITECTURE.md`, `TOKEN_EFFICIENCY_POLICY.md`

## 1. Objective

Improve bulk PDF processing throughput by using CPU cores efficiently while keeping the desktop responsive, avoiding memory pressure, and preserving deterministic, resumable outputs.

The objective is not to maximize CPU utilization at any cost. The objective is the best repeatable throughput that does not cause swapping, memory exhaustion, data corruption, or loss of interactive usability.

## 2. Verified current baseline

- The project currently has profiling, text extraction, and metadata-candidate scripts.
- The operational guide describes one PDF at a time as the default.
- The current `pyproject.toml` dependencies are `httpx`, `pymupdf`, `pypdf`, and `rapidfuzz`.
- No `psutil`, job scheduler, or parallel processing package is currently declared.
- The thesis CLI uses SQLite and the standard library.
- User-reported corpus validation recorded 38 documents and 652 imported pages; that is the current measured project baseline, not a universal workload benchmark.

## 3. PyMuPDF concurrency constraint

PyMuPDF explicitly does **not** support multithreaded use; its documentation warns that threading can cause incorrect behavior or crashes. The documented parallel approach is multiprocessing, where each worker opens its own PDF document handle. Do not share a `pymupdf.Document` object between workers.

Reference: https://pymupdf.readthedocs.io/en/latest/recipes-multiprocessing.html

This constraint applies to PyMuPDF operations. It does not mean every stage of the pipeline must use a process pool.

## 4. Workload routing

| Workload | Candidate execution model | Reason |
|---|---|---|
| PyMuPDF PDF parsing and page text extraction | Bounded process pool | CPU work; each process owns its PDF handle |
| Lightweight metadata parsing / JSON / CSV transforms | Profile first; sequential or bounded processes | Avoid process overhead for tiny tasks |
| Network metadata lookup (only if later approved) | Bounded thread pool / async I/O | Mostly I/O wait; independent of PyMuPDF's thread restriction |
| Hashing many files | Benchmark sequential vs bounded threads/processes | Often I/O-limited; storage throughput may dominate |
| SQLite writes | One coordinating writer | Avoid lock contention and interleaved transactions |
| OCR | Separate, tightly bounded queue | High memory/CPU cost; do not run blanket parallel OCR |

Do not parallelize pages inside one PDF by default. Start with independent documents as tasks; page-range parallelism is a later benchmark option for unusually large files.

## 5. Proposed scheduler

A future scheduler should:

1. Inventory source PDFs and compute/confirm SHA-256 before work starts.
2. Compare input hashes and processing version with the latest successful manifest.
3. Queue only new, changed, missing-output, or deliberately reprocessed documents.
4. Estimate worker count from both available CPU and memory budget.
5. Keep a bounded number of tasks in flight; never enqueue the entire corpus' large payloads in RAM.
6. Have each worker open its own file and write one temporary per-document output.
7. Return compact metadata, not full page text, to the coordinator.
8. Validate output completeness and atomically promote the temporary file.
9. Let the coordinator update manifests and SQLite in bounded transactions.
10. Record failures per document and continue unrelated tasks.
11. Persist a checkpoint so interrupted runs can resume without repeating successful inputs.

A suitable initial architecture is `ProcessPoolExecutor` or `multiprocessing.Pool` with a bounded submission queue and top-level worker functions. Windows uses process spawning; the entry point must be protected by `if __name__ == "__main__":` and worker arguments must be serializable.

## 6. Resource-aware worker limit

Do not hardcode `max_workers = os.cpu_count()`.

The effective worker count should be capped by:
- Available logical CPUs, leaving capacity for Windows and interactive work.
- Available physical memory after reserving headroom for the OS, Word, browser, and other active programs.
- Measured peak resident memory per worker on representative PDFs.
- Storage throughput and concurrent file-open behavior.
- Workload type (text extraction versus rendering/OCR).

Conceptually:

```text
cpu_cap = max(1, logical_cpus - interactive_reserve)
memory_cap = floor((available_ram - system_reserve) / measured_worker_peak)
max_workers = max(1, min(cpu_cap, memory_cap, configured_cap))
```

All reserves and caps must be based on local measurements, not guessed as a permanent constant. Start at one worker and benchmark 2 and 3 workers; expand only if throughput improves without memory pressure. The 8 GB target makes memory-aware throttling mandatory.

Do not add a monitoring dependency solely for one counter. First determine whether the standard library and Windows performance counters are sufficient. `psutil` remains optional until a concrete need is demonstrated.

## 7. Output and database integrity

- One worker writes to one temporary file for one source/task.
- Workers must not append concurrently to a shared JSONL file or write concurrently to the same SQLite connection.
- The coordinator validates and promotes outputs atomically.
- Use deterministic task IDs derived from source identity and processing version.
- Use bounded SQLite transactions and a single writer/coordinator.
- Preserve old outputs when the source hash or extractor version changes; do not silently delete stale results.
- Use explicit schema/version identifiers for output records.
- A single worker failure must not terminate unrelated tasks.

SQLite WAL can be evaluated for reader/writer behavior, but it does not turn SQLite into a multi-writer database. Keep the one-writer rule unless measurements and an explicit design justify changing it.

## 8. Benchmark protocol

Use a representative subset first (short, long, image-heavy, text-heavy, and irregular PDFs). Keep input hashes fixed.

For each worker count (1, 2, 3, and only then a higher count if justified), record:

| Metric | Measurement |
|---|---|
| Documents/pages completed | Count |
| Wall-clock duration | Seconds |
| Throughput | Documents/s and pages/s |
| Peak memory | Total and per-worker RSS if available |
| CPU utilization | Average and peak |
| Disk throughput / queue wait | Where available |
| Failures and retries | Count and identifiers |
| Output equivalence | Page count, IDs, text hashes, and manifest comparison |
| Interactive responsiveness | Subjective note and observed memory/swap pressure |

Do not claim speedup without a like-for-like comparison. Do not accept a faster run if output records differ or quality checks regress.

## 9. Acceptance criteria

Parallel processing can be enabled by default only when:

- Sequential and parallel outputs are equivalent for the same source and tool version.
- Input files remain unchanged.
- A failed file is isolated and resumable.
- Re-running an unchanged corpus does not reprocess successful files unnecessarily.
- Manifests and database integrity remain valid.
- Memory remains within the measured budget without sustained swapping.
- Throughput improves on representative data.
- A safe sequential fallback remains available.

## 10. Implementation order

1. Capture a sequential timing/memory baseline.
2. Add per-document task/result contracts and resumable checkpoints.
3. Implement a small bounded process-pool prototype for PDF extraction.
4. Verify PyMuPDF worker isolation and Windows spawn behavior.
5. Compare outputs against the sequential baseline.
6. Add resource-aware worker configuration.
7. Integrate the coordinator with manifest and SQLite writing.
8. Benchmark larger batches and only then decide whether metadata or hashing stages need different concurrency.

No new concurrency implementation or dependency is implied by this plan.
