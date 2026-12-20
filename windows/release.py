"""Validate release metadata and prepare the tested Windows package."""
import hashlib
import os
from pathlib import Path
import re
import sys
import zipfile


def metadata(version, changelog):
    number = r"(?:0|[1-9][0-9]*)"
    match = re.fullmatch(rf"({number}\.{number}\.{number})(?:-win\.([1-9][0-9]*))?", version)
    if not match:
        raise ValueError("Expected X.Y.Z or X.Y.Z-win.N")
    base, preview = match.groups()
    if any(int(n) > 65534 for n in [*base.split("."), preview or "0"]):
        raise ValueError("Windows version component too large")
    sections = re.split(r"^## ", changelog, flags=re.M)[1:]
    if not sections or sections[0].splitlines()[0] != version or sum(
        part.splitlines()[0] == version for part in sections
    ) != 1:
        raise ValueError("The first changelog heading must uniquely match VERSION")
    notes = sections[0].partition("\n")[2].strip()
    if not notes:
        raise ValueError("Missing release notes")
    return base, preview, notes


def prepare():
    version = Path("VERSION").read_text().strip()
    base, preview, notes = metadata(version, Path("CHANGELOG.md").read_text(encoding="utf-8"))
    Path("ReleaseInfo.cs").write_text(
        'using System.Reflection;\n'
        f'[assembly: AssemblyInformationalVersion("{version}")]\n'
        f'[assembly: AssemblyFileVersion("{base}.{preview or 0}")]\n'
        '[assembly: AssemblyProduct("Pizarra for Windows")]\n')
    notice = "Pizarra is under continuous development."
    if notice not in notes:
        notes = f"**{notice}**\n\n{notes}"
    Path("notes.md").write_text(notes + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print(f"version={version}", f"preview={str(bool(preview)).lower()}", sep="\n", file=out)


def package():
    root = Path("package")
    for name in ("Pizarra.exe", "windows/uv.exe"):
        with (root / name).open("rb") as file:
            if file.read(2) != b"MZ":
                raise ValueError(name)
    if (root / "VERSION").read_text().strip() != Path("VERSION").read_text().strip():
        raise ValueError("Package version mismatch")
    archive = Path("Pizarra-Windows-x64.zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(root.rglob("*")):
            if path.is_file():
                z.write(path, Path("Pizarra") / path.relative_to(root))
    with zipfile.ZipFile(archive) as z:
        if z.testzip():
            raise ValueError("Corrupt archive")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    Path("SHA256SUMS.txt").write_text(f"{digest}  {archive.name}\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    {"prepare": prepare, "package": package}[sys.argv[1]]()
