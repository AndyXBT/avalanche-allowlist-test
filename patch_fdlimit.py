# Changes ONE constant in an official subnet-evm plugin: the fd limit it demands at startup (32768 -> 20000).
import re, subprocess, sys
p = sys.argv[1]
dis = subprocess.run(["objdump", "-d", "--no-show-raw-insn", p], capture_output=True, text=True, check=True).stdout.splitlines()
hits = []
for i, l in enumerate(dis):
    if "call" in l and "utils/ulimit.Set>" in l:
        hits += [int(x.split(":")[0], 16) for x in dis[i-8:i] if re.search(r"mov\s+\$0x8000,%eax", x)]
assert len(hits) == 1, f"expected one match, got {hits}"
d = bytearray(open(p, "rb").read()); off = hits[0] - 0x400000
assert d[off:off+5] == bytes.fromhex("b800800000"), "unexpected bytes"
d[off:off+5] = b"\xb8" + (20000).to_bytes(4, "little")
open(p, "wb").write(d); print("patched", p, "at", hex(hits[0]))
