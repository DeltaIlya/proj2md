from pathlib import Path
import sys

LANG_BY_EXT = {
    ".xml": "xml",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".java": "java",
    ".gradle": "groovy",
    ".json": "json",
    ".properties": "properties",
    ".pro": "proguard",
    ".py": "python",
    ".sql": "sql",
}

ALLOWED_RES_PREFIXES = ("layout", "values", "menu", "navigation", "xml")
SKIP_DIRS = {"build", ".gradle", ".idea", ".git", "__pycache__", "node_modules"}

OUTPUT_DIR = Path(__file__).resolve().parent / "output_md"


def should_include(file_path: Path, target_dir: Path) -> bool:
    if not file_path.is_file():
        return False
    if file_path.suffix.lower() not in LANG_BY_EXT:
        return False

    rel = file_path.relative_to(target_dir)
    parts_lower = tuple(p.lower() for p in rel.parts)
    if any(part in SKIP_DIRS for part in parts_lower):
        return False

    if "src" in parts_lower:
        for i in range(len(parts_lower) - 1):
            if parts_lower[i] == "src":
                if parts_lower[i + 1] != "main":
                    return False
                inside_main = parts_lower[i + 2 :]
                if not inside_main:
                    return False
                if inside_main[0] == "androidmanifest.xml":
                    return True
                if inside_main[0] in {"java", "kotlin"}:
                    return True
                if inside_main[0] == "res" and len(inside_main) >= 2:
                    res_folder = inside_main[1].split("-")[0]
                    return res_folder in ALLOWED_RES_PREFIXES
                return False
        return False

    return True


def file_sort_key(file_path: Path, target_dir: Path) -> tuple:
    low = file_path.relative_to(target_dir).as_posix().lower()
    if low.endswith("androidmanifest.xml"):
        group = 0
    elif "/java/" in low or "/kotlin/" in low:
        group = 1
    elif "/res/layout" in low:
        group = 2
    elif "/res/values" in low:
        group = 3
    else:
        group = 4
    return (group, low)


def detect_project_root(target_dir: Path) -> Path:
    for candidate in (target_dir, *target_dir.parents):
        if (candidate / "settings.gradle.kts").exists() or (candidate / "settings.gradle").exists():
            return candidate.parent
    return target_dir.parent


def export_dir_to_md(dir_path: str | Path, output_name: str) -> Path:
    target_dir = Path(str(dir_path).strip().strip('"').strip("'")).expanduser().resolve()
    if not target_dir.is_dir():
        raise FileNotFoundError(f"Каталог не найден: {target_dir}")

    file_name = output_name.strip()
    if not file_name.lower().endswith(".md"):
        file_name += ".md"

    project_root = detect_project_root(target_dir)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUTPUT_DIR / Path(file_name).name

    files = [p for p in target_dir.rglob("*") if should_include(p, target_dir)]
    files.sort(key=lambda p: file_sort_key(p, target_dir))

    blocks = []
    for file_path in files:
        rel_path = file_path.relative_to(project_root).as_posix()
        lang = LANG_BY_EXT.get(file_path.suffix.lower(), "")
        content = file_path.read_text(encoding="utf-8", errors="replace").rstrip("\r\n")
        fence_len = 3
        while "`" * fence_len in content:
            fence_len += 1
        fence = "`" * fence_len
        blocks.append(f"{rel_path}\n{fence} {lang}\n{content}\n{fence}")

    text = "\n\n".join(blocks) + "\n" if blocks else ""
    out_file.write_text(text, encoding="utf-8")
    return out_file


def main() -> None:
    if len(sys.argv) >= 3:
        dir_path = sys.argv[1]
        output_name = sys.argv[2]
    else:
        dir_path = input("Введите путь до каталога: ")
        output_name = input('Введите название выходного файла (например, "Мой проект".md): ')

    out_file = export_dir_to_md(dir_path, output_name)
    print(f"Готово: {out_file}")


if __name__ == "__main__":
    # main()
    tasks = [
        (r"D:\DeltaIlya\MobileDevelopment\lr11_communal", "Проект ЛР 11 - Коммунальные платежи"),
        (r"D:\DeltaIlya\MobileDevelopment\lr12_cosmetics", "Проект ЛР 12 - Хендмейд косметика"),
        (r"D:\DeltaIlya\MobileDevelopment\lr13_compass", "Проект ЛР 13 - Анимированный компас"),
    ]

    for dir_path, output_name in tasks:
        out_file = export_dir_to_md(dir_path, output_name)
        print(f"Готово: {out_file}")
