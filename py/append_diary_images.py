"""diary/image/tmp のスクリーンショットを diary.md に追記する。

ファイル名先頭14桁（YYYYMMDDHHMMSS）から撮影日を読み取り、日記の日数
（1日目 = 2026-05-01）に変換してグルーピングし、`## N日目` セクションとして
`diary/diary.md` 末尾に追記したうえで、実ファイルを `diary/image/tmp/` から
`diary/image/` 直下へ移動する。

リポジトリルート（blue-rose/）から実行する想定:
    python py/append_diary_images.py
    python py/append_diary_images.py --dry-run
"""
import argparse
import re
import shutil
from datetime import date, datetime
from pathlib import Path

DIARY_PATH = Path("diary/diary.md")
TMP_DIR = Path("diary/image/tmp")
IMAGE_DIR = Path("diary/image")

DAY1 = date(2026, 5, 1)

_FILENAME_RE = re.compile(r"^(\d{14})")
_DAY_HEADER_RE = re.compile(r"^##\s*(\d+)\s*日目", re.MULTILINE)


def parse_capture_date(filename: str) -> date:
    """ファイル名先頭14桁（YYYYMMDDHHMMSS）から撮影日を取り出す。

    形式に合致しない場合は ValueError を送出する（黙ってスキップしない）。
    """
    m = _FILENAME_RE.match(filename)
    if not m:
        raise ValueError(f"タイムスタンプ形式のファイル名ではない: {filename!r}")
    return datetime.strptime(m.group(1)[:8], "%Y%m%d").date()


def day_number(d: date) -> int:
    """1日目=2026-05-01を起点とした日記の日数を返す。"""
    return (d - DAY1).days + 1


def collect_tmp_images(tmp_dir: Path) -> dict[int, list[Path]]:
    """tmp_dir内の画像を撮影日ごとにグルーピングし、日数昇順の辞書で返す。

    各グループ内はファイル名（＝撮影時刻）昇順。
    """
    groups: dict[int, list[Path]] = {}
    for path in sorted(tmp_dir.iterdir()):
        if not path.is_file():
            continue
        d = parse_capture_date(path.name)
        groups.setdefault(day_number(d), []).append(path)
    for paths in groups.values():
        paths.sort(key=lambda p: p.name)
    return dict(sorted(groups.items()))


def existing_day_numbers(diary_text: str) -> set[int]:
    """diary.md本文から既存の `## N日目` の日数集合を返す。"""
    return {int(m.group(1)) for m in _DAY_HEADER_RE.finditer(diary_text)}


def render_sections(groups: dict[int, list[Path]]) -> str:
    """day番号昇順のMarkdownセクション群を生成する。"""
    blocks = []
    for day, paths in groups.items():
        lines = [f"## {day}日目", ""]
        lines += [f"![](./image/{p.name})  " for p in paths]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def append_to_diary(diary_path: Path, sections: str) -> None:
    """diary.mdの末尾に空行1つを挟んでsectionsを追記する。"""
    current = diary_path.read_text(encoding="utf-8")
    diary_path.write_text(current.rstrip("\n") + "\n\n" + sections, encoding="utf-8")


def move_images(image_dir: Path, groups: dict[int, list[Path]]) -> None:
    """グループ化された画像ファイルをimage_dir直下へ移動する。

    移動先に同名ファイルが既に存在する場合は FileExistsError で中断する。
    """
    for paths in groups.values():
        for src in paths:
            dst = image_dir / src.name
            if dst.exists():
                raise FileExistsError(f"移動先に同名ファイルが既に存在する: {dst}")
    for paths in groups.values():
        for src in paths:
            shutil.move(str(src), str(image_dir / src.name))


def main() -> None:
    """CLIエントリポイント。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run", action="store_true", help="書き込み・移動を行わず内容のみ表示"
    )
    args = parser.parse_args()

    groups = collect_tmp_images(TMP_DIR)
    if not groups:
        print("image/tmp に処理対象の画像がない")
        return

    diary_text = DIARY_PATH.read_text(encoding="utf-8")
    conflicts = existing_day_numbers(diary_text) & set(groups.keys())
    if conflicts:
        raise ValueError(f"diary.mdに既に存在する日数と衝突: {sorted(conflicts)}")

    sections = render_sections(groups)

    if args.dry_run:
        print(sections)
        print("移動予定ファイル:")
        for day, paths in groups.items():
            for p in paths:
                print(f"  {day}日目: {p}")
        return

    append_to_diary(DIARY_PATH, sections)
    move_images(IMAGE_DIR, groups)
    total = sum(len(paths) for paths in groups.values())
    print(f"{len(groups)}セクション・{total}枚を追記・移動した: {sorted(groups.keys())}")


if __name__ == "__main__":
    main()
