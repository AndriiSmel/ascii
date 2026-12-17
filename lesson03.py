import time
import shutil
import math

WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 80, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
LIGHT_GREEN = (180, 255, 180)

DENSITY_RAMP = " .:-=+*#%@"


def create_buffer(width, height, color=WHITE):
    buffer = []
    cell = (" ", color)

    for _ in range(height):
        buffer.append([cell] * width)

    return buffer


def render(buffer):
    rows = []

    for row in buffer:
        row_string = ""
        current_color = None

        for char, color in row:
            if current_color != color:
                current_color = color
                row_string += rgb(color) + char
            else:
                row_string += char

        rows.append(row_string + "\033[0m")

    print("\033[H" + "\n".join(rows), end="", flush=True)


def draw(buffer, x, y, char, color=WHITE):
    if 0 <= y < len(buffer) and 0 <= x < len(buffer[0]):
        buffer[y][x] = (char, color)


def lerp(start, end, t):
    return start + (end - start) * t


def lerp_color(start, end, t):
    r = round(lerp(start[0], end[0], t))
    g = round(lerp(start[1], end[1], t))
    b = round(lerp(start[2], end[2], t))

    return (r, g, b)


def brightness_to_char(brightness, ramp=DENSITY_RAMP):
    brightness = max(0, min(1, brightness))
    return ramp[round(brightness * (len(ramp) - 1))]


def pulse(elapsed, frequency=1.0):
    return (math.sin(2 * math.pi * frequency * elapsed) + 1) / 2


def get_dimensions():
    width, height = shutil.get_terminal_size()

    return max(1, width - 1), max(1, height - 3)


def draw_text(buffer, x, y, text, color=WHITE):
    for i, char in enumerate(text):
        draw(buffer, x + i, y, char, color)


def rgb(color):
    r, g, b = color

    return f"\033[38;2;{r};{g};{b}m"


def draw_horizontal(buffer, x1, x2, y, char, color=WHITE):
    start = min(x1, x2)
    end = max(x1, x2)

    for x in range(start, end + 1):
        draw(buffer, x, y, char, color)


def draw_vertical(buffer, x, y1, y2, char, color=WHITE):
    start = min(y1, y2)
    end = max(y1, y2)

    for y in range(start, end + 1):
        draw(buffer, x, y, char, color)


def draw_rectangle(
    buffer, x1, y1, x2, y2,
    char, filled=False, color=WHITE
):
    if filled:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            draw_horizontal(buffer, x1, x2, y, char, color)
    else:
        draw_horizontal(buffer, x1, x2, y1, char, color)
        draw_horizontal(buffer, x1, x2, y2, char, color)
        draw_vertical(buffer, x1, y1, y2, char, color)
        draw_vertical(buffer, x2, y1, y2, char, color)


def draw_line(
    buffer, x1, y1, x2, y2,
    char, color=WHITE, *, end_color=None
):
    dx = x2 - x1
    dy = y2 - y1

    steps = max(abs(dx), abs(dy))

    if steps == 0:
        draw(buffer, x1, y1, char, color)
        return

    for step in range(steps + 1):
        t = step / steps

        x = math.floor(lerp(x1, x2, t) + 0.5)
        y = math.floor(lerp(y1, y2, t) + 0.5)

        cell_color = (
            lerp_color(color, end_color, t)
            if end_color is not None
            else color
        )

        draw(buffer, x, y, char, cell_color)


def draw_circle(
    buffer, cx, cy, radius,
    char="@", aspect=2.0, filled=False, color=WHITE,
    *, end_color=None, shaded=False
):
    if radius == 0:
        draw(
            buffer, cx, cy,
            brightness_to_char(1.0) if shaded else char,
            color
        )
        return

    horizontal_radius = math.ceil(radius * aspect)

    if filled:
        for x in range(
            cx - horizontal_radius,
            cx + horizontal_radius + 1
        ):
            for y in range(cy - radius, cy + radius + 1):

                distance = math.sqrt(
                    ((x - cx) / aspect) ** 2
                    + (y - cy) ** 2
                )

                if distance <= radius:
                    t = distance / radius

                    if end_color is not None:
                        cell_color = lerp_color(color, end_color, t)
                    else:
                        cell_color = color

                    cell_char = (
                        brightness_to_char(1 - t)
                        if shaded
                        else char
                    )

                    draw(buffer, x, y, cell_char, cell_color)

    else:
        for degrees in range(360):
            angle = math.radians(degrees)

            x = cx + radius * aspect * math.cos(angle)
            y = cy + radius * math.sin(angle)

            draw(buffer, round(x), round(y), char, color)


def build_static_radar(width, height, aspect):
    radius = int(
        min(width / (2 * aspect), height / 2) * 0.8
    )
    cx = width // 2
    cy = height // 2
    horizontal_radius = round(radius * aspect)

    static_buffer = create_buffer(width, height)

    draw_horizontal(
        static_buffer,
        cx - horizontal_radius,
        cx + horizontal_radius,
        cy, "-", DARK_GREEN
    )

    draw_vertical(
        static_buffer,
        cx,
        cy - radius,
        cy + radius,
        "|", DARK_GREEN
    )

    draw_circle(
        static_buffer, cx, cy, radius,
        "-", aspect, color=DARK_GREEN
    )

    draw_circle(
        static_buffer, cx, cy, radius * 2 // 3,
        "-", aspect, color=DARK_GREEN
    )

    draw_circle(
        static_buffer, cx, cy, radius // 3,
        "-", aspect, color=DARK_GREEN
    )

    draw(static_buffer, cx, cy, "O", WHITE)

    static_cells = []
    for y, row in enumerate(static_buffer):
        for x, (char, color) in enumerate(row):
            if char != " ":
                static_cells.append((x, y, char, color))

    return radius, cx, cy, static_cells


# Animation

try:
    width = height = 0
    radius = cx = cy = 0
    static_cells = []

    print("\033[2J\033[H", end="", flush=True)
    print("\033[?25l", end="", flush=True)

    # Configuration

    target_fps = 120
    target_duration = 1 / target_fps
    actual_fps = 0

    aspect = 2.0
    angle = 0

    rotation_speed = 120
    trail_length = 60
    trail_step = 1
    trail_falloff = 0.5

    TRAIL_END_COLOR = (0, 10, 0)

    targets = [
        (0.3, 0.4, 3, 1.0),
        (-0.5, 0.2, 2, 1.5),
        (0.4, -0.5, 3, 0.7),
        (-0.2, -0.6, 2, 2.0)
    ]

    # Performance measurements

    buffer_creation_time = 0
    geometry_time = 0
    scanner_time = 0
    targets_time = 0
    render_time = 0
    processing_time = 0

    animation_start = time.perf_counter()

    trail_colors = {}
    trail_trig = {}


    for offset in range(trail_length, 0, -trail_step):
        trail_t = offset / trail_length
        trail_brightness = (1 - trail_t) ** trail_falloff
        trail_colors[offset] = lerp_color(
            TRAIL_END_COLOR, GREEN, trail_brightness
        )

        delta_rad = math.radians(offset)
        trail_trig[offset] = (
            math.cos(delta_rad),
            math.sin(delta_rad)
        )


    while True:
        start = time.perf_counter()
        animation_elapsed = start - animation_start

        # Terminal resize detection

        new_width, new_height = get_dimensions()

        if new_width != width or new_height != height:
            width = new_width
            height = new_height
            radius, cx, cy, static_cells = build_static_radar(
                width, height, aspect
            )

            print("\033[2J\033[H", end="", flush=True)

        # 1. Buffer creation

        buffer_start = time.perf_counter()

        buffer = create_buffer(width, height)

        buffer_creation_time = time.perf_counter() - buffer_start

        # 2. Static geometry

        geometry_start = time.perf_counter()

        for x, y, char, color in static_cells:
            draw(buffer, x, y, char, color)

        geometry_time = time.perf_counter() - geometry_start

        # 3. Scanner and fading trail

        scanner_start = time.perf_counter()

        angle = (rotation_speed * animation_elapsed) % 360
        angle_rad = math.radians(angle)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        x = cx + radius * aspect * cos_a
        y = cy + radius * sin_a

        for offset in range(trail_length, 0, -trail_step):
            cos_d, sin_d = trail_trig[offset]
            trail_cos = cos_a * cos_d + sin_a * sin_d
            trail_sin = sin_a * cos_d - cos_a * sin_d

            trail_x = cx + radius * aspect * trail_cos
            trail_y = cy + radius * trail_sin

            draw_line(
                buffer, cx, cy,
                round(trail_x), round(trail_y),
                "*", trail_colors[offset]
            )


        draw_line(
            buffer, cx, cy,
            round(x), round(y),
            "*", GREEN
        )
        
        draw(buffer, cx, cy, "0", GREEN)

        scanner_time = time.perf_counter() - scanner_start

        # 4. Glowing targets

        targets_start = time.perf_counter()

        for relative_x, relative_y, target_radius, target_frequency in targets:

            target_x = cx + round(relative_x * radius * aspect)
            target_y = cy + round(relative_y * radius)

            target_brightness = pulse(
                animation_elapsed,
                frequency=target_frequency
            )

            halo_color = lerp_color(
                (0, 30, 0),
                GREEN,
                target_brightness
            )

            core_color = lerp_color(
                DARK_GREEN,
                LIGHT_GREEN,
                target_brightness
            )

            draw_circle(
                buffer,
                target_x,
                target_y,
                target_radius,
                "@",
                aspect,
                filled=True,
                color=halo_color,
                end_color=BLACK,
                shaded=True
            )

            draw(
                buffer,
                target_x,
                target_y,
                "@",
                core_color
            )

        targets_time = time.perf_counter() - targets_start

        # Performance statistics

        draw_text(
            buffer, 0, 0,
            f"FPS: {actual_fps:.1f} | Target: {target_fps}"
        )

        draw_text(
            buffer, 0, 1,
            f"Angle: {angle:.1f}"
        )

        draw_text(
            buffer, 0, 2,
            f"Targets: {len(targets)}"
        )

        draw_text(
            buffer, 0, 4,
            f"Buffer:     {buffer_creation_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 5,
            f"Geometry:   {geometry_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 6,
            f"Scanner:    {scanner_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 7,
            f"Targets:    {targets_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 8,
            f"Render:     {render_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 10,
            f"Processing: {processing_time * 1000:7.3f} ms"
        )

        draw_text(
            buffer, 0, 11,
            f"Budget:     {target_duration * 1000:7.3f} ms"
        )

        # 5. Terminal rendering

        render_start = time.perf_counter()

        render(buffer)

        render_time = time.perf_counter() - render_start

        # Total processing time, excluding sleep

        processing_time = time.perf_counter() - start

        # Frame rate management

        sleep_duration = max(
            0,
            target_duration - processing_time
        )

        time.sleep(sleep_duration)

        frame_duration = time.perf_counter() - start

        actual_fps = 1 / frame_duration

except KeyboardInterrupt:
    pass

finally:
    print(
        f"\033[0m\033[{height + 1};1H\033[?25h",
        end="",
        flush=True
    )