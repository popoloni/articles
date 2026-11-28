"""Proposed Loop 2 v2 check: lint the failure messages of the acceptance suite.

Rule: when an assertion compares a state field, its message must name that field, because the executor sees only the
message (the suite is hidden). The two natural escalations of Phase 3 (AC-14.2: the message says "the speed" while the
test reads `endless.glitchSpeed`) and run A's escalation (AC-15.3: the message omitted a precondition) are this defect.
Static and deterministic: for each eq(...)/near(...) call whose first argument ends in a property access (s.x.y), the
last property name must appear in the message text. Usage: python3 verification/feedback_lint.py <acceptance dir>
"""
import json, re, sys
from pathlib import Path


def split_args(src: str, start: int):
    """Arguments of the call whose '(' is at src[start]; returns (args, end index)."""
    depth, args, cur, i, q = 0, [], '', start, None
    while i < len(src):
        ch = src[i]
        if q:
            cur += ch
            if ch == '\\':
                cur += src[i + 1]; i += 1
            elif ch == q:
                q = None
        elif ch in '\'"`':
            q = ch; cur += ch
        elif ch in '([{':
            depth += 1
            if depth > 1:
                cur += ch
        elif ch in ')]}':
            depth -= 1
            if depth == 0:
                args.append(cur.strip()); return args, i
            cur += ch
        elif ch == ',' and depth == 1:
            args.append(cur.strip()); cur = ''
        else:
            cur += ch
        i += 1
    return args, i


def lint(d: Path) -> dict:
    out = {'checked': 0, 'violations': []}
    for f in sorted(d.glob('m*.mjs')):
        src = f.read_text(encoding='utf-8')
        cur_ac = None
        for m in re.finditer(r"id: '(AC-\d+\.\d+)'|\b(eq|near)\(", src):
            if m.group(1):
                cur_ac = m.group(1); continue
            args, _ = split_args(src, m.end() - 1)
            if len(args) < 3:
                continue
            target, msg = args[0], args[-1]
            fields = re.findall(r'\.([A-Za-z_]\w*)', re.sub(r'\[[^\]]*\]', '', target))
            if not fields or target.startswith('[') or re.search(r"[-+*/]|\.(map|slice|filter|trim|getItem)\(|=>", target):
                continue  # a computed value or a local array: no single field to name
            if re.fullmatch(r"'[^']*'|\"[^\"]*\"", args[1].strip()) and fields[-1] in ('phase', 'state', 'dir', 'nextDir', 'type'):
                continue  # an enumerated value such as 'dying' names itself in "expected 'dying', got 'playing'"
            out['checked'] += 1
            field = fields[-1]
            if field in ('length',) and len(fields) > 1:
                field = fields[-2]
            if not re.search(r'\b' + re.escape(field) + r'\b', msg, re.I):
                line = src.count('\n', 0, m.start()) + 1
                out['violations'].append({'file': f.name, 'line': line, 'ac': cur_ac, 'reads': target, 'message': msg[:140]})
    return out


if __name__ == '__main__':
    r = lint(Path(sys.argv[1]))
    print(json.dumps({'checked': r['checked'], 'violations': len(r['violations'])}))
    for v in r['violations']:
        print(f"{v['ac']} {v['file']}:{v['line']} reads {v['reads']} message {v['message']}")
