#!/usr/bin/env python3
"""run_all.py - rebuild everything in order (run from the project root:  python Source_Code/run_all.py [--complaints real])"""
import subprocess, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
extra = sys.argv[1:]
steps = [["Dataset/curated/generate_curated_tables.py"] if "--regenerate" in extra else None,
         ["Source_Code/build_kg.py"] + [a for a in extra if a != "--regenerate"], ["Source_Code/run_reasoner.py"], ["Source_Code/run_queries.py"],
         ["Source_Code/run_inference_examples.py"], ["Source_Code/visualize.py"], ["Source_Code/build_report.py"]]
for s in filter(None, steps):
    print("\n>>>", " ".join(s)); r = subprocess.run([sys.executable] + s, cwd=ROOT)
    if r.returncode: sys.exit(f"FAILED: {s[0]}")
print("\nALL STEPS DONE")
