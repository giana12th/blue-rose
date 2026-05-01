"""青バラ繁殖計画 markdown 生成エントリポイント。

実行方法:
    python py/build_plan.py
"""
from pathlib import Path
import color_lookup
import md_renderer
from steps import SEEDS, STEPS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "docs" / "ACNH_ACNL Flower Genes - Roses.csv"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "青バラ繁殖計画.md"


def main() -> None:
    color_table = color_lookup.load_color_table(CSV_PATH)
    md = md_renderer.render(SEEDS, STEPS, color_table)
    OUTPUT_PATH.write_text(md, encoding="utf-8")
    print(f"生成: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
