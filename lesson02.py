import time
import shutil
import math

def create_buffer(width, height):
    buffer = []

    for _ in range(height):
        buffer.append([" "] * width)
    return buffer

def render(buffer):
    rows = []

    for row in buffer:
        rows.append("".join(row))

    print("\033[H" + "\n".join(rows), end="", flush=True)

def draw(buffer, x, y, char):
    if 0 <= y < len(buffer) and 0 <= x < len(buffer[0]):
        buffer[y][x] = char

def draw_horizontal(buffer, x1, x2, y, char):
    start = min(x1, x2)
    end = max(x1, x2)
    for x in range(start, end + 1):
        draw(buffer, x, y, char)

def draw_vertical(buffer, x, y1, y2, char):
    start = min(y1, y2)
    end = max(y1, y2)
    for y in range(start, end + 1):
        draw(buffer, x, y, char)

def draw_rectangle(buffer, x1, y1, x2, y2, char, filled=False):
    if filled:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            draw_horizontal(buffer, x1, x2, y, char)
    else:
        draw_horizontal(buffer, x1, x2, y1, char)
        draw_horizontal(buffer, x1, x2, y2, char)
        draw_vertical(buffer, x1, y1, y2, char)
        draw_vertical(buffer, x2, y1, y2, char)

def lerp(start, end, t):
    return start + (end - start) * t

def draw_line(buffer, x1, y1, x2, y2, char):
    dx = x2 - x1
    dy = y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        draw(buffer, x1, y1, char)
        return
    for step in range(steps + 1):
        t = step / steps
        x = math.floor(lerp(x1, x2, t) + 0.5)
        y = math.floor(lerp(y1, y2, t) + 0.5)
        draw(buffer, x, y, char)

def draw_circle(buffer, cx, cy, radius, char, aspect=2.0, filled=False):
    if filled:
        horizontal_radius = math.ceil(radius * aspect)
        for x in range(cx - horizontal_radius, cx + horizontal_radius + 1):
            for y in range(cy - radius, cy + radius + 1):
                if ((x - cx) / aspect) ** 2 + (y - cy) ** 2 <= radius ** 2:
                    draw(buffer, x, y, char)
    else:
        for degrees in range(360):
            angle = math.radians(degrees)
            x = cx + radius * aspect * math.cos(angle)
            y = cy + radius * math.sin(angle)
            draw(buffer, round(x), round(y), char)

def get_dimensions():
    width, height = shutil.get_terminal_size()
    return max(1, width - 1), max(1, height - 3)

def draw_text(buffer, x, y, text):
    for i, char in enumerate(text):
        draw(buffer, x + i, y, char)

try: 
    print("\033[2J", end="", flush=True)
    print("\033[?25l", end="", flush=True)
    # for i in range(height):
    #     buffer = create_buffer(width, height)
    #     draw(buffer, height - 1 - i, height - 1 - i, "0")
    #     draw(buffer, i, i, "X")
    #     render(buffer)
    #     time.sleep(1/30)
    width, height = get_dimensions()
    target_fps = 60
    target_duration = 1 / target_fps
    actual_fps = 0
    aspect = 2.0
    angle = 0
    while True:
        start = time.perf_counter()
        new_width, new_height = get_dimensions()
        if new_width != width or new_height != height:
            width = new_width
            height = new_height
            print("\033[2J", end="", flush=True)
        buffer = create_buffer(width, height)
        radius = int(min(width / (2 * aspect), height / 2) * 0.8)
        cx = width // 2
        cy = height // 2
        horizontal_radius = round(radius * aspect)
        draw_horizontal(buffer, cx - horizontal_radius, cx + horizontal_radius, cy, "-")
        draw_vertical(buffer, cx, cy - radius, cy + radius, "|")
        draw_circle(buffer, cx, cy, radius, "-", aspect, filled=False)
        draw_circle(buffer, cx, cy, radius * 2 // 3, "-", aspect, filled=False)
        draw_circle(buffer, cx, cy, radius // 3, "-", aspect, filled=False)
        draw(buffer, cx, cy, "O")
        angle = (angle + 2) % 360
        angle_rad = math.radians(angle)
        x = cx + radius * aspect * math.cos(angle_rad)
        y = cy + radius * math.sin(angle_rad)
        draw_line(buffer, cx, cy, round(x), round(y), "*")

        draw_text(buffer, 0, 0,f"FPS: {actual_fps:.1f} | Target: {target_fps}")
        draw_text(buffer, 0, 1,f"Angle: {angle}")
        render(buffer)
        elapsed = time.perf_counter() - start
        sleep_duration = max(0, target_duration - elapsed)
        time.sleep(sleep_duration)
        frame_duration = time.perf_counter() - start
        actual_fps = 1 / frame_duration
except KeyboardInterrupt:
    pass
finally:
    print(f"\033[{height + 1};1H\033[?25h", end="", flush=True)