# NORTHBOUND Stage 11 Performance Audit

Date: 2026-12-31
Current machine: Linux x86_64, Intel Xeon Platinum 8370C (2 logical CPUs),
7.8 GiB RAM, 2.1 GiB available at capture time.

## Reproducible Benchmark

Command:

```bash
PYTHONPATH=python python scripts/reproducible_benchmark.py
```

Fixture: 64 files x 4096 bytes = 262144 bytes, 5 repeats, 4 workers.

Actual local results:

- SHA-256 average: 0.0011615 s, minimum 0.0010944 s
- Parallel scan average: 0.0074467 s, minimum 0.0055002 s
- Samples are real elapsed-time measurements on the current Xeon VM.
- No cross-machine performance claim.

## 10k File Iteration

Command logic: create 10,000 files, list through
`ProfessionalIde._iter_project_files()`.

Actual local result:

- Files: 10,000
- Iteration elapsed: 0.1184 s
- Current machine only.

The rc7 Stage 10 validation recorded full 10k incremental indexing in
0.422 s and process max RSS 33,356 KB. That result is historical and not
rerun in Stage 11.

## Indexing Optimization

Stage 11 changed IDE incremental indexing from per-file `SELECT`/`INSERT`
calls to:

- One `SELECT path,mtime,size` load for existing index rows.
- In-memory comparison for each file.
- Batched `executemany` insert/update for changed rows.
- Batched deletion for stale rows.

This reduces SQLite round trips for large projects. A reproducible 10k full
index rerun was not performed after this change.

## Hardware Profile

Target profile in `python/nbtk/hardware.py`:

- Intel Core i5-13420H
- Intel UHD
- 16 GB RAM
- Recommended workers 4
- Memory limit 4096 MB
- Max files 50,000

The i5-13420H/Intel UHD/16 GB configuration was not available. Its profile
remains unverified. The current machine is a 2-logical-CPU Xeon VM with
7.8 GiB RAM, so no i5 target claim is made.

## RAM / CPU

- Current CPU: Intel Xeon Platinum 8370C, 2 logical CPUs, 1 core
- Current RAM: 7.8 GiB total, 2.1 GiB available at capture
- Current benchmark process uses real elapsed-time samples only.
- Process RSS for Stage 11 benchmark was not captured.
- Full suite max RSS historical rc7: 425,104 KB.

## Limitations

- No i5-13420H/Intel UHD/16 GB hardware validation.
- No Stage 11 full 10k incremental index rerun after batch optimization.
- No sustained long-project CPU/RAM soak test.
- No GUI frame-time or responsiveness measurement.
- No cross-machine performance claim.
