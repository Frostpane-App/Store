"""Checks every plugin and theme and writes index.json, which Frostpane reads.

    python tools/build_index.py          check and write index.json
    python tools/build_index.py --check  only check (pull requests)
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PERMISSIONS = {"system", "apps", "taskbar", "power", "files", "status", "settings"}
RESERVED = {"dock", "start", "topbar", "files", "status", "settings"}  # shipped with Frostpane
TYPES = {".lua", ".json", ".md", ".png", ".jpg"}
PLUGIN_LIMIT, THEME_LIMIT, MOST_FILES = 5 << 20, 64 << 10, 100
ID = re.compile(r"[a-z0-9-]{1,40}")
DEVICE = re.compile(r"(CON|PRN|AUX|NUL|COM.|LPT.)(\.|$)", re.I)


class Problem(Exception):
    pass


def need(ok: object, message: str) -> None:
    if not ok:
        raise Problem(message)


def read_json(file: Path) -> dict:
    try:
        data = json.loads(file.read_bytes().decode("utf-8"))
    except (OSError, ValueError) as e:
        raise Problem(f"{file.name}: {e}") from e
    need(isinstance(data, dict), f"{file.name} must be an object")
    return data


def text(data: dict, key: str, most: int = 300) -> str:
    value = data.get(key)
    need(isinstance(value, str) and 0 < len(value.encode()) <= most, f"missing or too long: {key}")
    return value


def describe(file: Path, path: str) -> dict:
    data = file.read_bytes()
    return {"path": path, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def plugin(folder: Path) -> dict:
    need(ID.fullmatch(folder.name), "the folder name may contain only a-z, 0-9 and hyphens")
    need(folder.name not in RESERVED, "this id belongs to a plugin shipped with Frostpane")
    m = read_json(folder / "manifest.json")
    need(m.get("id") == folder.name, "id must be the same as the folder name")
    for name in ("README.md", "LICENSE", "src/main.lua"):
        need((folder / name).is_file(), f"missing {name}")
    need(re.fullmatch(r"\d+(\.\d+){0,3}", text(m, "version", 30)), "version must look like 1.2.0")
    permissions = m.get("permissions", [])
    need(isinstance(permissions, list) and set(permissions) <= PERMISSIONS, "unknown permission")
    files = []
    for f in sorted(folder.rglob("*")):
        path = f.relative_to(folder).as_posix()
        need(not f.is_symlink(), f"{path}: links are not allowed")
        if f.is_dir():
            continue
        need(path == "LICENSE" or f.suffix in TYPES, f"{path}: only {', '.join(sorted(TYPES))} files are allowed")
        for part in path.split("/"):
            need(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", part) and part[-1] != "." and not DEVICE.match(part),
                 f"{path}: invalid name")
        files.append(describe(f, path))
    need(len(files) <= MOST_FILES, f"more than {MOST_FILES} files")
    need(sum(f["size"] for f in files) <= PLUGIN_LIMIT, "larger than 5 MB")
    out = {"id": folder.name, "name": text(m, "name"), "version": m["version"], "author": text(m, "author"),
           "description": text(m, "description"), "permissions": sorted(permissions)}
    out |= {k: m[k] for k in ("icon", "color") if k in m}
    translations = {}
    for f in sorted((folder / "lang").glob("*.json")):
        phrases = read_json(f)
        mine = {k: phrases[m[k]] for k in ("name", "description") if m[k] in phrases}
        if mine:
            translations[f.stem] = mine
    if translations:
        out["translations"] = translations
    return out | {"files": files}


def theme(file: Path) -> dict:
    need(ID.fullmatch(file.stem) and file.suffix == ".json", "expected <id>.json with a-z, 0-9 and hyphens")
    t = read_json(file)
    entry = describe(file, file.name)
    need(entry["size"] <= THEME_LIMIT, "larger than 64 kB")
    return {"id": file.stem, "name": text(t, "name", 60), "author": text(t, "author")} | entry


def collect(folder: str, read, wanted) -> tuple[list, int]:
    found, bad = [], 0
    for item in sorted((ROOT / folder).iterdir()):
        if not wanted(item):
            continue
        try:
            found.append(read(item))
            print(f"ok     {folder}/{item.name}")
        except Problem as e:
            bad += 1
            print(f"ERROR  {folder}/{item.name}: {e}")
    return found, bad


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    plugins, a = collect("plugins", plugin, Path.is_dir)
    themes, b = collect("themes", theme, Path.is_file)
    if a + b:
        return 1
    if "--check" not in sys.argv:
        index = {"format": 1, "plugins": plugins, "themes": themes}
        (ROOT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                         newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
