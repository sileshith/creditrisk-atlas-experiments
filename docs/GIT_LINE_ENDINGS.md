# Exact checkout preservation for historical CSV evidence

The first final clean-clone run failed an existing preservation assertion. The original physical files used CRLF line endings, while their Git blobs and the fresh checkout used LF. The failed run and original log checksum remain in [failed-run evidence](../reports/tables/part_g/failed_clean_clone.json). Its private source logs and checkout are retained unchanged. That run is not final release validation.

Independent inspection covered every protected Part G baseline artifact and identified only these two affected files:

| File | Required physical SHA-256 |
|---|---|
| `reports/tables/phase1_numerical_changes.csv` | `5a950d243744c0c44e9c16a0a128e920a7cace7f3e58e96bd923513be5515b73` |
| `reports/tables/phase1_rounding_investigation.csv` | `19288c43580289fbecf58463c003fe5f31a2642e67bd3fe33e50a713106be266` |

The narrowly scoped [.gitattributes](../.gitattributes) rules request CRLF checkout for these files only. Git's existing canonical blobs and complete commit history remain intact. No numerical cell, expected hash, scientific source, statistical tolerance or preservation assertion is changed. No global Git configuration is changed and no repository-wide rule is added.

The regression test creates new temporary checkouts under `core.autocrlf=input`, `false` and `true`. It verifies each file's raw bytes directly with SHA-256. Before the policy's first commit, it tests the exact candidate attributes file in the fresh working tree. After that commit, it checks out the committed attributes policy itself. No line-ending normalization is performed in the preservation assertion. Temporary clones have their automatic local origin removed and never contact a remote service.

The [checkout evidence](../reports/tables/part_g/line_endings.json) records verification. A new independent final clone must install its own pinned environment and complete the entire final gate. The failed clone and its environment cannot substitute for that run.
