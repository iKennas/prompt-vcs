import difflib


def word_diff(a, b):
    """Return a colored, word-level diff between two strings."""
    sm = difflib.SequenceMatcher(a=a.split(), b=b.split())
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        old = " ".join(a.split()[i1:i2])
        new = " ".join(b.split()[j1:j2])
        if tag == "equal":
            out.append(old)
        elif tag == "replace":
            out.append(f"\033[31m{old}\033[0m \033[32m{new}\033[0m")
        elif tag == "delete":
            out.append(f"\033[31m{old}\033[0m")
        elif tag == "insert":
            out.append(f"\033[32m{new}\033[0m")
    return " ".join(p for p in out if p)


def ratio(a, b):
    return difflib.SequenceMatcher(a=a, b=b).ratio()
