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
    score = 0

    pos_map = {}
    count_map = defaultdict(lambda: 0)
    for i, char in enumerate("roygbv"):
        pos_map[char] = i

    pos = 0
    program = lines[0]

    if pt2:
        for char in program:
            count_map[char] += 1

        for char, count in count_map.items():
            score += count * 6

        return score - len(count_map)

    for char in program:
        new_pos = pos_map[char]
        if pos == new_pos:
            score += len(pos_map)
        else:
            score += new_pos - pos + (6 if new_pos < pos else 0)
            pos = new_pos

    return score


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
