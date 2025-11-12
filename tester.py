import os
import subprocess
import difflib
import sys
import time
from natsort import natsorted

dir = './in/'
# dir = './testy_dos/'
# dir = './testy_han/'
# dir = './testy/'
# dir = './testy1/in/'


files = os.listdir(dir)
files = natsorted(files)

for file in files:
    if not file.endswith('.in'):
        continue
    
    fileName = file[:-3]

    print("Running test", fileName, end="")
    sys.stdout.flush()

    fileData = open(dir + file).read()

    start = time.time()
    result = subprocess.run(
        ["./a.out"],
        # ["python", "main.py"],
        input=fileData,
        capture_output=True,
        text=True,
    )
    end = time.time()
    timeDiff = round(end - start, 2)
    print(f"\rTest {fileName} completed in {timeDiff}s")

    if result.returncode:
        print("Error:")
        print(result.stdout)
        print(result.stderr)
        break

    data = result.stdout.strip().split('\n')[0]
    expected = open((dir + file).replace('in', 'out')).read().strip().split('\n')[0]

    if expected != data:
        print("Failed:")

        diff = difflib.unified_diff(
            expected.splitlines(),
            data.splitlines(),
            fromfile="expected",
            tofile="got",
            lineterm="",
        )
        print("\n".join(diff))
        break




# __timer_enabled = True
# __timer = time.time()
# __times = {}


# def timer(text: str):
#     if not __timer_enabled:
#         return
#     global __timer
#     t = time.time()
#     # print("Hit", text, round((t - __timer) * 1000, 4), "ms")
#     if text not in __times:
#         __times[text] = 0
#     __times[text] += t - __timer
#     __timer = t