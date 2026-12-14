# steps = 32

# print("\033[2J\033[H", end="", flush=True)
# def lerp(start, end, t):
#     return start + (end - start) * t

# for i in range(steps):
#     g = round(lerp(0, 255, i / (steps - 1)))
#     print(f"\033[38;2;{r};{g};{b}m@\033[0m", end=" ")


def rgb(color):
    r, g, b = color
    return f"\033[38;2;{r};{g};{b}m"

GREEN = (0, 255, 0)

print(rgb(GREEN) + "Hello" + "\033[0m")