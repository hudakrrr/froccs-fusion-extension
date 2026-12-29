"""
Show Fusion fewer processor cores.

While the view moves, Fusion wakes one worker per processor thread thousands of
times a second, even in an empty design. Under Wine that costs most of the
processor and makes nothing faster. Measured on 12 cores / 24 threads, moving an
empty design: 24 threads = 11-12 cores busy, 6 = about 5, at the same or a
better frame rate. On a laptop the graphics chip gets the power that saves.
"""
import os
from pathlib import Path

MOST = 6
CPU = Path("/sys/devices/system/cpu")


def _read(path: Path, default: str) -> str:
    try:
        return path.read_text().strip()
    except OSError:
        return default


def pick(cpus) -> list[int]:
    """One thread of each real core, the fastest cores first."""
    real = {}
    for c in sorted(cpus):
        topo = CPU / f"cpu{c}" / "topology"
        real.setdefault(_read(topo / "thread_siblings_list", str(c)), c)
    fast = {c: int(_read(CPU / f"cpu{c}" / "cpufreq/cpuinfo_max_freq", "0") or 0)
            for c in real.values()}
    return sorted(sorted(fast, key=lambda c: (-fast[c], c))[:MOST])


def limit() -> dict:
    cpus = os.sched_getaffinity(0)
    use = pick(cpus)
    if len(use) < 4 or len(use) == len(cpus):
        return {}                    # small processor: it needs every thread
    return {"WINE_CPU_TOPOLOGY": f"{len(use)}:{','.join(map(str, use))}"}
