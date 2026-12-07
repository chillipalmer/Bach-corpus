"""Command line entry point: bachcorpus acquire|pilot <config>."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import Ctx, load_config, run_acquire, run_pilot, save_results


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bachcorpus")
    ap.add_argument("command", choices=["acquire", "pilot", "all"])
    ap.add_argument("config", type=Path)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--cache", type=Path, default=Path("data/cache/git"))
    a = ap.parse_args(argv)
    ctx = Ctx(root=a.root.resolve(), cache=(a.root / a.cache).resolve(), config=load_config(a.config))
    if a.command in ("acquire", "all"):
        for r in run_acquire(ctx):
            print(json.dumps(r))
    if a.command in ("pilot", "all"):
        res = run_pilot(ctx, a.jobs)
        out = save_results(ctx, res)
        print(f"results written to {out}")


if __name__ == "__main__":
    main()
