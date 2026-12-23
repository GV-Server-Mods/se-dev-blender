"""Rename a shipped model inside its .mwm files, geometry byte for byte unchanged. Plain Python:

    python mwm_rename.py <src folder> <dst folder> <old name> <new name>

Writes every .mwm of the source folder to the destination with the old name replaced in its file name and in the
strings that name models: LOD paths, dummy names and their subpart `file` links, bone names, a stub's geometry path.
Stops if the old name sits anywhere else (a material, a texture path): renaming those would break the look. Renaming
the result back must give the shipped files byte for byte. Change the SBC and definition paths yourself.
"""
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mwm_normals_vs_vanilla import r7  # noqa: E402

# How the game's MyModelImporter reads the sections holding names, after the tag name: an int count, then per entry
# "s" a string, "D" an int count of string pairs, a number of bytes to keep. GeometryDataAsset is one bare string.
LAYOUT = {b"LODs": (4, "s", "s"), b"Dummies": ("s", 64, "D"), b"Bones": ("s", 68)}


class UnknownName(ValueError):
    """The old name sits where a rename would break the model, or a section doesn't have the layout known here."""


def w7(n):
    out = bytearray()
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def string(b, p):
    n, p = r7(b, p)
    return b[p:p + n], p + n


class Section:
    """One tagged section, copied from start to end with the old name replaced in its strings."""

    def __init__(self, data, old, new):
        self.data, self.old, self.new = data, old, new
        self.tag, self.pos = string(data, 0)
        self.out, self.count = bytearray(data[:self.pos]), 0

    def text(self):
        t, self.pos = string(self.data, self.pos)
        self.count += self.old in t
        t = t.replace(self.old, self.new)
        self.out += w7(len(t)) + t

    def raw(self, n):
        self.out += self.data[self.pos:self.pos + n]
        self.pos += n

    def number(self):
        self.raw(4)
        return struct.unpack_from("<i", self.data, self.pos - 4)[0]

    def part(self, kind):
        if kind == "s":
            self.text()
        elif kind == "D":
            for _ in range(2 * self.number()):
                self.text()
        else:
            self.raw(kind)

    def rename(self):
        """-> (new bytes, strings changed)"""
        if self.old not in self.data:
            return self.data, 0
        name = self.tag.decode("utf-8", "replace")
        if self.tag == b"GeometryDataAsset":
            self.text()
        elif self.tag in LAYOUT:
            for kind in [k for _ in range(self.number()) for k in LAYOUT[self.tag]]:
                self.part(kind)
        else:
            raise UnknownName("section %s holds the name (a material or texture?)" % name)
        if self.pos != len(self.data):
            raise UnknownName("section %s: %d bytes left over" % (name, len(self.data) - self.pos))
        return bytes(self.out), self.count


def rename(b, old, new):
    """-> (the file's bytes with the name replaced and the tag index recomputed, strings changed)"""
    old, new = old.encode(), new.encode()
    p = string(b, 0)[1]
    p, lines = p + 4, struct.unpack_from("<i", b, p)[0]
    for _ in range(lines):
        p = string(b, p)[1]
    if old in b[:p]:
        raise UnknownName("the file header holds the name")
    p, n = p + 4, struct.unpack_from("<i", b, p)[0]
    entries = []                                        # (section start, where the index stores it)
    for _ in range(n):
        p = string(b, p)[1]
        entries.append((struct.unpack_from("<i", b, p)[0], p))
        p += 4
    entries.sort()
    if entries[0][0] < p:
        raise UnknownName("a section starts inside the index")
    out, total = bytearray(b[:entries[0][0]]), 0
    for (start, slot), end in zip(entries, [e[0] for e in entries[1:]] + [len(b)]):
        struct.pack_into("<i", out, slot, len(out))
        data, count = Section(b[start:end], old, new).rename()
        out += data
        total += count
    return bytes(out), total


def main(src, dst, old, new):
    files = sorted(glob.glob(os.path.join(glob.escape(src), "*.mwm")))
    if not files:
        sys.exit("no .mwm files in " + src)
    done = []
    for f in files:
        with open(f, "rb") as h:
            try:
                done.append((os.path.basename(f), *rename(h.read(), old, new)))
            except UnknownName as e:
                sys.exit("STOPPED, nothing written: %s: %s" % (os.path.basename(f), e))
    os.makedirs(dst, exist_ok=True)
    for name, data, total in done:
        with open(os.path.join(dst, name.replace(old, new)), "wb") as h:
            h.write(data)
        print("%-40s %d name(s) rewritten" % (name.replace(old, new), total))


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
