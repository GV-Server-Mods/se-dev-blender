"""Send a script to bg_worker.py and print its output: python <skill>/scripts/bw.py <queue dir> <script.py> [args...]"""
import os, sys, time

q, script, args = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3:]
if not os.path.exists(os.path.join(q, "READY")):
    sys.exit("worker not ready: " + q)
name = os.path.join(q, "%d" % (time.time() * 1000))
code = "import sys\nsys.argv = %r\n__file__ = %r\n" % (["blender", "--"] + args, script)
code += open(script, encoding="utf-8").read() if script.endswith(".py") else ""
open(name + ".tmp", "w", encoding="utf-8").write(code)
os.replace(name + ".tmp", name + ".job")
t0 = time.time()
while not os.path.exists(name + ".out"):
    if time.time() - t0 > 1800:
        sys.exit("timed out")
    time.sleep(0.2)
print(open(name + ".out", encoding="utf-8").read())
os.remove(name + ".out")
