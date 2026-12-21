"""Pack only the render inputs, never a whole working directory."""
from hashlib import file_digest
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _tool() -> str:
    return shutil.which("7z") or shutil.which("7zz") or r"C:\Program Files\7-Zip\7z.exe"


MARK = ".packed"  # left in a folder whose packed files were removed; a restore brings them back and drops it
ARCHIVES = "7z"


def files(folder: Path, pattern: str) -> list[Path]:
    return sorted(p for p in folder.glob(pattern) if p.is_file() and p.name != MARK) if folder.is_dir() else []


def archive_for(root: Path, path: Path) -> Path:
    """Map figure scripts to the figure archive; group other files by top-level folder."""
    parts = path.relative_to(root).parts
    group = "figures" if parts[:2] == ("scripts", "figs") else parts[0]
    return root / ARCHIVES / f"{group}.7z"


def mark(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / MARK).write_text(f"Files packed into {ARCHIVES}\\; restore before editing.\n", encoding="utf-8")


def restore(root: Path, folder: Path, pattern: str = "*.svg") -> int:
    """Bring the packed files of `folder` back from its archive when the folder was cleaned (marker) or has
    none of them. Existing files are never overwritten. A full working folder is left alone, so a file deleted
    there on purpose stays deleted. Returns the number of files added."""
    if not ((folder / MARK).is_file() or not files(folder, pattern)) or not Path(_tool()).exists():
        return 0
    archive = archive_for(root, folder / "x")
    legacy = root / ARCHIVES / "scripts.7z"
    if folder == root / "scripts" / "figs" and legacy.is_file():
        if archive.is_file():
            listing = subprocess.run([_tool(), "l", "-ba", str(archive), str(folder.relative_to(root) / pattern)],
                                     cwd=root, capture_output=True)
            if listing.returncode:
                raise ValueError(f"7-Zip list failed ({listing.returncode})")
            if not listing.stdout.strip():
                archive = legacy
        else:
            archive = legacy
    if not archive.is_file():
        return 0
    before = set(files(folder, pattern))
    result = subprocess.run([_tool(), "x", str(archive), f"-o{root}", "-aos", "-y",
                             str(folder.relative_to(root) / pattern)], cwd=root,
                            stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    if result.returncode not in (0, 1):  # 1: warnings, e.g. no file matched
        raise ValueError(f"7-Zip extract failed ({result.returncode})")
    (folder / MARK).unlink(missing_ok=True)
    return len(set(files(folder, pattern)) - before)


def pack_release(pdfs: list[Path]) -> list[Path]:
    """Pack only this render's outputs, with flat member names; keep the originals."""
    if not pdfs:
        raise ValueError("No release PDFs to pack")
    destination = pdfs[0].parent
    groups = {
        "tasklog.7z": [file for pdf in pdfs for file in
                       (pdf.with_name(pdf.stem + "-report.json"), pdf.with_name(pdf.stem + "-CREDITS.tsv"))],
        "release_pub.7z": pdfs,
    }
    for members in groups.values():
        if len({file.name for file in members}) != len(members):
            raise ValueError("Duplicate release archive member")
        for file in members:
            if file.parent != destination or file.is_symlink() or not file.is_file():
                raise ValueError(f"Missing, linked or misplaced release file: {file}")
    tool = _tool()

    def run(*args: str) -> None:
        result = subprocess.run([tool, *args], cwd=destination, stdout=subprocess.DEVNULL,
                                stdin=subprocess.DEVNULL)
        if result.returncode:
            raise ValueError(f"Release 7-Zip {args[0]} failed ({result.returncode})")

    with tempfile.TemporaryDirectory(prefix=".pack-", dir=destination) as folder:
        staged = []
        for name, members in groups.items():
            archive = Path(folder) / name
            expected = {file.name: digest(file) for file in members}
            run("a", "-t7z", "-mx=9", "-mtm=off", str(archive), *(file.name for file in members))
            restored = Path(folder) / (name + "-restore")
            run("x", str(archive), f"-o{restored}", "-y")
            actual = {str(file.relative_to(restored)): digest(file)
                      for file in restored.rglob("*") if file.is_file()}
            if actual != expected:
                raise ValueError(f"Restored {name} differs from release files; previous archives preserved")
            staged.append((archive, destination / name))
        for archive, target in staged:
            archive.replace(target)
    return [target for _, target in staged]


def pack(root: Path, fonts: dict[str, str], inputs: dict[str, str], figures: Path, data: list[Path] = ()) -> list[Path]:
    """Write ultra-compressed asset archives into 7z\\. Each is extracted to a temporary
    folder and compared file by file with `inputs` before it replaces the previous one."""
    tool = _tool()
    names = {Path(name) for name in fonts}
    names.update(path.relative_to(root) for path in data)
    for key in inputs:
        item = Path(key)
        if (root / item).parent == figures and item.suffix == ".svg":
            if not re.fullmatch(r"[\w-]+\.svg", item.name):
                raise ValueError(f"Unexpected SVG name: {item}")
            names.add(item)
    for name in names:
        path = root / name
        if path.resolve() != path or not path.is_file() or str(name) not in inputs:
            raise ValueError(f"Missing or linked render asset: {name}")

    def run(*args: str) -> None:
        result = subprocess.run([tool, *args], cwd=root, stdout=subprocess.DEVNULL,
                                stdin=subprocess.DEVNULL)
        if result.returncode:
            raise ValueError(f"7-Zip {args[0]} failed ({result.returncode})")

    groups: dict[str, set[Path]] = {}
    for name in names:
        groups.setdefault(archive_for(root, root / name).stem, set()).add(name)
    (root / ARCHIVES).mkdir(exist_ok=True)
    targets = []
    with tempfile.TemporaryDirectory(dir=root, prefix=".pack-") as folder:
        for group, members in sorted(groups.items()):
            target = root / ARCHIVES / f"{group}.7z"
            archive = Path(folder) / target.name
            listing = Path(folder) / f"{group}.txt"
            listing.write_text("\n".join(sorted(map(str, members))), encoding="utf-8")
            run("a", "-t7z", "-mx=9", "-mtm=off", "-scsUTF-8", str(archive), f"@{listing}")
            restored = Path(folder) / "restore" / group
            run("x", str(archive), f"-o{restored}", "-y")
            actual = {p.relative_to(restored): digest(p) for p in restored.rglob("*") if p.is_file()}
            if actual != {name: inputs[str(name)] for name in members}:
                raise ValueError(f"Restored {target.name} differs from the inputs; previous archives preserved")
            targets.append((archive, target))
        for archive, target in targets:
            archive.replace(target)
    return [target for _, target in targets]
