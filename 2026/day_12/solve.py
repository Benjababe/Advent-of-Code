import heapq
import platform
import re
import subprocess
import time
from collections import deque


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


def parse_rooms(text: str) -> dict[str, dict]:
    rooms: dict[str, dict] = {}
    for block in re.split(r'\n(?=Room ")', text.strip()):
        rows = [row for row in (line.strip() for line in block.splitlines()) if row]
        name = re.match(r'Room "(.)":', rows[0]).group(1)
        size = len(rows[1])
        rooms[name] = {
            "recursive": [list(row) for row in rows[1 : 1 + size]],
            "base": [list(row) for row in rows[1 + size : 1 + 2 * size]],
            "size": size,
        }
    return rooms


def door_cell(size: int, door: int) -> tuple[int, int]:
    mid = size // 2
    # door: 0=N, 1=S, 2=W, 3=E
    return {0: (0, mid), 1: (size - 1, mid), 2: (mid, 0), 3: (mid, size - 1)}[door]


def base_dists(room: dict) -> dict[tuple[int, int], int]:
    base_grid, size = room["base"], room["size"]
    door_dists: dict[tuple[int, int], int] = {}
    for src_door in range(4):
        start_cell = door_cell(size, src_door)
        cell_dist = {start_cell: 0}
        queue = deque([start_cell])
        while queue:
            row, col = queue.popleft()
            for d_row, d_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                next_row, next_col = row + d_row, col + d_col
                if (
                    0 <= next_row < size
                    and 0 <= next_col < size
                    and base_grid[next_row][next_col] == "."
                    and (next_row, next_col) not in cell_dist
                ):
                    cell_dist[(next_row, next_col)] = cell_dist[(row, col)] + 1
                    queue.append((next_row, next_col))
        for dst_door in range(4):
            if dst_door != src_door:
                target_cell = door_cell(size, dst_door)
                if target_cell in cell_dist:
                    door_dists[(src_door, dst_door)] = cell_dist[target_cell]
    return door_dists


def compose_level(
    rooms: dict[str, dict], prev_dists: dict[str, dict[tuple[int, int], int]]
) -> dict[str, dict[tuple[int, int], int]]:
    new_dists: dict[str, dict[tuple[int, int], int]] = {}
    for name, room in rooms.items():
        rec_map, size = room["recursive"], room["size"]

        outer_doors = {
            0: (0, size // 2, 0),
            1: (size - 1, size // 2, 1),
            2: (size // 2, 0, 2),
            3: (size // 2, size - 1, 3),
        }

        def neighbors(node, rec_map=rec_map, size=size, prev_dists=prev_dists):
            row, col, door = node
            sub_dists = prev_dists[rec_map[row][col]]
            for dst_door in range(4):
                if dst_door != door and (door, dst_door) in sub_dists:
                    yield (row, col, dst_door), sub_dists[(door, dst_door)]
            if door == 3 and col + 1 < size:
                yield (row, col + 1, 2), 1
            if door == 2 and col - 1 >= 0:
                yield (row, col - 1, 3), 1
            if door == 1 and row + 1 < size:
                yield (row + 1, col, 0), 1
            if door == 0 and row - 1 >= 0:
                yield (row - 1, col, 1), 1

        room_dists: dict[tuple[int, int], int] = {}
        for start_door in range(4):
            start_node = outer_doors[start_door]
            best_dist = {start_node: 0}
            heap = [(0, start_node)]
            while heap:
                cost, node = heapq.heappop(heap)
                if cost > best_dist.get(node, float("inf")):
                    continue
                for neighbor, weight in neighbors(node):
                    new_cost = cost + weight
                    if new_cost < best_dist.get(neighbor, float("inf")):
                        best_dist[neighbor] = new_cost
                        heapq.heappush(heap, (new_cost, neighbor))
            for end_door in range(4):
                if end_door != start_door and outer_doors[end_door] in best_dist:
                    room_dists[(start_door, end_door)] = best_dist[
                        outer_doors[end_door]
                    ]
        new_dists[name] = room_dists
    return new_dists


def get_score(lines: list[str], expansions: int = 8) -> int:
    rooms = parse_rooms("\n".join(lines))
    door_dists = {name: base_dists(room) for name, room in rooms.items()}
    for _ in range(expansions + 1):
        door_dists = compose_level(rooms, door_dists)
    return door_dists["T"].get((2, 3), -1)  # left -> right


if __name__ == "__main__":
    lines = get_lines("input.txt")

    start_time = time.perf_counter()
    score_pt1 = get_score(lines)
    end_time = time.perf_counter()
    print(f"Score Pt1: {score_pt1}\tTime taken: {format_time(end_time - start_time)}")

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
