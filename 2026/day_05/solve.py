import platform
import re
import subprocess
import time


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
    nums: set[int] = set()

    buttons = lines[0].split()
    q = [(0, 0)]

    while len(q) > 0:
        count, num = q.pop(0)
        if not pt2 and count > 3:
            continue
        if pt2 and num in nums:
            continue
        nums.add(num)

        if not pt2 and count == 3:
            continue

        for button in buttons:
            new_num = push_button(button, num)
            if new_num != num:
                q.append((count + 1, new_num))

    score = sum(nums)
    return score


def push_button(button: str, num: int) -> int:
    old_num = num

    if m := re.fullmatch(r"\[(\d+)\]", button):
        digit = m.group(1)
        num = int(f"{num}{digit}")
    elif m := re.fullmatch(r"\[\*(\d+)\]", button):
        digit = m.group(1)
        num = num * int(digit)
    elif m := re.fullmatch(r"\[/(\d+)\]", button):
        digit = m.group(1)
        num = num // int(digit)
    elif m := re.fullmatch(r"\[(\d+)->(\d+)\]", button):
        old, new = m.groups()
        num = int(str(num).replace(old, new))
    elif button == "[oct]":
        num = int(format(num, "o"))
    elif button == "[bksp]":
        num //= 10

    return num if num <= 9999 else old_num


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
