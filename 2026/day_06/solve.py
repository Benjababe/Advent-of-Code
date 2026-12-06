import math
import platform
import subprocess
import time
from collections import defaultdict


def format_time(sec: float) -> str:
    if sec < 0.001:
        return f"{sec * 1_000_000:.2f} microseconds"
    elif sec < 1:
        return f"{sec * 1000:.2f} milliseconds"
    else:
        return f"{sec:.2f} seconds"


def get_lines(filename: str):
    lines = []

    with open(filename, "r") as f:
        for line in f:
            lines.append(line.strip())

    return lines


def get_score(lines: list[str], pt2: bool) -> int:
    graph: dict[str, set[str]] = defaultdict(set)

    for line in lines:
        light, conn = line.split("-")
        for neighbour in conn.split(","):
            graph[light].add(neighbour)
            graph[neighbour].add(light)

    grid_len = int(math.sqrt(len(graph)))
    grid = [["" for _ in range(grid_len)] for _ in range(grid_len)]

    for light, neighbours in graph.items():
        if len(neighbours) == 2:
            grid[0][0] = light
            break

    drawn = set({grid[0][0]})
    sp_coords: dict[str, tuple[int, int]] = {}

    for y in range(grid_len):
        for x in range(grid_len):
            if x == 0 and y == 0:
                continue

            light = ""

            if x > 0 and y > 0:
                s1 = graph[grid[y - 1][x]]
                s2 = graph[grid[y][x - 1]]
                light = s1.intersection(s2).difference(drawn)
                light = next(iter(light))

            if x == 0 or y == 0:
                s = set()
                if x == 0:
                    s = graph[grid[y - 1][x]]
                if y == 0:
                    s = graph[grid[y][x - 1]]

                for li in s:
                    # sanity check for corner lights
                    if (
                        (x == 0 and y == 0)
                        or (x == 0 and y == grid_len - 1)
                        or (x == grid_len - 1 and y == 0)
                        or (x == grid_len - 1 and y == grid_len - 1)
                    ) and len(graph[li]) != 2:
                        continue

                    # sanity check for edge lights
                    if (
                        (x == 0 and 0 < y < grid_len - 1)
                        or (x == grid_len - 1 and 0 < y < grid_len - 1)
                        or (0 < x < grid_len - 1 and y == 0)
                        or (0 < x < grid_len - 1 and y == grid_len - 1)
                    ) and len(graph[li]) != 3:
                        continue

                    # do not redraw light
                    if li not in drawn:
                        light = li
                        break

            grid[y][x] = light
            drawn.add(light)

            if light in ["1", "2", "2026"]:
                sp_coords[light] = (x, y)

    if not pt2:
        return grid[grid_len // 2][grid_len // 2]
    else:
        (x1, y1), (x2, y2), (x, y) = (
            sp_coords["1"],
            sp_coords["2"],
            sp_coords["2026"],
        )

        # ensure rotation is correct
        dx, dy = x1 - x, y1 - y
        if (x1 - x2) != 47 - 29 or (y1 - y2) != 30 - 59:
            dx, dy = dy, dx

        return f"{47 - dx},{30 - dy}"


if __name__ == "__main__":
    lines = get_lines("input.txt")

    t1 = time.perf_counter()
    score_pt1 = get_score(lines, False)
    t2 = time.perf_counter()
    print(f"Score Pt1: {score_pt1}\tTime taken: {format_time(t2 - t1)}")

    t1 = time.perf_counter()
    score_pt2 = get_score(lines, True)
    t2 = time.perf_counter()
    print(f"Score Pt2: {score_pt2}\tTime taken: {format_time(t2 - t1)}")

    # Remove if unnecessary
    if platform.system() == "Windows":
        subprocess.run("clip", text=True, input=str(score_pt1), check=True)
    elif platform.system() == "Darwin":
        subprocess.run("pbcopy", text=True, input=str(score_pt1), check=True)
    elif platform.system() == "Linux":
        subprocess.run(
            "xclip -selection clipboard",
            text=True,
            input=str(score_pt1),
            shell=True,
            check=True,
        )
    print(f"{score_pt1} copied to the clipboard")
