"""Plus Four: keep a correction and its provenance in an anchored event log."""
import hashlib
import json
from dataclasses import dataclass

ROOT = "0" * 64


@dataclass(frozen=True)
class Event:
    seq: int
    key: str
    value: str
    previous: str
    digest: str


@dataclass(frozen=True)
class Checkpoint:
    count: int
    digest: str


def digest(seq, key, value, previous):
    payload = json.dumps(["plus-four-demo-v1", seq, key, value, previous],
                         ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def append(log, key, value):
    """Return a new tuple; the original snapshot is unchanged."""
    if not isinstance(key, str) or not key or not isinstance(value, str):
        raise ValueError("use a non-empty string key and a string value")
    previous = log[-1].digest if log else ROOT
    seq = len(log) + 1
    return (*log, Event(seq, key, value, previous, digest(seq, key, value, previous)))


def checkpoint(log):
    """Take a checkpoint only from history already trusted by the caller."""
    return Checkpoint(len(log), log[-1].digest if log else ROOT)


def verify(log, anchor):
    """Verify chain integrity and an independently trusted prefix checkpoint."""
    if type(anchor.count) is not int or not 0 <= anchor.count <= len(log):
        return False
    if anchor.count == 0 and anchor.digest != ROOT:
        return False
    previous = ROOT
    for i, event in enumerate(log, 1):
        if event.seq != i or event.previous != previous:
            return False
        expected = digest(i, event.key, event.value, previous)
        if expected != event.digest or (i == anchor.count and expected != anchor.digest):
            return False
        previous = expected
    return True


def current(log, anchor):
    """Replay only the checkpointed history; unanchored tails are not trusted."""
    if not verify(log, anchor):
        raise ValueError("history does not match the checkpoint")
    return {entry.key: entry.value for entry in log[:anchor.count]}


if __name__ == "__main__":
    first = append((), "fictional_launch_badge", "blue")
    old_anchor = checkpoint(first)
    corrected = append(first, "fictional_launch_badge", "green")
    new_anchor = checkpoint(corrected)
    print("Original:", first[0].value)
    print("Old checkpoint:", current(corrected, old_anchor))
    print("New checkpoint:", current(corrected, new_anchor))
    rewritten = append((), "fictional_launch_badge", "red")
    print("Rewrite matches original checkpoint:", verify(rewritten, old_anchor))
    print("Rewrite matches its own checkpoint:", verify(rewritten, checkpoint(rewritten)))
