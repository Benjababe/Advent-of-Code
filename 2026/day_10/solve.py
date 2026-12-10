import heapq
import platform
import subprocess
import time
from collections import defaultdict, deque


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
    score = 1

    regions = [
        [[cell for cell in row] for row in r.split()]
        for r in "\n".join(lines).split("\n\n")
    ]

    for region in regions:
        score *= score_region_pt1(region) if not pt2 else score_region_pt2(region)

    return score


def score_region_pt1(region: list[list[str]]) -> int:
    score = 0

    q: deque[tuple[int, int, int]] = deque([])
    shelters: set[tuple[int, int]] = set()
    for y in range(len(region)):
        for x in range(len(region[y])):
            if region[y][x] == "@":
                q.append((x, y, 0))
            elif region[y][x] == "S":
                shelters.add((x, y))

    visited: set[tuple[int, int, int]] = set()
    while len(q) > 0:
        x, y, steps = q.popleft()
        if (x, y) in visited:
            continue
        visited.add((x, y))

        if (x, y) in shelters:
            score += steps

        steps += 1
        if region[y][x - 1] != "#":
            q.append((x - 1, y, steps))
        if region[y][x + 1] != "#":
            q.append((x + 1, y, steps))
        if region[y - 1][x] != "#":
            q.append((x, y - 1, steps))
        if region[y + 1][x] != "#":
            q.append((x, y + 1, steps))

    return score


# Returns the distance of the furthest robot from its shelter
def heuristic(
    state: tuple[tuple[int, int], ...], dist: dict[tuple[int, int], int]
) -> int:
    return max([dist.get(p, 10**9) for p in state])


def score_region_pt2(region: list[list[str]]) -> int:
    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()
    for y in range(len(region)):
        for x in range(len(region[y])):
            if region[y][x] == "@":
                robots.append((x, y))
            elif region[y][x] == "S":
                shelters.add((x, y))

    dirs = {"L": (-1, 0), "R": (1, 0), "U": (0, -1), "D": (0, 1)}

    # Distance from every tile to its nearest shelter
    dist = {s: 0 for s in shelters}
    bq = deque(shelters)
    while bq:
        x, y = bq.popleft()
        for dx, dy in dirs.values():
            n = (x + dx, y + dy)
            if region[n[1]][n[0]] != "#" and n not in dist:
                dist[n] = dist[(x, y)] + 1
                bq.append(n)

    # For each direction: where a robot on (x, y) ends up (stays put if blocked)
    nxt: defaultdict[dict[tuple[int, int], tuple[int, int]]] = defaultdict(dict)
    for dir, (dx, dy) in dirs.items():
        for y in range(len(region)):
            for x in range(len(region[y])):
                if region[y][x] == "#":
                    continue

                nx, ny = x + dx, y + dy
                nxt[dir][(x, y)] = (nx, ny) if region[ny][nx] != "#" else (x, y)

    start_state = tuple(robots)
    # Heap entries: (steps + heuristic, -steps, state). -steps breaks ties
    # toward states that are further along.
    q = [(heuristic(start_state, dist), 0, start_state)]
    visited: set[tuple[tuple[int, int], ...]] = set()
    while len(q) > 0:
        _, neg_steps, state = heapq.heappop(q)
        if state in visited:
            continue
        visited.add(state)

        steps = -neg_steps

        for m in nxt.values():
            new_state = tuple([m[p] for p in state])

            if new_state == state or new_state in visited:
                continue

            h = heuristic(new_state, dist)
            if h == 0:  # If heuristic is 0, all robots must've reached their shelter
                return steps + 1
            elif h == 10**9:  # some robot can't reach any shelter
                continue

            heapq.heappush(q, (steps + 1 + h, -(steps + 1), new_state))

    raise ValueError("No solution found for region")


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
