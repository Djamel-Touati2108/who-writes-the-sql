import sys, time, traceback, run
ms = sys.argv[1:] or sorted(run.METRICS)
for m in ms:
    try:
        run.run_metric(m, frozenset())
    except Exception:
        print("FAIL", m); traceback.print_exc()
