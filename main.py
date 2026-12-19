"""Entry program for the make.fun Late Again App Store listing bounty.

Writes the fixed UTF-8 App Store description for Late Again to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output/entry.txt``) with no
trailing newline after verifying all competition gate constraints.
"""

import hashlib
import os
from pathlib import Path

APP_LISTING = """Late Again writes the excuse you text your boss when you are already late. Tap the reason (alarm, bus, plumber) and it answers with one believable line in three seconds.
• 400+ excuses tested on real bosses
• A tone dial: humble, funny or firm, tuned to your boss's patience
• One-tap send to Messages, Slack or email
• A log of what landed and what got you a meeting
Free to download. Your boss will never know."""

CHAR_LIMITS = (1, 500)
OUTPUT_FILENAME = "entry.txt"
EXPECTED_SHA256 = (
    "1e70b46a8b85ee6030b6a9ad39cef13b95f333ab7f0a75f7faa7de059ec048c7"
)


def build_entry(text: str | None = None) -> str:
    """Validate and return the entry text against the competition gate.
    The fixed listing is never rewritten, only checked.

    Ensures the text is a ``str``, encodable as UTF-8, within ``CHAR_LIMITS``
    characters inclusive, and not whitespace-only. Raises ``SystemExit`` with a
    clear diagnostic message if any check fails.
    """
    candidate = APP_LISTING if text is None else text

    if not isinstance(candidate, str):
        raise SystemExit(
            f"Gate failed: entry must be a str, got {type(candidate).__name__}."
        )

    try:
        candidate.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise SystemExit(f"Gate failed: entry is not valid UTF-8 ({exc}).") from exc

    min_chars, max_chars = CHAR_LIMITS
    char_count = len(candidate)
    if not (min_chars <= char_count <= max_chars):
        raise SystemExit(
            f"Gate failed: entry length {char_count} is outside allowed range "
            f"{min_chars}..{max_chars}."
        )

    if not candidate.strip():
        raise SystemExit("Gate failed: entry must not be whitespace-only.")

    return candidate


def write_entry(out_dir: str | os.PathLike[str]) -> Path:
    """Create ``out_dir`` if needed and write ``entry.txt`` as UTF-8 bytes.

    Validates the listing with ``build_entry()`` and writes exact UTF-8 bytes
    with no trailing newline. Returns the written file path.
    """
    entry = build_entry()
    raw = entry.encode("utf-8")
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / OUTPUT_FILENAME
    target_path.write_bytes(raw)
    return target_path


def main() -> None:
    """Run the entry generator using ``MAKEFUN_OUTPUT_DIR``, ``MAKEFUN_VERIFY``, and ``MAKEFUN_VERBOSE``."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target_path = write_entry(out_dir)
    if os.environ.get("MAKEFUN_VERIFY") == "1":
        raw = target_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != EXPECTED_SHA256:
            raise SystemExit(
                f"Verify failed: expected sha256 {EXPECTED_SHA256}, got {digest}."
            )
    if os.environ.get("MAKEFUN_VERBOSE") == "1":
        raw = target_path.read_bytes()
        text = raw.decode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        print(
            f"wrote {target_path}: {len(text)} chars, {len(raw)} bytes, sha256 {digest}"
        )


if __name__ == "__main__":
    main()
