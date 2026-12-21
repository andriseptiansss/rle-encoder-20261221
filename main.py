import os
import sys

# Prebuilt "letter+count" pieces for the counts that turn up most.
# Building this table is 26*65 small bytes objects, well under a
# millisecond, and it saves formatting a count for nearly every run.
TABLE = [None] * 128
for _c in range(97, 123):
    TABLE[_c] = [bytes([_c]) + str(_i).encode() for _i in range(65)]


def encode(data):
    data = data.strip()
    if not data:
        return b"\n"
    n = len(data)
    if n > 1000:
        # Two shapes are worth catching before the main loop, and
        # both checks run in C. A line that is one short pattern of
        # distinct letters repeated (ababab..., or the alphabet over
        # and over) has every run of length 1, so its encoding is
        # the pattern with a 1 after each letter, repeated. The
        # pattern is only trusted after it matches a sample and
        # then the whole line, so a line that merely starts that
        # way still goes through the loop below.
        period = data.find(data[:1], 1, 65)
        if period > 1:
            pattern = data[:period]
            if (len(set(pattern)) == period
                    and pattern[-1] != pattern[0]
                    and data[:4096] == (pattern * (4096 // period + 1))[:4096]
                    and data == (pattern * (n // period + 1))[:n]):
                unit = bytearray(2 * period)
                unit[::2] = pattern
                unit[1::2] = b"1" * period
                unit = bytes(unit)
                return unit * (n // period) + unit[:2 * (n % period)] + b"\n"
        # One run for the whole line.
        if data[:32] == data[:1] * 32 and data.count(data[:1]) == n:
            return data[:1] + str(n).encode() + b"\n"
    out = []
    append = out.append
    prev = data[0]
    count = 1
    pieces = TABLE[prev]
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            append(pieces[count] if count < 65
                   else bytes([prev]) + str(count).encode())
            prev = c
            count = 1
            pieces = TABLE[c]
    append(pieces[count] if count < 65
           else bytes([prev]) + str(count).encode())
    return b"".join(out) + b"\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as fh:
            fh.write(encode(data))
    else:
        sys.stdout.buffer.write(encode(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
