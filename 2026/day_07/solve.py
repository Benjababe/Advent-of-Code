import platform
import re
import subprocess
import time
from collections import deque
from enum import Enum


class LocInfoType(Enum):
    DECLARE = 1
    RELATIVE = 2
    BETWEEN = 3
    BETWEEN_REV_L = 4
    BETWEEN_REV_R = 5


class LocInfo:
    type: LocInfoType
    loc: str
    dec_coord: tuple[int, int]
    rel_offset: tuple[int, int]
    rel_loc: str
    btwn_locs: tuple[str, str]

    def __init__(
        self,
        loc_type: LocInfoType,
        loc: str,
        dec_coord: tuple[int, int] | None = None,
        rel_offset: tuple[int, int] | None = None,
        rel_loc: str | None = None,
        btwn_locs: tuple[str, str] | None = None,
    ) -> None:
        self.type = loc_type
        self.loc = loc
        self.dec_coord = dec_coord
        self.rel_offset = rel_offset
        self.rel_loc = rel_loc
        self.btwn_locs = btwn_locs

    @classmethod
    def declare(cls, loc: str, coord: tuple[int, int]) -> "LocInfo":
        return cls(LocInfoType.DECLARE, loc, dec_coord=coord)

    @classmethod
    def relative(cls, loc: str, offset: tuple[int, int], rel_loc: str) -> "LocInfo":
        return cls(LocInfoType.RELATIVE, loc, rel_offset=offset, rel_loc=rel_loc)

    @classmethod
    def between(cls, loc: str, locs: tuple[str, str]) -> "LocInfo":
        return cls(LocInfoType.BETWEEN, loc, btwn_locs=locs)

    @classmethod
    def between_rv_l(cls, loc: str, locs: tuple[str, str]) -> "LocInfo":
        return cls(LocInfoType.BETWEEN_REV_L, loc, btwn_locs=locs)

    @classmethod
    def between_rv_r(cls, loc: str, locs: tuple[str, str]) -> "LocInfo":
        return cls(LocInfoType.BETWEEN_REV_R, loc, btwn_locs=locs)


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
    target = "SHOVEL" if not pt2 else "X"
    locations: dict[str, tuple[int, int]] = {}

    d: deque[LocInfo] = deque()
    for line in lines:
        loc_info = parse_line(line)

        if len(loc_info) == 1 and loc_info[0].type == LocInfoType.DECLARE:
            locations[loc_info[0].loc] = loc_info[0].dec_coord
            continue

        if loc_info is not None:
            d.extend(loc_info)

    while True:
        init_len = len(d)

        new_d: deque[LocInfo] = deque()
        while len(d) > 0:
            if not pt2 and target in locations:
                break

            loc_info = d.popleft()
            if loc_info.loc in locations:
                continue

            if loc_info.type == LocInfoType.RELATIVE:
                if loc_info.rel_loc not in locations:
                    new_d.append(loc_info)
                    continue

                rx, ry = locations[loc_info.rel_loc]
                dx, dy = loc_info.rel_offset
                locations[loc_info.loc] = (rx + dx, ry + dy)

            if loc_info.type == LocInfoType.BETWEEN:
                btwn1, btwn2 = loc_info.btwn_locs
                if btwn1 not in locations or btwn2 not in locations:
                    new_d.append(loc_info)
                    continue

                x1, y1 = locations[btwn1]
                x2, y2 = locations[btwn2]
                locations[loc_info.loc] = ((x1 + x2) // 2, (y1 + y2) // 2)

            if loc_info.type == LocInfoType.BETWEEN_REV_L:
                btwn1, btwn2 = loc_info.btwn_locs
                if loc_info.loc not in locations or btwn2 not in locations:
                    new_d.append(loc_info)
                    continue

                x1, y1 = locations[loc_info.loc]
                x2, y2 = locations[btwn2]
                locations[btwn1] = (2 * x1 - x2, 2 * y1 - y2)

            if loc_info.type == LocInfoType.BETWEEN_REV_R:
                btwn1, btwn2 = loc_info.btwn_locs
                if loc_info.loc not in locations or btwn1 not in locations:
                    new_d.append(loc_info)
                    continue

                x1, y1 = locations[btwn1]
                x2, y2 = locations[loc_info.loc]
                locations[btwn2] = (2 * x2 - x1, 2 * y2 - y1)

        # stop if no new locations are being added in each iteration
        post_len = len(new_d)
        if init_len == post_len:
            break
        else:
            d = new_d

    target_loc = locations[target]
    return f"{target_loc[0]},{target_loc[1]}"


def parse_line(line: str) -> list[LocInfo] | None:

    if m := re.fullmatch(r"^(\w+) is at (\d+),(\d+)$", line):
        loc, x, y = m.groups()
        return [LocInfo.declare(loc, (int(x), int(y)))]

    elif m := re.fullmatch(r"^(\w+) is ([+-]{1}\d+),([+-]{1}\d+) from (\w+)$", line):
        loc, x, y, rel_loc = m.groups()
        return [
            LocInfo.relative(loc, (int(x), int(y)), rel_loc),
            LocInfo.relative(rel_loc, (-int(x), -int(y)), loc),
        ]

    elif m := re.fullmatch(r"^(\w+) is between (\w+) and (\w+)$", line):
        loc, btwn_l, btwn_r = m.groups()
        return [
            LocInfo.between(loc, (btwn_l, btwn_r)),
            LocInfo.between_rv_l(loc, (btwn_l, btwn_r)),
            LocInfo.between_rv_r(loc, (btwn_l, btwn_r)),
        ]

    return None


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
