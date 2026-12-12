# Determinism fix: seed the stdlib RNG used by DAG generation

## Symptom

Two independent runs of the simulator with the same seed produce different results,
even on the same machine and environment. The replication note claims
"identical results across all runs on any platform", which does not hold.

## Root cause (demonstrated)

1. Bisection over task count showed divergence already at 4 tasks in a single trial.
2. Logging every `np.random` draw showed **identical draw sequences** between processes,
   ruling out the numpy RNG.
3. `PYTHONHASHSEED=0` did not remove the divergence, ruling out hash randomization.
4. Instrumenting the self-healing `set()` sites showed the **initial DAG itself differs**.
5. `generate_cognitive_workload` builds the DAG with `nx.gnp_random_graph`, which uses
   Python's stdlib `random` module. The simulator only seeded `np.random`.

## Fix (minimal)

```python
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
import random
random.seed(RANDOM_SEED)
```

## Verification

- Regression test: `python tests/test_seed_determinism.py` (two subprocesses, identical results).
- Two independent processes identical at N=4, 5, 15 tasks and on the full 100 trials x 20 tasks run.
- Post-fix means: RAI_XING 7.5472, GRE 0.699, CRL 0.058 (paper reports ~7.39 / 0.67 / 0.054):
  statistically comparable.
- The published `xing_experiment_results.csv` was not modified.

## Scope and caveats

- This guarantees determinism **within the same environment** (same Python and library
  versions). Cross-platform bit-exact identity is **not** claimed without testing.
- No other algorithm changes are included in this branch.

Full evidence: `docs/benchmarks/XING.md` in ReproduceLab-AI (benchmarks 001-003).
