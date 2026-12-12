"""Regression test: two independent processes must produce identical results.

Root cause: `nx.gnp_random_graph` (DAG generation) uses the stdlib `random`
module, which was never seeded - only `np.random` was. Each process therefore
started from OS entropy and generated a different DAG.

Run: python tests/test_seed_determinism.py
"""
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

SNIPPET = (
    "import json, xing_simulator as xs; "
    "df = xs.run_experiment(num_trials=1, num_tasks_per_dag=4, constraint_activation_trial=0); "
    "print('RESULT:' + json.dumps(df.iloc[0].to_dict(), sort_keys=True))"
)


def run_once() -> dict:
    out = subprocess.run(
        [sys.executable, "-c", SNIPPET],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    line = [entry for entry in out.stdout.splitlines() if entry.startswith("RESULT:")][-1]
    return json.loads(line[len("RESULT:"):])


def test_two_processes_identical() -> None:
    first = run_once()
    second = run_once()
    assert first == second, "simulation is not deterministic across processes"


if __name__ == "__main__":
    test_two_processes_identical()
    print("OK: two independent processes produced identical results")
