import sys

data = sys.stdin.read()
data = data.replace("\r\n", "\n")

num, *robots = data.split("\n")

robots = [list(map(int, robot.split())) for robot in robots if robot.strip()]
    


def check(robot):
    for second in robots:
        if robot[1] < second[1] or robot[0] < second[0]:
            return

    print("NIE")
    sys.exit(0)


for robot in robots:
    check(robot)

# print(num, robots)
print("TAK")
