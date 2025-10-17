import sys

data = sys.stdin.read()
_a, _b = data.split()
a = int(_a)
b = int(_b)

nums = range(a, b+1)

# ile liczb parzystych od a do b??
even = (b - a + (1 if a%2 == 0 else 0) + (1 if b%2 == 0 else 0)) // 2
odd = (b - a + (1 if a%2 == 1 else 0) + (1 if b%2 == 1 else 0)) // 2



# print(even, odd)
# even = len(list(filter(lambda x: x % 2 == 0, nums)))
# odd = len(list(filter(lambda x: x % 2 == 1, nums)))
# print(even, odd)



ssum = (odd // 2 + even // 2) * 2


print(ssum)
