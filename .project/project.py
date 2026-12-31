#!/usr/bin/env python3
"""Project memory: status, new journal entry, checked save. Standard library, Python 3.9+."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

MEMORY = Path(__file__).resolve().parent
ROOT = MEMORY.parent
JOURNAL = MEMORY / "journal"
ENTRY = re.compile(r"^(\d{4,})_\d{4}-\d{2}-\d{2}_([a-z][a-z0-9-]*)(?:_.+)?\.md$")
FILL = "@@FILL@@"
LIMITS = {"PROJECT.md": 70, "STATE.md": 100}
MAX_BYTES = 10 * 1024 * 1024
SECRET_NAME = re.compile(
    r"^(\.env(?!\.example$).*|id_rsa|id_ed25519|.*\.(pem|p12|pfx|key)|credentials.*\.json)$", re.I
)
SECRET_TEXT = re.compile(
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    rb"|\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{36}\b|\bsk-ant-[A-Za-z0-9_-]{30,}"
)
TEMPLATE = """# {title}

- Date: {today}
- Agent: {agent}

## Conversation
{fill} What the user asked, explained, preferred and rejected since the last record, with reasons.

## Work and evidence
{fill} What changed, commands run and their results. Mark anything unchecked as unverified.

## Decisions and open points
{fill} Decisions with reasons, open questions and discussions, or "none".

## Next step
{fill} One concrete next step, and any warning.
"""


class GitError(Exception):
    pass


def git(*args: str, ok: tuple[int, ...] = (0,)) -> str:
    try:
        result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as error:
        raise GitError(str(error))
    if result.returncode not in ok:
        raise GitError((result.stderr or result.stdout).decode("utf-8", "replace").strip())
    return result.stdout.decode("utf-8", "surrogateescape")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def entries() -> list[tuple[int, str, Path]]:
    found = []
    for path in JOURNAL.glob("*.md"):
        match = ENTRY.match(path.name)
        if match:
            found.append((int(match[1]), match[2], path))
    return sorted(found)


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def changes() -> list[str]:
    output = git("--no-optional-locks", "status", "--porcelain=v1", "-z", "-uall", "--no-renames")
    return [item[3:] for item in output.split("\0") if item]


def status_line() -> str:
    try:
        if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != ROOT:
            raise GitError("this folder is not the root of its git repository")
        changed = changes()
        has_commit = bool(git("rev-list", "-n", "1", "--all").strip())
        saved = None
        if has_commit:
            for number, agent, path in reversed(entries()):
                found = git(
                    "log", "-1", "--diff-filter=A", "--format=%h|%cd",
                    "--date=format:%Y-%m-%d %H:%M", "--", relative(path),
                ).strip()
                if found:
                    saved = (number, agent, *found.split("|"))
                    break
        if saved is None:
            return "Record 0 | NOT saved: no record yet"
        number, agent, commit, when = saved
        later = int(git(
            "rev-list", "--count", "--invert-grep", "--grep=^agent-baseline v2: ", f"{commit}..HEAD"
        ).strip())
    except GitError as error:
        return "Record ? | UNKNOWN: git failed: " + " ".join(str(error).split())[:160]
    problems = []
    if changed:
        problems.append(f"{len(changed)} changed file(s)")
    if later:
        problems.append(f"{later} commit(s) without a record")
    state = "NOT saved: " + ", ".join(problems) if problems else "saved"
    return f"Record {number} | {when} | {agent} | {commit} | {state}"


def show_status(blind: bool) -> int:
    print(status_line())
    print("\n--- PROJECT ---\n" + read(MEMORY / "PROJECT.md").strip())
    if blind:
        print("\n(blind: state, decisions and journal are withheld for independent work)")
        return 0
    print("\n--- STATE ---\n" + read(MEMORY / "STATE.md").strip())
    titles = [line[3:] for line in read(MEMORY / "DECISIONS.md").splitlines() if line.startswith("## ")]
    print("\n--- DECISIONS (titles; read the file for reasons) ---\n" + "\n".join(titles))
    found = entries()
    if found:
        print(f"\n--- LATEST JOURNAL {found[-1][2].name} ---\n" + read(found[-1][2]).strip()[:6000])
    try:
        changed = changes()
        if changed:
            print("\n--- NOT SAVED ---\n" + "\n".join(changed[:40]))
    except GitError:
        pass
    return 0


def new_entry(agent: str, title: str) -> int:
    if not re.fullmatch(r"[a-z][a-z0-9-]*", agent):
        print("ERROR agent must be lowercase letters, digits or hyphens")
        return 1
    title = " ".join(title.split())
    changed = changes()
    found = entries()
    if found and relative(found[-1][2]) in changed and FILL in read(found[-1][2]):
        print(f"An unfinished entry exists, fill it: {relative(found[-1][2])}")
        return 0
    number = found[-1][0] + 1 if found else 1
    JOURNAL.mkdir(exist_ok=True)
    path = JOURNAL / f"{number:04d}_{date.today().isoformat()}_{agent}.md"
    with path.open("x", encoding="utf-8") as handle:
        handle.write(TEMPLATE.format(title=title, today=date.today().isoformat(), agent=agent, fill=FILL))
    print(f"{relative(path)}\nFill it, set `_Record: {number:04d}_` in STATE.md, then run save.")
    return 0


def save_problems(changed: list[str], to_commit: list[str]) -> list[str]:
    found = entries()
    if not found or relative(found[-1][2]) not in changed:
        return ["no new journal entry: run `new` first"]
    number, _, path = found[-1]
    problems = []
    if FILL in read(path):
        problems.append(f"{relative(path)} is not filled in")
    pointer = re.search(r"^_Record: (\d+)_", read(MEMORY / "STATE.md"), re.M)
    if not pointer or int(pointer[1]) != number:
        problems.append(f"STATE.md must contain `_Record: {number:04d}_`")
    numbers = [item[0] for item in found]
    if len(numbers) != len(set(numbers)):
        problems.append("two journal entries share a number")
    for name, limit in LIMITS.items():
        if len(read(MEMORY / name).splitlines()) > limit:
            problems.append(f"{name} is longer than {limit} lines: condense it")
    if git("rev-list", "-n", "1", "--all").strip():
        edited = git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=MD", "HEAD",
                     "--", ".project/journal")
        for name in filter(None, edited.split("\0")):
            if ENTRY.match(Path(name).name):
                problems.append(f"{name}: committed journal entries are append-only")
    for name in to_commit:
        target = ROOT / name
        if name.endswith("/"):
            problems.append(f"{name}: nested git repository, ask the user")
        elif target.is_file() and not target.is_symlink():
            if SECRET_NAME.match(target.name):
                problems.append(f"{name}: looks like a secret, add it to .gitignore")
            elif target.stat().st_size > MAX_BYTES:
                problems.append(f"{name}: larger than 10 MB, add it to .gitignore or ask the user")
            elif SECRET_TEXT.search(target.read_bytes()):
                problems.append(f"{name}: contains what looks like a key or token")
    return problems


def save(only_memory: bool, leave: list[str], agent: str | None) -> int:
    changed = changes()
    left = set()
    for given in leave:
        wanted = given[2:] if given.startswith("./") else given
        wanted = wanted.rstrip("/")
        matched = {name for name in changed if name == wanted or name.startswith(wanted + "/")}
        if not matched or any(name.startswith(".project/") for name in matched):
            print(f"NOT SAVED\nERROR --leave {given}: not a changed path outside .project/")
            return 1
        left |= matched
    if only_memory:
        left |= {name for name in changed if not name.startswith(".project/")}
    to_commit = [name for name in changed if name not in left]
    problems = save_problems(changed, to_commit)
    if problems:
        print("NOT SAVED")
        for problem in problems:
            print("ERROR " + problem)
        return 1
    number, author, _ = entries()[-1]
    message = f"Record {number} ({author})"  # no topic: agents doing blind research see commit subjects
    if agent is None or git(
        "config", "--local", "--no-includes", "--type=bool", "--get",
        f"agent-baseline.{agent}.allowCommit", ok=(0, 1),
    ).strip() != "true":
        print("NOT SAVED")
        print(f"Local commit permission is off for {agent or 'this agent'} in this repository.")
        print(f"Suggested commit message: {message}")
        return 4
    try:
        if left:
            present = [name for name in to_commit if (ROOT / name).exists() or (ROOT / name).is_symlink()
                       or git("--literal-pathspecs", "ls-files", "--", name).strip()]
            git("--literal-pathspecs", "add", "-A", "--", *present)
            git("--literal-pathspecs", "commit", "-q", "-m", message, "--only", "--", *to_commit)
        else:
            git("add", "-A")
            git("commit", "-q", "-m", message)
    except GitError as error:
        print(f"NOT SAVED\nERROR git could not commit: {error}")
        print("If the sandbox blocked this, ask for permission to run the same command again.")
        return 1
    print("SAVED\n" + status_line())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status").add_argument("--blind", action="store_true")
    commands.add_parser("line")
    create = commands.add_parser("new")
    create.add_argument("--agent", required=True)
    create.add_argument("--title", required=True)
    saving = commands.add_parser("save")
    saving.add_argument("--agent", help="the current agent's own ID")
    saving.add_argument("--only-memory", action="store_true", help="commit .project/ only")
    saving.add_argument("--leave", action="append", default=[], metavar="PATH",
                        help="leave this change uncommitted (repeatable)")
    args = parser.parse_args()
    try:
        if args.command == "status":
            return show_status(args.blind)
        if args.command == "line":
            print(status_line())
            return 0
        if args.command == "new":
            return new_entry(args.agent, args.title)
        if args.agent is not None and not re.fullmatch(r"[a-z][a-z0-9-]*", args.agent):
            saving.error("--agent must be lowercase letters, digits or hyphens")
        return save(args.only_memory, args.leave, args.agent)
    except GitError as error:
        print(f"ERROR git failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
