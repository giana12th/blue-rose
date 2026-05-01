"""青バラ繁殖計画 markdown 整形モジュール。"""
from fractions import Fraction
from genotype import Genotype
from steps import Step, Target
from punnett import cross
from color_lookup import color_of


def _fmt_prob(p: Fraction) -> str:
    """確率を '25%' や '6.25%' のような表記に変換。"""
    pct = p * 100
    f = float(pct)
    if f == int(f):
        return f"{int(f)}%"
    return f"{f:g}%"


def _seed_label(gt: Genotype, seeds: dict[str, Genotype]) -> str | None:
    for name, g in seeds.items():
        if g == gt:
            return name
    return None


def _render_seeds_table(
    seeds: dict[str, Genotype],
    color_table: dict[Genotype, tuple[str, bool]],
) -> str:
    lines = ["## 種バラ", "", "| 名称 | 遺伝子 | 色 |", "|------|--------|-----|"]
    for name, gt in seeds.items():
        lines.append(f"| {name} | {gt} | {color_of(gt, color_table)} |")
    return "\n".join(lines)


def _render_step(
    step: Step,
    registry: dict[str, Genotype],
    seeds: dict[str, Genotype],
    color_table: dict[Genotype, tuple[str, bool]],
) -> str:
    pa_gt = registry[step.parent_a]
    pb_gt = registry[step.parent_b]

    no_label = f"STEP {step.no:g}"
    out = [f"### {no_label} ─ {step.title}", ""]

    out.append("**親**")
    out.append("")
    out.append("| 親A | 親B |")
    out.append("|-----|-----|")
    out.append(
        f"| {pa_gt}（{step.parent_a}・{color_of(pa_gt, color_table)}） "
        f"| {pb_gt}（{step.parent_b}・{color_of(pb_gt, color_table)}） |"
    )
    out.append("")

    out.append("**子（全パターン）**")
    out.append("")
    out.append("| 遺伝子 | 色 | 確率 | 備考 |")
    out.append("|--------|----|------|------|")

    children = cross(pa_gt, pb_gt)
    target_by_gt = {t.genotype: t for t in step.targets}

    def sort_key(item: tuple[Genotype, Fraction]) -> tuple:
        gt, prob = item
        is_target = gt in target_by_gt
        # ★目標 → 確率降順 → 遺伝子辞書順
        return (0 if is_target else 1, -prob, gt)

    for gt, prob in sorted(children.items(), key=sort_key):
        color = color_of(gt, color_table)
        notes: list[str] = []
        is_target = gt in target_by_gt
        seed_name = _seed_label(gt, seeds)
        known_label = next(
            (n for n, g in registry.items() if g == gt and n not in seeds),
            None,
        )

        if is_target:
            label = target_by_gt[gt].label
            gene_cell = f"**{gt}（{label}）**"
            color_cell = f"**{color}**"
            prob_cell = f"**{_fmt_prob(prob)}**"
            notes.append("★目標")
        else:
            gene_cell = str(gt)
            color_cell = color
            prob_cell = _fmt_prob(prob)

        if seed_name and not is_target:
            notes.append(f"{seed_name}と同一")
        elif known_label and not is_target:
            notes.append(f"{known_label}と同一")

        note_cell = " / ".join(notes)
        out.append(f"| {gene_cell} | {color_cell} | {prob_cell} | {note_cell} |")

    if step.note:
        out.append("")
        out.append(f"> {step.note}")
    return "\n".join(out)


def render(
    seeds: dict[str, Genotype],
    steps: tuple[Step, ...],
    color_table: dict[Genotype, tuple[str, bool]],
) -> str:
    """繁殖計画 markdown 全文を生成する。"""
    registry: dict[str, Genotype] = dict(seeds)

    parts: list[str] = []
    parts.append(_render_seeds_table(seeds, color_table))
    parts.append("\n---\n")
    parts.append("## 交配ステップ")
    parts.append("\n---\n")

    for step in steps:
        if step.parent_a not in registry:
            raise KeyError(f"STEP {step.no}: 親A '{step.parent_a}' が未登録")
        if step.parent_b not in registry:
            raise KeyError(f"STEP {step.no}: 親B '{step.parent_b}' が未登録")

        parts.append(_render_step(step, registry, seeds, color_table))
        parts.append("\n---\n")

        for t in step.targets:
            if t.label not in registry:
                registry[t.label] = t.genotype

    return "\n".join(parts) + "\n"
