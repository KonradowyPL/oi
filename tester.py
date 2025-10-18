import os
import subprocess
import difflib
import sys
import time
from natsort import natsorted

dir = './'
dir = './testy_dos'

files = os.listdir(f"{dir}/in")
files = natsorted(files)

for file in files:
    fileName = file[:-3]

    print("Running test", fileName, end="")
    sys.stdout.flush()
    start = time.time()

    fileData = open(f"{dir}/in/{fileName}.in").read()
    result = subprocess.run(
        ["python", "main.py"],
        input=fileData,
        capture_output=True,
        text=True,
    )
    end = time.time()
    timeDiff = round(end - start, 1)
    print(f"\rTest {fileName} completed in {timeDiff}s")

    if result.returncode:
        print("Error:")
        print(result.stdout)
        print(result.stderr)
        break

    data = result.stdout.strip()
    expected = open(f"{dir}/out/{fileName}.out").read().strip()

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
