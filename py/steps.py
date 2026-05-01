"""青バラ繁殖計画 - 9STEP + 1選別ステップの定義。

元データ: docs/青バラ交配ルート.txt
表記はCLAUDE.md準拠 R{0-2}Y{0-2}W{0-2}S{0-2}。
"""
from dataclasses import dataclass, field
from fractions import Fraction
from genotype import Genotype


SEEDS: dict[str, Genotype] = {
    "白種": Genotype(0, 0, 1, 0),
    "黄種": Genotype(0, 2, 0, 0),
    "赤種": Genotype(2, 0, 0, 1),
}


@dataclass(frozen=True)
class Target:
    label: str
    genotype: Genotype
    expected_prob: Fraction


@dataclass(frozen=True)
class Step:
    no: float
    title: str
    parent_a: str
    parent_b: str
    targets: tuple[Target, ...]
    note: str = ""


STEPS: tuple[Step, ...] = (
    Step(
        no=1,
        title="紫①を作る",
        parent_a="白種",
        parent_b="白種",
        targets=(Target("紫①", Genotype(0, 0, 2, 0), Fraction(1, 4)),),
    ),
    Step(
        no=2,
        title="白②を作る",
        parent_a="白種",
        parent_b="黄種",
        targets=(Target("白②", Genotype(0, 1, 1, 0), Fraction(1, 2)),),
        note="種だけで作れる主ルート。STEP 2-alt（紫①×黄種）の方が 100% で効率的。",
    ),
    Step(
        no=2.1,
        title="[代替] 白②を作る（紫①使用）",
        parent_a="紫①",
        parent_b="黄種",
        targets=(Target("白②", Genotype(0, 1, 1, 0), Fraction(1, 1)),),
        note="紫①が手に入っていれば、こちらの方が 100% で効率的。",
    ),
    Step(
        no=3,
        title="紫③を作る",
        parent_a="紫①",
        parent_b="白②",
        targets=(Target("紫③", Genotype(0, 1, 2, 0), Fraction(1, 4)),),
        note="同じ遺伝子の別の紫と見た目で判別不可。次の選別ステップで Y=1 を確認する。",
    ),
    Step(
        no=3.5,
        title="[選別] 黄'を作って紫③を確定",
        parent_a="紫③",
        parent_b="黄種",
        targets=(Target("黄'", Genotype(0, 2, 1, 0), Fraction(1, 2)),),
        note="紫③候補が本当に Y=1 を持つかの選別。黄' が出ない場合、その個体は紫③ではない。"
        "黄' は STEP 4 の代替親としても使える。",
    ),
    Step(
        no=4,
        title="白④を作る",
        parent_a="紫③",
        parent_b="紫③",
        targets=(Target("白④", Genotype(0, 2, 2, 0), Fraction(1, 4)),),
        note="紫③×紫③の主ルート。STEP 4-alt（黄'×黄'）でも同確率 25%。",
    ),
    Step(
        no=4.1,
        title="[代替] 白④を作る（黄'使用）",
        parent_a="黄'",
        parent_b="黄'",
        targets=(Target("白④", Genotype(0, 2, 2, 0), Fraction(1, 4)),),
        note="STEP 3.5 の選別で得た黄'同士の交配。確率は同じ 25%。",
    ),
    Step(
        no=5,
        title="橙⑤を作る",
        parent_a="黄種",
        parent_b="赤種",
        targets=(Target("橙⑤", Genotype(1, 1, 0, 0), Fraction(1, 2)),),
    ),
    Step(
        no=6,
        title="橙'(発展形)を作る",
        parent_a="橙⑤",
        parent_b="橙⑤",
        targets=(
            Target("橙'(a)", Genotype(2, 1, 0, 0), Fraction(1, 8)),
            Target("橙'(b)", Genotype(1, 2, 0, 0), Fraction(1, 8)),
            Target("橙'(c)", Genotype(2, 2, 0, 0), Fraction(1, 16)),
        ),
        note="橙' は 3 種の発展形オレンジ。特に 橙'(c) R2Y2W0S0 は STEP 7 を 100% 化できる。",
    ),
    Step(
        no=7,
        title="橙⑦を作る",
        parent_a="橙⑤",
        parent_b="白④",
        targets=(Target("橙⑦", Genotype(1, 2, 1, 0), Fraction(1, 4)),),
        note="橙⑤×白④の主ルート。STEP 7-alt（橙'(c)×白④）なら 100%。",
    ),
    Step(
        no=7.1,
        title="[代替] 橙⑦を作る（橙'(c)使用）",
        parent_a="橙'(c)",
        parent_b="白④",
        targets=(Target("橙⑦", Genotype(1, 2, 1, 0), Fraction(1, 1)),),
        note="STEP 6 で得た橙'(c) R2Y2W0S0 を使えば 100% で橙⑦が出る。",
    ),
    Step(
        no=8,
        title="赤⑧を作る",
        parent_a="橙⑦",
        parent_b="白④",
        targets=(Target("赤⑧", Genotype(1, 2, 2, 0), Fraction(1, 4)),),
    ),
    Step(
        no=9,
        title="青バラを作る",
        parent_a="赤⑧",
        parent_b="赤⑧",
        targets=(Target("青", Genotype(2, 2, 2, 0), Fraction(1, 4)),),
        note="最終STEP。青バラ同士の交配は以降 100% 青になる。",
    ),
)
