"""Measure the local Python workflow only. No UI, human delay, network or hidden test data."""
import sys
import math
import platform
import statistics
import time
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.vatnet.orchestration import Run
def measure(n):
    timings=[]
    for i in range(n):
        tick=time.perf_counter_ns()
        run=Run('mixed','local','2026-01-01','2026-12-31')
        run.analyze()
        elapsed=(time.perf_counter_ns()-tick)/1000000
        timings.append(elapsed)
        if not run.snapshot:raise ValueError('Missing record finding.')
    return dict(python=platform.python_version(),platform=platform.system(),architecture=platform.machine(),
        n=n,unit="ms",median=round(statistics.median(timings),3),p95=round(sorted(timings)[math.ceil(n*.95)-1],3),
        definition="Load through verified record finding, initial mixed full year, nearest-rank p95",
        excludes="HTTP, UI, interaction, export",elapsed=[round(v,3) for v in timings])
if __name__=='__main__':print(json.dumps(measure(20),indent=2))
