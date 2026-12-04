"""Print just the part of the skill you need: sections of SKILL.md and references/ by heading words.

  python <skill>/scripts/how.py decal offset       sections whose heading (or bold lead-in) has all the words
  python <skill>/scripts/how.py export --list      matching headings only, with file, line and size
  python <skill>/scripts/how.py --list             each file with its number of sections
  python <skill>/scripts/how.py --list --file keen-style   every heading in files whose path has this text

<skill> is the skill's folder; the script finds the skill from its own location, so any working folder works.
A section runs from its heading to the next heading of the same or higher level; a bold lead-in
("- **Decal offset** ..." or a paragraph starting "**Base section names ...**") runs to the end of its bullet or
paragraph. Where a heading and a smaller section inside it both match, only the smaller one prints. With no
heading match, it lists the sections whose own text has every word, so you can open the right one. Output stops
near --max tokens (default 1,600, about 6,400 characters, so with the note of what was left out it stays under
Cline's 8,000-character cut of a tool result). Python 3.8 or later, no Blender needed.
"""
import argparse, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = re.compile(r'^(#{1,4}) (.*?)\s*$')
BOLD = re.compile(r'^(\s*)(- |\d+\. )?\*\*(.+?)\*\*')


def skill_files(only=None):
    out = [os.path.join(ROOT, 'SKILL.md')]
    for dp, dn, fs in os.walk(os.path.join(ROOT, 'references')):
        dn.sort()
        out += [os.path.join(dp, f) for f in sorted(fs) if f.endswith('.md')]
    rel = lambda p: os.path.relpath(p, ROOT).replace('\\', '/')
    return [(rel(p), p) for p in out if not only or only.lower() in rel(p).lower()]


def sections(path):
    """Yield (line number, heading text, body lines) for headings and bold lead-ins."""
    lines = open(path, encoding='utf-8').read().splitlines()
    marks, fence = [], False
    for i, ln in enumerate(lines):
        if ln.startswith('```'):
            fence = not fence
        if fence:
            continue
        h = HEAD.match(ln)
        if h:
            marks.append((i, 'h', len(h.group(1)), h.group(2)))
            continue
        b = BOLD.match(ln)
        if b:
            marks.append((i, 'b' if b.group(2) else 'p', len(b.group(1)), b.group(3).rstrip('.:')))
    for k, (i, kind, level, title) in enumerate(marks):
        if kind == 'h':
            end = next((j for j, kd, lv, _ in marks[k + 1:] if kd == 'h' and lv <= level), len(lines))
        elif kind == 'p':  # a paragraph that opens with a bold lead-in: to the blank line or heading
            end = i + 1
            while end < len(lines) and lines[end].strip() and not HEAD.match(lines[end]):
                end += 1
        else:  # a bullet: its continuation lines and nested bullets
            end, j = len(lines), i + 1
            while j < len(lines):
                nxt = lines[j]
                indent = len(nxt) - len(nxt.lstrip())
                if HEAD.match(nxt) or (nxt.strip() and indent <= level and not nxt.startswith(' ' * (level + 1))):
                    break
                if not nxt.strip() and (j + 1 >= len(lines) or not lines[j + 1].startswith(' ' * (level + 1))):
                    break
                j += 1
            end = j
        yield i + 1, title, lines[i:end]


def words_in(text, words):
    t = text.lower()
    return all(w in t for w in words)


def innermost(found):
    """Drop a match that holds a smaller match of the same file (a part's title holds the whole part)."""
    return [f for f in found
            if not any(g is not f and g[0] == f[0] and f[1] < g[1] < f[1] + len(f[3]) for g in found)]


def main():
    for s in (sys.stdout, sys.stderr):  # reference text has arrows and Greek letters; a Windows pipe is cp1252
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('words', nargs='*')
    ap.add_argument('--list', action='store_true', help='list matching headings instead of printing them')
    ap.add_argument('--file', help='only files whose path contains this text')
    ap.add_argument('--max', type=int, default=1600, help='stop near this many tokens (characters / 4)')
    a = ap.parse_args()
    words = [w.lower() for w in a.words]
    if not words and not a.file:
        for rel, path in skill_files():
            n = sum(1 for _ in sections(path))
            print(f'{rel}  ({n} sections)')
        print('Rerun with heading words, or --list --file <name> for one file\'s headings.', file=sys.stderr)
        return 0
    found = []
    for rel, path in skill_files(a.file):
        for line, title, body in sections(path):
            if not words or words_in(title.replace('`', ''), words):
                found.append((rel, line, title, body))
    if a.list or not words:
        for rel, line, title, body in found:
            print(f'{rel}:{line}  {title}  ({len(chr(10).join(body)) // 4} tokens)')
        return 0 if found else 1
    if not found:
        scored = []
        for rel, path in skill_files(a.file):
            secs = list(sections(path))
            for line, title, body in secs:
                # a section's own text: its lines outside the smaller sections nested in it
                inner = {l2 + k for l2, _, b2 in secs if line < l2 < line + len(body) for k in range(len(b2))}
                own = '\n'.join(ln for k, ln in enumerate(body) if line + k not in inner).lower()
                has = [w for w in words if w in own]
                if has:
                    scored.append((len(has), rel, line, title, has))
        best = max((s[0] for s in scored), default=0)
        # every word, or failing that the most words (at least two, or the one word asked for)
        hits = [s for s in scored if s[0] == best and best >= min(2, len(words))]
        for n, rel, line, title, has in hits[:20]:
            print(f'{rel}:{line}  {title}' + ('' if n == len(words) else f'  (has: {" ".join(has)})'))
        if not hits:
            print(f'No section has two or more of: {" ".join(words)}. Try other words, or --list --file <name>.',
                  file=sys.stderr)
            return 1
        what = 'mention them' if best == len(words) else f'have {best} of the {len(words)} words'
        print(f'No heading has all of: {" ".join(words)}. {len(hits)} section(s) {what}'
              + (' (first 20 shown).' if len(hits) > 20 else '.') + ' Rerun with heading words from the list,'
              ' or open the file at that line.', file=sys.stderr)
        return 1 if not hits else 0
    budget, left = a.max * 4, []
    for rel, line, title, body in innermost(found):
        text = f'==> {rel}:{line}\n' + '\n'.join(body) + '\n'
        if len(text) > budget:
            left.append(f'{rel}:{line}  {title}  ({len(text) // 4} tokens)')
            continue
        print(text)
        budget -= len(text) + 1
    if left:
        print('Not printed, over what is left of --max: open the file at that line, add words, or raise --max:\n  '
              + '\n  '.join(left[:12]) + (f'\n  ... and {len(left) - 12} more' if len(left) > 12 else ''),
              file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
