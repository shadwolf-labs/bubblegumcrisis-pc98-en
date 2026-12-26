"""Decompiler for the script files: follows the code from its start and every jump, so texts are found exactly."""
import text
# how many expressions each command takes (read from its handler in the program); expressions end with 40h
ARGS = {0xC6: 2, 0xC7: 2, 0xC8: 4, 0xC9: 4, 0xCA: 1, 0xCB: 1, 0xCC: 5, 0xCD: 5, 0xCE: 6, 0xCF: 4, 0xD0: 2, 0xD1: 1, 0xD2: 2,
        0xD3: 4, 0xD4: 1, 0xD5: 2, 0xD6: 0, 0xD7: 3, 0xD8: 2, 0xD9: 0, 0xDA: 1, 0xC1: 0, 0xC3: 0, 0xC5: 3, 6: 2, 3: 0}
END = {1, 3, 0xD3, 0xD5, 0xD6}                            # jump, return, load-and-run another file, return from a far call
def expr(d, i):
    s = i
    while d[i] != 0x40: i += {0xe1: 4, 0xe2: 4, 0xe3: 2, 0xe4: 3}.get(d[i], 1)
    return d[s:i], i + 1
def walk(d, entries=(0,)):
    """-> (texts {position after the C0: (text, end)}, seen commands {position: opcode}, problems)"""
    texts, seen, bad, todo = {}, {}, [], list(entries)
    while todo:
        i = todo.pop()
        try:
            while i not in seen:
                op = d[i]; seen[i] = op; s = i; i += 1
                if op == 0xC0:
                    t, i, n, b = text.decode(d, i); texts[s + 1] = (t, i)
                    if b: bad.append((s, 'text', t[:40])); break
                elif op in (1, 2): todo.append(d[i] | d[i + 1] << 8); i += 2
                elif op in (4, 5): _, i = expr(d, i); todo.append(d[i] | d[i + 1] << 8); i += 2
                elif op in (7, 8): _, i = expr(d, i + 3)
                elif op in ARGS:
                    for _ in range(ARGS[op]): _, i = expr(d, i)
                else: bad.append((s, f'opcode {op:02x}')); break
                if op in END: break
        except IndexError: bad.append((s, 'ran off the end'))
    return texts, seen, bad
