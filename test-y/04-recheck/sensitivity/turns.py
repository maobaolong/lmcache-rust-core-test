"""Vary only the queue-depth budget and count multi-turn delays in a separate trial."""

import sys, inspect, textwrap, json
from pathlib import Path
import lmcache.v1.distributed.l1_manager.rust_dram as impl

source = Path("candidate/fairness.py")
code = source.read_text()
assert "for nt in (1,2,4,8,16):" in code
setup, runner = code.split("for nt in (1,2,4,8,16):")
ns = dict(__file__=str(source))
exec(setup, ns)
body = textwrap.dedent(inspect.getsource(impl._ReadTurns.__enter__))
assert body.count("4_000_000") == 1
runner = runner.replace("j.manager.close()", "").replace(
    "dict(workers=nt",
    "dict(block=block,budget=budget,over7=sum(x>7000000 for x in times),workers=nt",
)
runner = compile("for nt in thread_counts:" + runner, "diagnose.py", "exec")
budgets = [int(x) for x in sys.argv[1].split(",")]
ns["thread_counts"] = [int(x) for x in sys.argv[2].split(",")]
for b in range(int(sys.argv[3])):
    for budget in budgets:
        env = {}
        exec(
            compile(
                body.replace("4_000_000", str(budget * 1000)), "queue-budget.py", "exec"
            ),
            vars(impl),
            env,
        )
        impl._ReadTurns.__enter__ = env["__enter__"]
        ns.update(block=b, budget=budget)
        exec(runner, ns)
    budgets = budgets[1:] + budgets[:1]
ns["j"].manager.close()
