import platform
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

    if pt2:
        lines = ["".join(lines)]

    for line in lines:
        score += iter_instructions(line)

    return score


def iter_instructions(barcode: str):
    for i_len in range(1, len(barcode) + 1):
        tmp_barcode = barcode
        while len(tmp_barcode) % i_len != 0:
            tmp_barcode = f"{tmp_barcode}?"

        if check_i_len(i_len, tmp_barcode):
            return i_len

    return 0


def check_i_len(i_len: int, barcode: str):
    count = len(barcode) // i_len
    for j in range(i_len):
        digit_set: set[str] = set()

        for i in range(count):
            idx = i * i_len + j
            char = barcode[idx]
            if char != "?":
                if len(digit_set) > 0 and char not in digit_set:
                    return False
                digit_set.add(char)

    return True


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
