import os
import shutil
import subprocess
import sys
 
def run(keys):
    """Feed menu keystrokes to main.py exactly as a user would type them."""
    return subprocess.run([sys.executable, "main.py"], input="\n".join(keys) + "\n",
                          capture_output=True, text=True, timeout=60)
 
def clean(result):
    assert result.returncode == 0, result.stderr
    assert "Traceback" not in result.stderr and "Traceback" not in result.stdout
 
# Menu:  1 load + detect   2 show alerts   3 review next alert   4 account summary
#        5 bunching test   6 save charts   7 exit
 
# load with the default path (just press Enter), then list the alerts
r = run(["1", "", "2", "7"]); clean(r)
assert "STRUCTURING" in r.stdout and "NEAR_THRESHOLD" in r.stdout and "A007" in r.stdout
 
# review pops alerts one by one; reviewing past the end must be handled gracefully
r = run(["1", ""] + ["3"] * 10 + ["7"]); clean(r)
 
# the pandas summary table
r = run(["1", "", "4", "7"]); clean(r)
assert "alert_count" in r.stdout and "A007" in r.stdout
 
# the statistical test on this tiny dataset (only a handful of near-threshold points)
r = run(["1", "", "5", "7"]); clean(r)
 
# charts
shutil.rmtree("output", ignore_errors=True)
r = run(["1", "", "6", "7"]); clean(r)
for name in ["timeline_A001.png", "timeline_A005.png", "timeline_A006.png",
             "timeline_A007.png", "bunching_histogram.png"]:
    assert os.path.getsize(os.path.join("output", name)) > 1000, name
# only accounts WITH alerts get a chart
assert not os.path.exists(os.path.join("output", "timeline_A002.png"))
 
# hostile inputs: nothing may crash the program
r = run(["1", "no_such_file.csv", "7"]); clean(r)                           # missing file
# every option before any data is loaded
r = run(["2", "3", "4", "5", "6", "7"]); clean(r)
r = run(["banana", "", "99", "7"]); clean(r)                                # unknown choices
r = run(["7"]); clean(r)
print("Part 10 OK")