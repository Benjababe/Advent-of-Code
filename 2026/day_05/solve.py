import math
import platform
import re
import subprocess
import time
from collections import deque
from collections.abc import Callable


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
    buttons = lines[0].split()
    btn_funcs = get_btn_funcs(buttons)

    seen: set[int] = set()
    q: deque[tuple[int, int]] = deque([(0, 0)])
    max_presses = math.inf if pt2 else 3

    while q:
        presses, num = q.popleft()
        if num in seen or presses > max_presses:
            continue
        seen.add(num)

        for func in btn_funcs:
            new_num = func(num)
            if new_num < 10000:
                q.append((presses + 1, new_num))

    return sum(seen)


def get_btn_funcs(buttons: list[str]):
    ops: list[Callable[[int], int]] = []

    for b in buttons:
        if m := re.fullmatch(r"\[(\d+)\]", b):
            d = m.group(1)
            ops.append(lambda n, d=d: int(f"{n}{d}"))
        elif m := re.fullmatch(r"\[\*(\d+)\]", b):
            d = int(m.group(1))
            ops.append(lambda n, d=d: n * d)
        elif m := re.fullmatch(r"\[/(\d+)\]", b):
            d = int(m.group(1))
            ops.append(lambda n, d=d: n // d)
        elif m := re.fullmatch(r"\[(\d+)->(\d+)\]", b):
            old, new = m.groups()
            ops.append(lambda n, old=old, new=new: int(str(n).replace(old, new)))
        elif b == "[oct]":
            ops.append(lambda n: int(format(n, "o")))
        elif b == "[bksp]":
            ops.append(lambda n: n // 10)

    return ops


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
