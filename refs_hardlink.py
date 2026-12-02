"""Exit 1 if a normalized Windows path unexpectedly switches hard-link names."""

from itertools import permutations
import os
from pathlib import Path
import tempfile


def main():
    orders = list(permutations(("c++.exe", "clang.exe", "cc.exe")))
    lookups = 0
    failures = []
    for creation_order in orders:
        for lookup_order in orders:
            with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
                root = Path(tmp)
                original = root / creation_order[0]
                original.write_bytes(b"probe")
                for alias in creation_order[1:]:
                    os.link(original, root / alias)

                for name in lookup_order:
                    path = root / name
                    if not os.path.samefile(path, original):
                        raise RuntimeError(f"{path} is not a hard link to {original}")
                    # On native Windows Python, realpath uses
                    # GetFinalPathNameByHandleW with FILE_NAME_NORMALIZED.
                    actual = Path(os.path.realpath(path, strict=True)).name
                    lookups += 1
                    if actual != name:
                        failures.append(
                            f"{name} -> {actual} (create: {creation_order}; "
                            f"query: {lookup_order})"
                        )
    for failure in failures:
        print(failure)
    summary = f"Hard-link name mismatches: {len(failures)}/{lookups}"
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            print(f"\n{summary}", file=out)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
