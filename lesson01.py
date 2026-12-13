import time
import shutil

# print("Hello")
# print("World")
# print("A", end="")
# print("B", end=" ")
# print("C")
# print("D", end="")
# print("E")

# print("ABCDE", end="")
# print("\rXY")

# print("Hello")
# time.sleep(2)
# print("World")


# print("\r3", end="", flush=True)
# time.sleep(1)
# print("\r2", end="", flush=True)
# time.sleep(1)
# print("1", end="", flush=True)
# time.sleep(1)
# print("\r0")

# for numbers in range (0, 11, +1):
#     print(f"\r{numbers}", end="", flush=True)
#     time.sleep(0.2)

# print()

# frames = ["|", "/", "-", "\\"]
# for i in range(10):
#     for frame in frames:
#         print(frame, end="\r", flush=True)
#         time.sleep(0.1)
# print()

# for position in range(20):
#     print(" " * position + "X", end="\r", flush=True)
#     time.sleep(0.05)
# print()

# width = 21

# for position in range(21):
#     print(" " * position + "X" + " " * (width - position - 1), end="\r", flush=True)
#     time.sleep(0.05)
# for position in range (19, -1, -1):
#     print(" " * position + "X" + " " * (width - position  - 1), end="\r", flush=True)
#     time.sleep(0.05)
# print()

# width = 21

# def render(position, width):
#     print(" " * position + "X" + " " * (width - position - 1), end="\r", flush=True)
#     time.sleep(0.05)

# for position in range(21):
#     render(position,width)
# for position in range (19, -1, -1):
#     render(position,width)
# print()

# width = shutil.get_terminal_size().columns - 2

# def render(position, width):
#     print(" " * position + "X" + " " * (width - position - 1), end="\r", flush=True)
#     time.sleep(0.02)

# for cycle in range(5):
#     for position in range(width):
#         render(position, width)

#     for position in range(width - 2, 0, -1):
#         render(position, width)

# print()

# x = 10
# char = "X"

# print("\033[2J", end="", flush=True)

# def render(x, y, char):
#     print(f"\033[{y};{x}H{char}", end="", flush=True)

# def erase(x, y):
#     print(f"\033[{y};{x}H ", end="", flush=True)

# try: 
#     print("\033[?25l", end="", flush=True)
#     for position in range(1, x+1):
#         render(position, position, char)
#         time.sleep(0.1)
#         erase(position, position)
# finally:
#     print("\033[?25h", end="", flush=True)

width, height = shutil.get_terminal_size()
width -= 1
char = "*"
x = 1
y = 1

dx = 1
dy = 1
print("\033[2J", end="", flush=True)

def render(x, y, char):
    print(f"\033[{y};{x}H{char}", end="", flush=True)

def erase(x, y):
    print(f"\033[{y};{x}H ", end="", flush=True)

try: 
    print("\033[?25l", end="", flush=True)
    while True:
        render(x, y, char)
        time.sleep(1/30)
        erase(x, y)
        if x >= width:
            dx = -1
        elif x <= 1:
            dx = 1
        if y >= height:
            dy = -1
        elif y <= 1:
            dy = 1
        x += dx
        y += dy
except KeyboardInterrupt:
    pass
finally:
    print("\033[?25h", end="", flush=True)