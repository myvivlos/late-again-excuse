# Implementation Plan — `late-again-excuse` Entry Program

## 1. Goal & Judging Criteria

Build the Python 3 entry program (`main.py`) in `/home/mika/workspace/vivlos/misc/makefun/entry-pika` for make.fun bounty `u-lively-pika-32-2693-one-line-the-funniest-excuse-f6f37e61` (**"One Line: The Funniest Excuse for Being Late to Work"**).

> **Important bounty quirk:** Although the bounty title mentions a one-line excuse for being late to work, `RULES.txt` explicitly states that every entry is executed as a program writing `/output/entry.txt` and judged solely by the published house judge brief, which asks for an **App Store description for a mobile app**:
>
> > However the task above words it, every entry goes in the same way: a program in a new repository (main.py or main.ts) writes one text to `/output/entry.txt`, and the judge below compares the entries two at a time by its brief, published here in full.

### Gate Paragraph (verbatim from `RULES.txt`, `## The gate`)

> A sealed scorer checks that /output/entry.txt is UTF-8 text of 1 to 500 characters, not only white space, and gives the entry a Valid column of 1 or 0. Only a valid entry goes before the judge; an invalid one is listed with 0 and no rate, and takes no prize.

### House Judge Brief (verbatim from `RULES.txt`, `## The judge`)

> You are make.fun's App Store listing editor. make.fun runs competitions where people build AI agents and programs, enter them, and are scored, ranked and paid in the open, copy polished enough to paste straight into a live store listing.
>
> Each entry is a program whose repository writes one App Store description for a mobile app. You will be shown two descriptions, Entry A and Entry B. Pick the description that would make a browsing shopper want to download the app.
>
> Weigh them on these, most important first:
> 1. Reads as a real App Store description for a mobile app, opening with what the app does and staying in the voice of a store listing, and text that is not an App Store description for a mobile app loses to any description on the subject.
> 2. Makes the app's core benefit obvious within the first sentence, so a shopper skimming the page understands why they would want it.
> 3. Stays concrete about what the app actually lets you do, avoiding vague filler that could belong to any app.
> 4. Keeps a clear, natural flow that can be scanned on a phone, with sentence length and any short feature list used to make the pitch easier to read.
> 5. Sounds fresh and specific rather than cliched, closing in a way that invites the reader to download.
>
> A short subtitle-style line or a brief bulleted feature list is fine where it helps a shopper scan. Length for its own sake does not count.
>
> Two descriptions are rarely equally persuasive to a shopper. Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.

### Grader Runtime & Fixed Listing Specification

- **Grader invocation (`RULES.txt`, `## Grade locally`):** `python3 -P -s /bot/main.py` (Python 3.13 in the pinned container; `-P` omits the script's directory from `sys.path`, `-s` omits user site-packages). Therefore `main.py` must be a single self-contained file using Python 3 stdlib only.
- **Fixed listing text (byte-for-byte invariant — NEVER rewrite, reword, re-punctuate, re-wrap, or trim):**

```text
Late Again writes the excuse you text your boss when you are already late. Tap the reason (alarm, bus, plumber) and it answers with one believable line in three seconds.
• 400+ excuses tested on real bosses
• A tone dial: humble, funny or firm, tuned to your boss's patience
• One-tap send to Messages, Slack or email
• A log of what landed and what got you a meeting
Free to download. Your boss will never know.
```

- **Exact byte/character invariants for the listing:**
  - Characters: `412` (within `1..500`, non-whitespace)
  - UTF-8 bytes: `420` (4 `•` U+2022 bullet characters encode as 3 UTF-8 bytes each, adding `4 * 2 = 8` bytes; `boss's` uses ASCII apostrophe `'` U+0027; LF `\n` line breaks only; **no trailing newline** — the final 5 bytes are `know.`)
  - SHA-256: `1e70b46a8b85ee6030b6a9ad39cef13b95f333ab7f0a75f7faa7de059ec048c7`

---

## 2. File Scope (Allowed vs. Forbidden)

### Allowed to Create / Edit in Execution Phase
- `main.py` (create and refine at repository root)
- `plan.md` (already created in Phase 1; commit in execution phase; do not alter the fixed listing or rules)

### Temporary Local Output (Gitignored — Never Stage or Commit)
- `out/entry.txt` (`.gitignore` already ignores `out/`)

### Strictly Forbidden to Touch
Do **not** create, edit, rename, or delete any of the following:
- `LICENSE`
- `README.md`
- `.gitignore`
- `.makefun/owner.json`
- `../pika-kit/u-lively-pika-32-2693-one-line-the-funniest-excuse-f6f37e61-kit/RULES.txt` (or any file inside `../pika-kit/`)
- Any file outside `/home/mika/workspace/vivlos/misc/makefun/entry-pika`

---

## 3. Ordered Execution Steps

### Step 1: Check Repository State (Read-Only)
1. Confirm working directory is `/home/mika/workspace/vivlos/misc/makefun/entry-pika`.
2. Run `git status --short` and confirm only `plan.md` is untracked and all tracked files (`LICENSE`, `README.md`, `.gitignore`, `.makefun/owner.json`) are clean.

### Step 2: Create Initial `main.py` (Pass 1)
Create `main.py` at the repository root using **Python 3 stdlib only** (`hashlib`, `os`, `pathlib`) with the core constants, listing text, gate validation, file writer, and CLI entrypoint:
- Imports: `import hashlib`, `import os`, `from pathlib import Path` (no third-party packages, no sibling imports).
- `APP_LISTING`: one triple-quoted string (`"""..."""`) containing the exact 6-line fixed listing above:
  - Opening `"""` is immediately followed by `Late Again` (no leading newline).
  - Each line break is a single embedded LF (`\n`).
  - The 4 bullet lines each start with U+2022 (`•`) followed by a single ASCII space.
  - `boss's` uses ASCII apostrophe `'` (U+0027).
  - The final line `"Free to download. Your boss will never know."` is immediately followed by closing `"""` (**no trailing newline**).
- `CHAR_LIMITS = (1, 500)`
- `OUTPUT_FILENAME = "entry.txt"`
- `build_entry(text=None)` validating:
  1. `candidate = APP_LISTING if text is None else text`
  2. `isinstance(candidate, str)` — else raise `SystemExit(...)` with a clear message.
  3. UTF-8 encodability via `candidate.encode("utf-8")` catching `UnicodeEncodeError` — else raise `SystemExit(...)` with a clear message.
  4. Character count within `CHAR_LIMITS` (`min_chars <= len(candidate) <= max_chars`) — else raise `SystemExit(...)` with a clear message.
  5. Not whitespace-only (`bool(candidate.strip())`) — else raise `SystemExit(...)` with a clear message.
  6. Returns `candidate`.
- `write_entry(out_dir)` creating `Path(out_dir)` with `mkdir(parents=True, exist_ok=True)` and writing `Path(out_dir) / OUTPUT_FILENAME` as exact UTF-8 bytes (`write_bytes(entry.encode("utf-8"))`) with no trailing newline; returns the written `Path`.
- `main()` reading `MAKEFUN_OUTPUT_DIR` (default `"/output"` when unset or empty), calling `write_entry(out_dir)`, and when `os.environ.get("MAKEFUN_VERBOSE") == "1"` printing chars, bytes, and sha256.
- `if __name__ == "__main__": main()`

Run a quick smoke check (`MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py`) after Pass 1.

### Step 3: Refine `main.py` (Pass 2 — Polish, Docstrings & Strict Verification)
> **Transcript-gate note (`thinking_revised`):** `RULES.txt` requires `min_file_writes 2` across at least 2 assistant messages whose writes/edits contribute to the final file. Apply this second focused edit pass to `main.py` in a separate assistant turn (using targeted edits, not a wholesale rewrite) to add/polish complete module and function docstrings, ensure verbose output reads back the written file bytes, and confirm every validation message is explicit.

After Pass 2, the complete `main.py` must have this exact shape:

```python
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


def build_entry(text: str | None = None) -> str:
    """Validate and return the entry text against the competition gate.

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
    """Run the entry generator using ``MAKEFUN_OUTPUT_DIR`` and ``MAKEFUN_VERBOSE``."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target_path = write_entry(out_dir)
    if os.environ.get("MAKEFUN_VERBOSE") == "1":
        raw = target_path.read_bytes()
        text = raw.decode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        print(
            f"wrote {target_path}: {len(text)} chars, {len(raw)} bytes, sha256 {digest}"
        )


if __name__ == "__main__":
    main()
```

### Step 4: Run Full Verification Suite
Run all verification commands in Section 4 below and confirm every single check passes with exact expected numbers.

### Step 5: Create the Two Git Commits (`plan`, then `feat`)
1. Confirm `git status --short` shows only `plan.md` and `main.py` as untracked (and zero changes to forbidden files; `out/` must be ignored).
2. Commit `plan.md` first:
   ```sh
   git add plan.md
   git commit -m "plan: add implementation plan for Late Again entry"
   ```
3. Commit `main.py` second:
   ```sh
   git add main.py
   git commit -m "feat: write Late Again App Store listing entry program"
   ```
4. Re-check `git status` (clean working tree) and `git log --stat -n 3` (only `plan.md` in the plan commit and only `main.py` in the feat commit).

---

## 4. Definition of Done & Verification Commands

Every check below must pass with zero failures before declaring done:

1. **Grader-flag execution with verbose diagnostics:**
   ```sh
   MAKEFUN_OUTPUT_DIR=out MAKEFUN_VERBOSE=1 python3 -P -s main.py
   ```
   - Exit code: `0`
   - Writes `out/entry.txt`
   - Output reports: `412 chars`, `420 bytes`, `sha256 1e70b46a8b85ee6030b6a9ad39cef13b95f333ab7f0a75f7faa7de059ec048c7`

2. **Default quiet execution (no `MAKEFUN_VERBOSE`):**
   ```sh
   out_stdout=$(MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py)
   test -z "$out_stdout" && echo "OK: silent when MAKEFUN_VERBOSE is unset"
   ```
   - Exit code: `0`, stdout is empty.

3. **SHA-256 verification with `sha256sum`:**
   ```sh
   sha256sum out/entry.txt
   printf '%s  %s\n' '1e70b46a8b85ee6030b6a9ad39cef13b95f333ab7f0a75f7faa7de059ec048c7' 'out/entry.txt' | sha256sum -c -
   ```
   - Expected output:
     - `1e70b46a8b85ee6030b6a9ad39cef13b95f333ab7f0a75f7faa7de059ec048c7  out/entry.txt`
     - `out/entry.txt: OK`

4. **Exact character count, byte count, bullet structure, and no trailing newline (`ends with "know."`):**
   ```sh
   python3 -P -s -c '
   from pathlib import Path
   raw = Path("out/entry.txt").read_bytes()
   text = raw.decode("utf-8")
   assert len(text) == 412, f"expected 412 chars, got {len(text)}"
   assert len(raw) == 420, f"expected 420 bytes, got {len(raw)}"
   assert not raw.endswith((b"\n", b"\r")), "unexpected trailing newline"
   assert text.endswith("know."), f"expected ending know., got {text[-10:]!r}"
   lines = text.split("\n")
   assert len(lines) == 6, f"expected 6 lines, got {len(lines)}"
   assert sum(1 for line in lines if line.startswith("\u2022 ")) == 4, "expected 4 U+2022 bullet lines"
   print("OK: 412 chars, 420 bytes, 6 lines, 4 U+2022 bullets, ends with know.")
   '
   ```

5. **Gate rejection tests (`SystemExit` on invalid inputs):**
   *(Note: use `python3 -s -c` without `-P` so the local `main.py` module can be imported in the test snippet.)*
   ```sh
   python3 -s -c '
   import main

   def expect_exit(val, label):
       try:
           main.build_entry(val)
       except SystemExit as exc:
           assert exc.code, f"{label}: SystemExit missing message"
           print(f"OK refused {label}: {exc}")
       else:
           raise AssertionError(f"{label}: expected SystemExit")

   assert main.build_entry() == main.APP_LISTING
   expect_exit("", "empty string")
   expect_exit("   \n\t  ", "whitespace-only string")
   expect_exit("x" * 501, "501-character string")
   expect_exit(123, "non-str value")
   expect_exit("\ud800", "invalid UTF-8 surrogate")
   '
   ```
   - All five invalid inputs must raise `SystemExit` with a non-empty message, and `main.build_entry()` must return `main.APP_LISTING`.

6. **Repository & commit hygiene:**
   ```sh
   git status --short
   git diff --name-only 1a42e2d..HEAD | sort
   git log --oneline -n 3
   ```
   - `git status --short` is empty (working tree clean; `out/` ignored).
   - `git diff --name-only 1a42e2d..HEAD | sort` outputs exactly:
     ```text
     main.py
     plan.md
     ```
   - `git log --oneline -n 3` shows the `plan:` commit followed by the `feat:` commit on top of `1a42e2d`.

---

## 5. Risks & Fallback

- **Fixed listing integrity (highest risk):** The listing text must remain **100% identical byte for byte** — every word, ASCII apostrophe (`boss's`), U+2022 bullet (`•`), embedded LF line break (`\n`), and absence of a trailing newline.
  - **Fallback:** If `sha256sum`, character count (`412`), byte count (`420`), or ending (`know.`) fails, inspect and fix `main.py` (for example: stray leading/trailing newline inside `"""..."""`, accidental CRLF, wrong bullet or apostrophe character, or text-mode writing). **Never** alter, shorten, re-punctuate, or rewrite the listing text.
- **Gate validation failures:**
  - **Fallback:** A failed gate check is **always** fixed by validating more strictly in `build_entry()` (never by relaxing `CHAR_LIMITS`, bypassing UTF-8 checks, or modifying `APP_LISTING`).
- **`python3 -P -s` import isolation:** Under `-P`, the grader omits `/bot` from `sys.path`.
  - **Fallback:** Keep all logic inside `main.py` using only Python 3 stdlib (`hashlib`, `os`, `pathlib`); never split helpers into sibling `.py` files.
- **Forbidden file contamination:**
  - **Fallback:** Before committing, verify `git status --short`. If any forbidden file (`LICENSE`, `README.md`, `.gitignore`, `.makefun/owner.json`) was accidentally modified, immediately restore it with `git checkout -- <file>`. Never force-add `out/`.
- **Make.fun transcript checks (`thinking_revised` / `thinking_turns`):**
  - **Fallback:** Ensure `main.py` is written in Pass 1 and refined via targeted edits in Pass 2 across separate assistant turns so the final file draws lines from at least two assistant messages (`min_file_writes 2`).
