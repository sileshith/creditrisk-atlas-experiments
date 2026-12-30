# Exact numerical environment

The frozen scientific artifacts require the original numerical builds, not just matching Python package versions. Portable pip installations remain suitable for the labeled synthetic-fixture suite. They are not evidence of exact scientific reproduction.

## Diagnosis and controlled evidence

The first final clean clone failed because Git checked out two protected historical CSV files with LF instead of their original CRLF bytes. The narrow [checkout correction](GIT_LINE_ENDINGS.md) preserves those exact bytes without changing numerical content or expected hashes. That failure record remains preserved.

The next clone passed protected checkout hashes and its automated suite, but failed scientific hash comparisons. Its original interruption stopped the driver without stopping every child. The remaining computation finished before the present investigation. Process inspection found no remaining reproduction or kernel process, so no unrelated process was signaled. Its additional artifacts were stable across repeated observations and remain failed-run evidence. See [the preserved backend failure](../reports/tables/part_g/failed_backend_clone.json).

The reference environment loads OpenBLAS with OpenMP. The failed PyPI environment links NumPy and SciPy to Apple Accelerate. The same version labels conceal different compiler builds and linked numerical libraries. The representative fit differs numerically, not merely in pickle metadata. Approved-only bins and WoE maps match, but coefficients and calibration coefficients differ. Estimated propensity differences propagate into weighted WoE values and the IPW fit.

A fresh isolated reconstruction reproduced the original expected SHA-256 hashes for the registered observable-selection configuration at seed 1001, the idealized benchmark and the selection mechanism. It used only training, tuning and calibration observations and outcomes. No final evaluation features or outcomes were opened for this diagnostic. The original environment independently passed the same checks. A separate explicitly made-up fixture also matched between those environments and differed under the failed backend. [Controlled results](../reports/tables/part_g/numerical_environment.json) contain hashes, timings and aggregate parameter differences.

This establishes an environment-level correction. It does not isolate the contribution of every compiler, solver binary or BLAS operation, or explain each failed evaluation value separately. Full raw reproduction remains a separate gate. No scientific setting, tolerance, expected hash or frozen result was changed.

## Reference specification

BLAS and LAPACK implement matrix operations. OpenMP provides parallel execution. Different builds can change floating-point arithmetic and optimizer paths. The controlled tests check that numerical difference directly.

The [immutable manifest](../environments/reference-osx-64.json) records the required Conda package closure with exact versions, builds, public channels, package URLs and SHA-256 values. The [explicit Conda file](../environments/reference-osx-64.explicit.txt) fixes those package archives. The [pip overlay](../environments/reference-osx-64.pip.txt) locks the required remaining wheel artifacts by SHA-256. Existing scientific versions are unchanged. Unrelated packages in the original working environment are audited but are not needed or installed by the reference reconstruction.

The [original environment audit](../reports/tables/part_g/reference_environment_audit.json) records Python, compiler, architecture, original Conda records, distribution installers and wheel tags, NumPy and SciPy build configuration, and loaded numerical binaries. Build-worker and private prefix paths are redacted. Original pip download archives cannot be reconstructed from version metadata alone. The new overlay's exact download provenance is recorded, and controlled artifact equality validates its relevant behavior.

The original working environment contained a pip 26.0.1 override on top of a Conda record for pip 26.1.2. Reconstruction uses that locked Conda installer build. Pip is not a numerical model dependency. This installer difference is disclosed, while every existing scientific and release version pin and all registered scientific hashes remain unchanged.

The reference interpreter is CPython 3.13.5, conda-forge build `hc3a4c56_102_cp313`, compiled with Clang 18.1.8 for macOS Intel. Loaded OpenBLAS is 0.3.33, OpenMP build `openmp_h9e49c7b_0`, selecting Haswell kernels. LLVM OpenMP is 22.1.8. The recorded NumPy build-time OpenBLAS version differs from the library actually loaded at runtime. The preflight checks runtime libraries and binary hashes, not build-time text alone. The linked OpenBLAS supplies both BLAS and LAPACK operations. Linkage evidence is saved with the controlled results.

The historical commands set `OPENBLAS_NUM_THREADS=1` and `VECLIB_MAXIMUM_THREADS=1`. They did not set `OMP_NUM_THREADS`. The OpenMP OpenBLAS build actually reports 16 effective threads on this machine. That observed configuration is preserved. Silently forcing one OpenMP thread would change the reference environment. Other CPUs, operating systems or numerical builds are not certified for byte-identical scientific reproduction.

The registered solver remains L2 logistic regression with L-BFGS, `max_iter=2000` and `tol=1e-8`. The regularization grid remains `[0.01, 0.1, 1, 10]`, with calibration using `C=10000`. Selection uses PCG64 seeds 1001 through 1020, period-specific `SeedSequence` inputs, and the paired month bootstrap uses seed 82026. Those values come from the unchanged registered implementation. The separate made-up diagnostic uses seed 39001.

## Reconstruction and early compatibility gate

Install a compatible Conda distribution first. From the repository root, use a new environment prefix and private package cache:

```sh
python scripts/create_reference_environment.py --prefix private/reference-environment --cache private/reference-packages
conda activate "$PWD/private/reference-environment"
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
python scripts/check_numerical_environment.py
```

The installer downloads the exact Conda archives, verifies their SHA-256 values, applies the hash-locked pip overlay without resolving new dependencies, checks dependency consistency and runs the compatibility preflight. It refuses an existing destination and does not change the original environment. Provide `--conda path/to/conda` if Conda is not on PATH. A package cache contains dependencies only, never fitted artifacts or raw rows.

Unset inherited `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `NUMEXPR_NUM_THREADS` and `PYTHONHASHSEED` for the recorded configuration. The preflight rejects incompatible versions, builds, channels, binary hashes, loaded backends, thread counts and architecture. It is run by `scripts/reproduce_all.py` before cloning or fitting. The separate portable CI suite tests this rejection logic using explicitly made-up snapshots without requiring the reference backend.

Set the authorized raw-data and original-reference variables as described in [the reproduction guide](REPRODUCIBILITY.md), then run `python scripts/reproduce_all.py`. Exact hashes remain mandatory for every fitted packet, bootstrap array and registered table. Matching the preflight is necessary, but does not itself prove end-to-end scientific reproduction.
