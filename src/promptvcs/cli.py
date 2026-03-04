import argparse
import sys
import time
from datetime import datetime

from . import bench
from .diff import word_diff
from .store import Store


def _commit(args):
    store = Store()
    text = open(args.file, encoding="utf-8").read()
    rec = store.commit(args.name, text, args.message)
    if rec is None:
        print("nothing to commit, content matches HEAD")
        return 0
    print(f"[{args.name}] {rec['sha'][:8]}  {rec['message']}")
    return 0


def _log(args):
    store = Store()
    history = store.history(args.name)
    if not history:
        print(f"no history for {args.name!r}")
        return 1
    for rec in reversed(history):
        when = datetime.fromtimestamp(rec["time"]).strftime("%Y-%m-%d %H:%M")
        print(f"{rec['sha'][:8]}  {when}  {rec['message']}")
    return 0


def _diff(args):
    store = Store()
    a = store.read(store.resolve(args.name, args.a))
    b = store.read(store.resolve(args.name, args.b))
    print(word_diff(a, b))
    return 0


def _bench(args):
    store = Store()
    prompt = store.read(store.resolve(args.name, args.rev))
    user_input = open(args.input, encoding="utf-8").read() if args.input else ""
    text, latency = bench.run(prompt, user_input)
    s = bench.score(text, args.expect or [])
    print(f"latency : {latency:.2f}s")
    print(f"score   : {s}")
    print(f"tokens~ : {len(text.split())}")
    print("---")
    print(text)
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="pvcs", description="version control for prompts")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("commit")
    c.add_argument("name")
    c.add_argument("file")
    c.add_argument("-m", "--message", default="")
    c.set_defaults(fn=_commit)

    g = sub.add_parser("log")
    g.add_argument("name")
    g.set_defaults(fn=_log)

    d = sub.add_parser("diff")
    d.add_argument("name")
    d.add_argument("a")
    d.add_argument("b")
    d.set_defaults(fn=_diff)

    b = sub.add_parser("bench")
    b.add_argument("name")
    b.add_argument("rev", nargs="?", default="HEAD")
    b.add_argument("--input")
    b.add_argument("--expect", nargs="*", help="keywords the output should contain")
    b.set_defaults(fn=_bench)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
