"""Keep one background Blender open on a .blend and run every script dropped into a queue folder.

    blender -b <file>.blend --python bg_worker.py -- <queue dir>      start once, as a background task
    python bw.py <queue dir> <script.py> [args...]                     each job; prints the job's output

A fresh `blender -b` run spends about 45 s starting Blender and the SEUT add-on before any work; a job sent here
starts at once. A job runs with sys.argv = ["blender", "--", *args] and __file__ set to the script's path, so a
script written for `blender -b <file> --python <script> -- <args>` runs unchanged. A job that changes data in memory
should save, or revert (bpy.ops.wm.revert_mainfile()). Send the single line QUIT to stop.

Run SEUT exports in a fresh Blender, not here: one crashed the worker [HARD, 2026-12-02: an SEUT report popup in a
background Blender, `popup_menu_end`]. The worker stays open meanwhile, because an export does not save the .blend.
When another Blender saves the file, send a job with bpy.ops.wm.revert_mainfile() instead of restarting.
"""
import contextlib
import glob
import io
import os
import sys
import time
import traceback

import bpy

Q = sys.argv[sys.argv.index("--") + 1]
os.makedirs(Q, exist_ok=True)
for f in glob.glob(os.path.join(Q, "*.out")) + glob.glob(os.path.join(Q, "READY")):
    os.remove(f)                                       # stale results; queued jobs stay
open(os.path.join(Q, "READY"), "w").write(bpy.data.filepath)
while True:
    jobs = sorted(glob.glob(os.path.join(Q, "*.job")))
    if not jobs:
        time.sleep(0.1)
        continue
    j = jobs[0]
    code = open(j, encoding="utf-8").read()
    os.remove(j)
    if code.strip() == "QUIT":
        break
    buf = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile(code, j, "exec"), {"__name__": "__main__"})
        except SystemExit:
            pass
        except Exception:
            traceback.print_exc()
    buf.write("\n[job %.1f s]\n" % (time.time() - t0))
    tmp = j[:-4] + ".tmp"
    open(tmp, "w", encoding="utf-8").write(buf.getvalue())
    os.replace(tmp, j[:-4] + ".out")
