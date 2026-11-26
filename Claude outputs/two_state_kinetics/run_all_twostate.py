import argparse
import glob
import os
import subprocess
import sys
import time

folder = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser()
parser.add_argument("--headless", action="store_true", help="no plot windows: scripts run to the end and only save their PNG files")
parser.add_argument("--pattern", default="*_twostate.py", help="which files to run (default: *_twostate.py)")
args = parser.parse_args()

files = sorted(glob.glob(os.path.join(folder, args.pattern)))
files = [f for f in files if os.path.basename(f) != os.path.basename(__file__)]

env = os.environ.copy()
if args.headless:
    env["MPLBACKEND"] = "Agg"

log_dir = os.path.join(folder, "run_logs")
os.makedirs(log_dir, exist_ok=True)

start = time.time()
jobs = []
for f in files:
    name = os.path.basename(f)
    log = open(os.path.join(log_dir, name + ".log"), "w")
    p = subprocess.Popen([sys.executable, f], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)
    jobs.append((name, p, log, time.time()))
    print("started", name)

print("\n%d scripts running at the same time" % len(jobs))
if not args.headless:
    print("Close the plot windows of a script to let it finish.\n")

pending = list(jobs)
results = {}
while pending:
    for job in list(pending):
        name, p, log, t0 = job
        code = p.poll()
        if code is not None:
            log.close()
            results[name] = (code, time.time() - t0)
            pending.remove(job)
            print("finished %-45s exit code %d  (%.1f s)" % (name, code, results[name][1]))
    time.sleep(0.5)

print("\nTotal time %.1f s" % (time.time() - start))
failed = [n for n, (c, t) in results.items() if c != 0]
if failed:
    print("Scripts with errors (see run_logs):", ", ".join(failed))
else:
    print("All scripts finished without errors.")
