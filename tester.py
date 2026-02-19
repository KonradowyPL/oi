import os
import subprocess
import difflib
import sys
import time
from natsort import natsorted

dir = './in/'
# dir = './testy_dos/'
# dir = './testy_han/'
# dir = './testy_han/hanargo/'
# dir = './testy/'
# dir = './testy1/in/'
# dir = './testy_dos/max/'
# dir = "/home/konradowy/Projects/rpk-paczka/tests/in/"


def excelKey(label: str) -> int:
    """Convert Excel-style label (A, B, ..., AA, AB...) to a number."""
    value = 0
    for char in label.upper():
        value = value * 26 + (ord(char) - ord('A') + 1)
    return value

files = os.listdir(dir)
files = natsorted(files)
# files = sorted(files, key=excelKey)

longestTest = ""
longestTime = 0

for file in files:
    if not file.endswith('.in'):
        continue
    # if not file.startswith('rpk3'):
    #     continue
    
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
    
    if timeDiff > longestTime:
        longestTime = timeDiff
        longestTest = fileName

    if result.returncode:
        print("Error:")
        print(result.stdout)
        print(result.stderr)
        print(f"\n\nTest {fileName} failed after {timeDiff}s")
        break

    data = result.stdout.strip()
    expected = open((dir + file).replace('.in', '.out').replace('/in', '/out')).read().strip()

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
        print(f"\n\nTest {fileName} failed after {timeDiff}s")
        break

print(f"Longest test: {longestTest} ({longestTime}s)")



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
