"""Synthetic throughput only. Run in a fresh process per configuration."""
from time import perf_counter
start = perf_counter()
import argparse
import json
from math import ceil
from statistics import median
import psutil
from research_dino_a.model import DEFAULT, Desklib
from research_dino_a.scan import scan

parser = argparse.ArgumentParser()
parser.add_argument("--words", nargs="+", type=int, default=[1000])
parser.add_argument("--threads", type=int, default=4)
parser.add_argument("--batch", type=int, default=1)
parser.add_argument("--runs", type=int, default=3)
args = parser.parse_args()
source = (DEFAULT.parents[1] / "fixtures/demo.txt").read_text("utf-8").split()
model = Desklib(threads=args.threads)
load = perf_counter() - start
for count in args.words:
    text = " ".join((source * ceil(count/len(source)))[:count])
    durations = []
    for i in range(args.runs):
        t = perf_counter()
        result = scan(text, model, batch_size=args.batch)
        durations.append(perf_counter() - t)
        assert result.summary["eligible"] == count
    mem = psutil.Process().memory_info()
    print(json.dumps(dict(words=count, runs=args.runs, threads=args.threads, batch=args.batch,
                          startup_s=load, windows=len(result.findings), scans_s=durations,
                          median_s=median(durations), p95_s=sorted(durations)[ceil(0.95*len(durations))-1],
                          words_per_second=count/median(durations),
                          peak_working_set_mib=mem.peak_wset/1048576)), flush=True)
