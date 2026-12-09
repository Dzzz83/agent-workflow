"""Bounded excerpts shared by check adapters; complete logs remain on disk."""

import re

MAX_DETAILS = 6500


def clipped(text, limit=MAX_DETAILS):
    if len(text) <= limit:
        return text
    half = max(1, (limit - 70) // 2)
    return text[:half] + "\n[Output omitted; see full log.]\n" + text[-half:]


def log_tail(path, limit=12000):
    with path.open("rb") as stream:
        stream.seek(0, 2)
        stream.seek(max(0, stream.tell() - limit))
        return stream.read().decode("utf-8", errors="replace")


def log_excerpt(path, limit=MAX_DETAILS):
    """Read both ends, rather than losing early diagnostics to a verbose tail."""
    with path.open("rb") as stream:
        head = stream.read(limit * 4)
        stream.seek(0, 2)
        size = stream.tell()
        if size > len(head):
            stream.seek(max(len(head), size - limit * 4))
            tail = stream.read()
        else:
            tail = b""
    text = head.decode("utf-8", errors="replace")
    if tail:
        text += "\n[Output omitted; see full log.]\n" + tail.decode(
            "utf-8", errors="replace"
        )
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    return clipped(text, limit)
