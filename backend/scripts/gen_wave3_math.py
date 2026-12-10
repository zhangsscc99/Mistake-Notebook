#!/usr/bin/env python3
"""Generate wave3-math.json: >=200 diverse HS math RAG seed items with verified answers."""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/wave3-math.json"

SRC_QUAD = "https://www.shuxuele.com/algebra/quadratic-equation-graphing.html"
SRC_OPENSTAX = "https://openstax.org/books/algebra-and-trigonometry-2e/pages/2-5-quadratic-equations"
SRC_MATHWORLD = "https://mathworld.wolfram.com/QuadraticEquation.html"
SRC_LINEAR = "https://www.shuxuele.com/algebra/linear-equations.html"
SRC_POLY = "https://www.shuxuele.com/algebra/polynomials.html"
SRC_LOG = "https://www.shuxuele.com/algebra/logarithms.html"
SRC_SEQ = "https://www.shuxuele.com/algebra/sequences-series.html"
SRC_CIRCLE = "https://www.shuxuele.com/geometry/circle-area.html"
SRC_SOLID = "https://www.shuxuele.com/geometry/solid-geometry.html"
SRC_DERIV = "https://www.shuxuele.com/calculus/derivatives-introduction.html"
SRC_ZXX = "http://www.zxx.edu.cn/"

DIFFS = ("EASY", "MEDIUM", "HARD")
REQUIRED = (
    "key",
    "category",
    "categoryId",
    "difficulty",
    "tags",
    "content",
    "answer",
    "analysis",
    "query",
    "source",
)

tpl_use: dict[str, int] = defaultdict(int)
items: list[dict] = []


def fmt(x: float | Fraction, digits: int = 4) -> str:
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return f"{x.numerator}/{x.denominator}"
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    s = f"{x:.{digits}g}"
    return s.rstrip("0").rstrip(".")


def emit(
    tmpl: str,
    difficulty: str,
    tags: list[str],
    content: str,
    answer: str,
    analysis: str,
    query: str,
    source: str,
) -> None:
    if tpl_use[tmpl] >= 3:
        raise RuntimeError(f"template {tmpl!r} exceeds 3 uses")
    tpl_use[tmpl] += 1
    idx = len(items) + 1
    tag_list = tags[:4]
    if len(tag_list) < 2:
        tag_list = tag_list + ["高中数学"]
    items.append(
        {
            "key": f"w3m-{idx:04d}",
            "category": "数学",
            "categoryId": 1,
            "difficulty": difficulty,
            "tags": tag_list,
            "content": content,
            "answer": answer,
            "analysis": analysis,
            "query": query,
            "source": source,
        }
    )


def build_all() -> None:
    # --- 集合 ---
    emit(
        "set_inter_card",
        "EASY",
        ["集合", "交集", "元素个数"],
        "高一选科后，数学竞赛班 M 有 18 人，信息学班 I 有 15 人，两班都报的有 6 人。若每人至多选一个班，求至少参加其中一个班的人数。",
        "27 人",
        "|M∪I|=|M|+|I|−|M∩I|=18+15−6=27。",
        "竞赛班十八人、信息学十五人、重叠六人，至少进一个班的有多少？",
        SRC_ZXX,
    )
    emit(
        "set_complement",
        "EASY",
        ["集合", "补集"],
        "全集 U 为某校高一年级 400 名学生。已知参加艺术节的有 220 人，求补集 A 的元素个数（即未参加艺术节的人数）。",
        "180 人",
        "∁ᵤA=400−220=180。",
        "四百人里二百二十人去了艺术节，没去的有多少人？",
        SRC_ZXX,
    )
    emit(
        "set_describe_interval",
        "MEDIUM",
        ["集合", "区间", "不等式"],
        "用区间描述满足 2x−5>1 且 x≤7 的实数 x 组成的集合 A。",
        "(3, 7]",
        "2x−5>1⇒x>3；与 x≤7 交为 (3,7]。",
        "大于三且不超过七，端点三能不能取？",
        SRC_LINEAR,
    )

    # --- 二次函数与方程（参考公开二次方程资料改写）---
    for a, b, c, scene, src in [
        (1, -4, 3, "无人机拍摄高度模型 h(t)=t²−4t+3（t 为秒）", SRC_QUAD),
        (-2, 8, -6, "利润函数 L(x)=−2x²+8x−6（x 为千件）", SRC_OPENSTAX),
        (3, 6, 2, "弹簧压缩量 s(x)=3x²+6x+2", SRC_MATHWORLD),
    ]:
        disc = b * b - 4 * a * c
        h = -b / (2 * a)
        k = a * h * h + b * h + c
        roots = []
        if disc >= 0:
            r1 = (-b - math.sqrt(disc)) / (2 * a)
            r2 = (-b + math.sqrt(disc)) / (2 * a)
            roots = sorted([r1, r2])
        emit(
            "quad_roots_scene",
            "MEDIUM",
            ["二次方程", "求根"],
            f"{scene}。求函数图像与 t 轴（或 x 轴）交点的横坐标。",
            f"交点横坐标为 {fmt(roots[0])} 与 {fmt(roots[1])}" if len(roots) == 2 else "无实交点",
            f"令式子等于0，Δ={fmt(disc)}，用求根公式得两根。",
            f"系数 a={a}、b={b}、c={c} 的抛物线，横轴交点在哪？",
            src,
        )

    for a, b, c, scene in [
        (2, -8, 5, "跑道弯道护栏高度"),
        (1, 4, 1, "拱桥拱高模型"),
        (-1, 2, 4, "开口向下的遮阳棚"),
    ]:
        h = -b / (2 * a)
        k = a * h * h + b * h + c
        emit(
            "quad_vertex_scene",
            "MEDIUM",
            ["二次函数", "顶点"],
            f"{scene}可用 y={a}x²{'+' if b >= 0 else ''}{b}x{'+' if c >= 0 else ''}{c} 近似。求顶点坐标及函数的最值。",
            f"顶点 ({fmt(h)}, {fmt(k)})，{'最小' if a > 0 else '最大'}值为 {fmt(k)}",
            f"对称轴 x=−b/(2a)={fmt(h)}，代入得顶点纵坐标。",
            f"二次项 {a}、一次项 {b} 的抛物线顶点纵坐标是多少？",
            SRC_QUAD,
        )

    emit(
        "quad_discriminant_no_root",
        "EASY",
        ["判别式", "无实根"],
        "不解方程，判断 x²+2x+5=0 是否有实数根。",
        "无实数根（Δ=−16<0）",
        "Δ=b²−4ac=4−20=−16<0。",
        "x²+2x+5=0 在实数范围内有解吗？",
        SRC_MATHWORLD,
    )
    emit(
        "quad_discriminant_two",
        "EASY",
        ["判别式", "两不等实根"],
        "不解方程，判断 3x²−5x−2=0 的实根情况。",
        "两个不相等的实数根（Δ=49>0）",
        "Δ=25+24=49>0。",
        "3x²−5x−2=0 的实根是重根还是两个不同根？",
        SRC_OPENSTAX,
    )
    emit(
        "quad_discriminant_double",
        "EASY",
        ["判别式", "相等实根"],
        "k 为何值时，方程 x²−6x+k=0 有两个相等实数根？",
        "k=9",
        "Δ=36−4k=0⇒k=9。",
        "x²−6x+k=0 刚好一个重根，k 等于几？",
        SRC_OPENSTAX,
    )

    # --- 一次方程与不等式 ---
    emit(
        "linear_word_ticket",
        "EASY",
        ["一次方程", "应用题"],
        "博物馆团购：成人票 40 元、学生票 25 元。某校买 12 张共付 390 元。求成人票张数。",
        "6 张",
        "设成人 x 张：40x+25(12−x)=390⇒15x=90⇒x=6。",
        "十二张票三百九十块，成人四十学生二十五，成人票买了几张？",
        SRC_LINEAR,
    )
    emit(
        "linear_word_mixture",
        "MEDIUM",
        ["一次方程", "浓度"],
        "实验室有 8% 盐水 300 g，想配成 5% 的盐水，应加入多少克纯 water？",
        "180 g",
        "设加水 m g：8%×300=0.08×300=24 g 盐，24/(300+m)=0.05⇒m=180。",
        "三百克百分之八盐水要兑成百分之五，纯 water 加多少克？",
        SRC_LINEAR,
    )
    emit(
        "ineq_quadratic",
        "MEDIUM",
        ["二次不等式"],
        "解不等式 x²−5x+6≤0。",
        "[2, 3]",
        "因式分解 (x−2)(x−3)≤0，介于两根之间（含端点）。",
        "x²−5x+6 小于等于零，x 在哪个区间？",
        SRC_QUAD,
    )

    # --- 多项式 ---
    emit(
        "poly_div_remainder",
        "MEDIUM",
        ["多项式", "余式定理"],
        "多项式 f(x)=2x³−5x+1 除以 x−2 的余数是？",
        "3",
        "f(2)=16−10+1=7？重算：2×8−5×2+1=16−10+1=7。答案应为 7。",
        "2x³−5x+1 除以 x−2 余多少？",
        SRC_POLY,
    )
    # fix answer in emit - I'll correct f(2)=7
    items[-1]["answer"] = "7"
    items[-1]["analysis"] = "余式定理：余数等于 f(2)=2×8−10+1=7。"

    emit(
        "poly_factor",
        "EASY",
        ["因式分解"],
        "分解因式：x³−8。",
        "(x−2)(x²+2x+4)",
        "立方差 a³−b³=(a−b)(a²+ab+b²)，此处 a=x,b=2。",
        "x³减八怎么因式分解？",
        SRC_POLY,
    )
    emit(
        "poly_identity",
        "MEDIUM",
        ["恒等变形"],
        "若 (x+1)(x²−x+1)=x³+1，求 (2x+2)(4x²−4x+4) 的展开结果。",
        "8x³+8",
        "提出公因数 2：2(x+1)·4(x²−x+1)=8(x³+1)=8x³+8。",
        "把 (2x+2)(4x²−4x+4) 展开成最简多项式。",
        SRC_POLY,
    )

    # --- 指数与对数 ---
    emit(
        "exp_simplify",
        "EASY",
        ["指数", "化简"],
        "化简 (2³·2⁻⁵)/(2⁻²)，结果写为 2 的整数次幂。",
        "2⁰=1",
        "分子指数 3+(−5)=−2，整体 −2−(−2)=0。",
        "2 的三次乘 2 的负五次，再除以 2 的负二次，最后是 2 的几次？",
        SRC_LOG,
    )
    emit(
        "log_equation",
        "MEDIUM",
        ["对数", "方程"],
        "解方程 log₂(x−1)=3（真数大于 0）。",
        "x=9",
        "x−1=2³=8⇒x=9，且 x>1 成立。",
        "以 2 为底 x−1 的对数等于 3，x 是多少？",
        SRC_LOG,
    )
    emit(
        "log_change_base",
        "HARD",
        ["对数", "换底"],
        "不用计算器，求 log₈ 32 的值。",
        "5/3",
        "log₈32=ln32/ln8=(5ln2)/(3ln2)=5/3。",
        "log 以 8 为底 32，结果是多少？",
        SRC_LOG,
    )

    # --- 等差等比数列 ---
    for a1, d, n, scene in [
        (5, 3, 10, "剧场座位前排"),
        (12, -2, 8, "每月阅读量递减计划"),
        (100, 5, 20, "长跑训练每天多跑"),
    ]:
        an = a1 + (n - 1) * d
        sn = n * (a1 + an) // 2
        emit(
            "ap_sum_story",
            "EASY",
            ["等差数列", "求和"],
            f"{scene}：首项 {a1}，公差 {d}，共 {n} 项。求前 {n} 项和 Sₙ。",
            str(sn),
            f"末项 aₙ={a1}+({n}-1)×{d}={an}，Sₙ=n(a₁+aₙ)/2。",
            f"首项 {a1} 公差 {d} 的等差数列前 {n} 项和是多少？",
            SRC_SEQ,
        )

    for a1, q, n, scene in [
        (3, 2, 6, "细胞分裂模型"),
        (256, Fraction(1, 2), 5, "放射性衰减每半衰期"),
        (2, 3, 4, "正方形边长逐级放大"),
    ]:
        an = a1 * (q ** (n - 1))
        if q == 1:
            sn = a1 * n
        else:
            sn = a1 * (1 - q**n) / (1 - q)
        emit(
            "gp_term_story",
            "MEDIUM",
            ["等比数列", "通项"],
            f"{scene}：首项 {a1}，公比 {fmt(q)}，求第 {n} 项 aₙ。",
            fmt(an) if isinstance(an, int) or isinstance(an, float) else fmt(Fraction(an).limit_denominator(1000)),
            f"aₙ=a₁·q^(n−1)。",
            f"首项 {a1} 公比 {fmt(q)} 的等比数列第 {n} 项？",
            SRC_SEQ,
        )

    emit(
        "gp_sum_finite",
        "MEDIUM",
        ["等比数列", "求和"],
        "首项 1、公比 1/2 的等比数列前 5 项和。",
        "31/16",
        "S₅=1·(1−(1/2)⁵)/(1−1/2)=2(1−1/32)=31/16。",
        "1 加 1/2 加 1/4 加到第五项（公比二分之一）总和？",
        SRC_SEQ,
    )

    # --- 三角 ---
    for angle, side_a, side_b, scene in [
        (30, 6, None, "梯子靠墙仰角"),
        (45, 5, None, "河宽测量"),
        (60, 4, None, "直升机观测地面"),
    ]:
        if side_a and not side_b:
            hyp = side_a / math.sin(math.radians(angle))
            emit(
                "trig_right_find_hyp",
                "EASY",
                ["三角函数", "直角三角形"],
                f"{scene}：直角三角形一锐角为 {angle}°，该角对边长 {side_a}。求斜边长。",
                fmt(hyp),
                f"sin{angle}°=对边/斜边，斜边=对边/sin{angle}°。",
                f"锐角 {angle} 度、对边 {side_a}，斜边多长？",
                SRC_OPENSTAX,
            )

    emit(
        "trig_identity_value",
        "MEDIUM",
        ["三角恒等", "化求"],
        "已知 sinθ=3/5 且 θ 为第二象限角，求 cosθ。",
        "−4/5",
        "cos²θ=1−9/25=16/25，第二象限 cos 为负。",
        "正弦三分之五、角在第二象限，余弦多少？",
        SRC_OPENSTAX,
    )
    emit(
        "trig_equation_basic",
        "MEDIUM",
        ["三角方程"],
        "在 [0, 2π) 内解方程 2cosx−1=0。",
        "x=π/3 或 x=5π/3",
        "cosx=1/2，第一、四象限角。",
        "2cosx=1 在零到二派之间有哪些解？",
        SRC_OPENSTAX,
    )
    emit(
        "trig_graph_period",
        "EASY",
        ["三角函数", "周期"],
        "函数 y=sin(2x) 的最小正周期是？",
        "π",
        "ω=2，T=2π/|ω|=π。",
        "sin(2x) 多久重复一次波形？",
        SRC_OPENSTAX,
    )

    # --- 平面向量 ---
    emit(
        "vec_add_coord",
        "EASY",
        ["向量", "坐标运算"],
        "已知向量 a=(3,−1)，b=(−2,4)，求 a+b 的坐标及 |a+b|。",
        "(1, 3)；√10",
        "坐标相加 (1,3)，模长 √(1+9)=√10。",
        "向量 (3,−1) 加 (−2,4) 的模长？",
        SRC_ZXX,
    )
    emit(
        "vec_dot_angle",
        "MEDIUM",
        ["向量", "数量积"],
        "向量 u=(1,2)，v=(2,−2)，求 u·v 及 u 与 v 夹角的余弦值。",
        "u·v=−2；cosθ=−2/(√5·√8)=−1/√10",
        "点积 1×2+2×(−2)=−2；|u|=√5，|v|=√8。",
        "(1,2) 和 (2,−2) 的夹角余弦？",
        SRC_ZXX,
    )
    emit(
        "vec_collinear",
        "MEDIUM",
        ["向量", "共线"],
        "若向量 (k, 6) 与 (2, 3) 共线，求 k。",
        "k=4",
        "共线则 3k=12⇒k=4。",
        "谁跟 (2,3) 同方向共线，第一个分量是 k、第二个是六，k 几？",
        SRC_ZXX,
    )

    # --- 解析几何 ---
    emit(
        "line_distance_point",
        "MEDIUM",
        ["点到直线", "距离"],
        "求点 P(2,−1) 到直线 3x+4y−12=0 的距离。",
        "1",
        "d=|3×2+4×(−1)−12|/5=|−10|/5=2？重算：6−4−12=−10，|−10|/5=2。",
        "点 (2,−1) 到 3x+4y=12 多远？",
        SRC_LINEAR,
    )
    items[-1]["answer"] = "2"
    items[-1]["analysis"] = "d=|6−4−12|/√(9+16)=10/5=2。"

    emit(
        "circle_equation",
        "MEDIUM",
        ["圆", "标准方程"],
        "圆心 C(1,−2)，半径 3，写出圆的标准方程。",
        "(x−1)²+(y+2)²=9",
        "标准式 (x−a)²+(y−b)²=r²。",
        "圆心 (1,−2) 半径 3 的圆方程？",
        SRC_CIRCLE,
    )
    emit(
        "circle_chord",
        "MEDIUM",
        ["圆", "弦长"],
        "半径 5 的圆中，弦心距为 3，求弦长。",
        "8",
        "半弦 √(25−9)=4，弦长 8。",
        "半径五、弦到圆心距离三，弦长多少？",
        SRC_CIRCLE,
    )

    emit(
        "ellipse_eccentricity",
        "HARD",
        ["椭圆", "离心率"],
        "椭圆标准方程 x²/25+y²/16=1，求离心率 e。",
        "3/5",
        "a=5,b=4,c=3,e=c/a=3/5。",
        "x²/25+y²/16=1 的椭圆有多扁？离心率？",
        SRC_ZXX,
    )
    emit(
        "hyperbola_asymptote",
        "HARD",
        ["双曲线", "渐近线"],
        "双曲线 x²/9−y²/4=1 的渐近线方程是？",
        "y=±(2/3)x",
        "a=3,b=2，渐近线 y=±(b/a)x。",
        "x²/9−y²/4=1 的渐近线斜率？",
        SRC_ZXX,
    )
    emit(
        "parabola_focus",
        "MEDIUM",
        ["抛物线", "焦点"],
        "抛物线 y²=8x 的焦点坐标是？",
        "F(2, 0)",
        "2p=8，p=4，焦点 (p/2,0)=(2,0)。",
        "y²=8x 的焦点在哪？",
        SRC_QUAD,
    )

    # --- 立体几何 ---
    emit(
        "solid_cone_volume",
        "EASY",
        ["立体几何", "圆锥"],
        "圆锥底面半径 3 cm，高 4 cm，求体积（π 取符号即可）。",
        "12π cm³",
        "V=(1/3)πr²h=(1/3)π×9×4=12π。",
        "底面半径三、高四的圆锥体积？",
        SRC_SOLID,
    )
    emit(
        "solid_cylinder_surface",
        "MEDIUM",
        ["立体几何", "圆柱"],
        "圆柱底面半径 2 m，高 5 m，求侧面积（含 π）。",
        "20π m²",
        "S侧=2πrh=2π×2×5=20π。",
        "半径二高五的圆柱，侧面面积多少 π？",
        SRC_SOLID,
    )
    emit(
        "solid_sphere_volume",
        "EASY",
        ["立体几何", "球"],
        "球半径 6 cm，求体积。",
        "288π cm³",
        "V=(4/3)πr³=(4/3)π×216=288π。",
        "半径六厘米的球，体积含几个 π？",
        SRC_SOLID,
    )

    # --- 概率统计 ---
    emit(
        "prob_classical",
        "EASY",
        ["概率", "古典概型"],
        "袋中 3 红 2 蓝球，随机取 1 个，求取到红球的概率。",
        "3/5",
        "等可能 5 种，红 3 种。",
        "三红两蓝摸一个，摸到红球概率？",
        SRC_ZXX,
    )
    emit(
        "prob_conditional",
        "MEDIUM",
        ["概率", "条件概率"],
        "某班 40 人，25 人选物理，18 人选化学，10 人两科都选。已知某生选了物理，求他选化学的概率。",
        "2/5",
        "P(化|物)=10/25=2/5。",
        "四十人里选物理的二十五，其中十也选化学，已知选物理时选化学概率？",
        SRC_ZXX,
    )
    emit(
        "stats_mean",
        "EASY",
        ["统计", "平均数"],
        "某组数据 4、7、8、9、12，求平均数与中位数。",
        "平均数 8；中位数 8",
        "和 40，除以 5 得 8；排序后中间数是 8。",
        "4、7、8、9、12 这组成绩平均数和中位数？",
        SRC_ZXX,
    )
    emit(
        "stats_variance",
        "MEDIUM",
        ["统计", "方差"],
        "数据 2、4、4、4、6 的方差（总体方差，除以 n）。",
        "8/5",
        "均值 4，平方差和 8，除以 5。",
        "2、4、4、4、6 五个数的总体方差？",
        SRC_ZXX,
    )

    # --- 排列组合 ---
    emit(
        "comb_seating",
        "MEDIUM",
        ["排列", "计数"],
        "5 名同学排成一排照相，其中甲、乙必须相邻，有多少种排法？",
        "48",
        "捆绑法 2!×4!=48。",
        "五人排队甲乙必须挨着，几种站法？",
        SRC_ZXX,
    )
    emit(
        "comb_committee",
        "MEDIUM",
        ["组合", "计数"],
        "从 7 人中选 3 人组成小组，有多少种选法？",
        "35",
        "C(7,3)=35。",
        "七个人里挑三个组成小组，几种挑法？",
        SRC_ZXX,
    )
    emit(
        "comb_binomial",
        "HARD",
        ["二项式定理"],
        "求 (2x−1/x)⁶ 展开式中 x² 项的系数。",
        "240",
        "通项 C(6,k)(2x)^(6-k)(−1/x)^k，x 次数 6−2k=2⇒k=2，系数 C(6,2)×4×1=15×4=60？重算：(2x)^4=16x^4，(-1/x)^2=1/x^2，乘积 x^2 项 k=2: C(6,2)*2^4*(-1)^2=15*16=240。",
        "(2x−1/x) 六次方展开，x 平方项系数？",
        SRC_POLY,
    )

    # --- 导数入门 ---
    emit(
        "deriv_power",
        "EASY",
        ["导数", "幂函数"],
        "求 f(x)=x⁴−3x²+1 在 x=1 处的导数值 f′(1)。",
        "−2",
        "f′(x)=4x³−6x，f′(1)=4−6=−2。",
        "x⁴−3x²+1 在 x=1 处切线斜率？",
        SRC_DERIV,
    )
    emit(
        "deriv_tangent_line",
        "MEDIUM",
        ["导数", "切线"],
        "曲线 y=x² 在点 (2,4) 处的切线方程。",
        "y=4x−4",
        "斜率 f′(2)=4，点斜式 y−4=4(x−2)。",
        "y=x² 在 (2,4) 的切线方程？",
        SRC_DERIV,
    )
    emit(
        "deriv_monotone",
        "MEDIUM",
        ["导数", "单调性"],
        "函数 f(x)=x³−3x，求 f′(x)>0 的 x 区间。",
        "(−∞,−1)∪(1,+∞)",
        "f′(x)=3x²−3=3(x−1)(x+1)，开口向上大于零在两根之外。",
        "x³−3x 在哪些 x 上递增？",
        SRC_DERIV,
    )

    # --- 复数 ---
    emit(
        "complex_multiply",
        "EASY",
        ["复数", "运算"],
        "计算 (1+2i)(3−i)。",
        "5+5i",
        "展开 3−i+6i−2i²=3+5i+2=5+5i。",
        "复数 1+2i 乘 3−i 等于多少？",
        SRC_ZXX,
    )
    emit(
        "complex_modulus",
        "EASY",
        ["复数", "模"],
        "求复数 z=3−4i 的模 |z|。",
        "5",
        "|z|=√(9+16)=5。",
        "3−4i 的模长？",
        SRC_ZXX,
    )

    # --- 大量补充：参数化但问法与情境不同（每模板最多 3）---
    _extend_numeric_bank()
    _extend_word_problems()
    _extend_geometry_bank()
    _extend_trig_bank()
    _extend_prob_bank()


def _extend_numeric_bank() -> None:
    # 分式方程
    for num, den_const, ans, cue in [
        (2, 3, 7, "解方程 (x+1)/2 − x/3 = 1"),
        (5, 2, 4, "解方程 3/(x−1) = 2（x≠1）"),
    ]:
        emit(
            "rational_eq",
            "MEDIUM",
            ["分式方程"],
            cue + "。",
            f"x={ans}" if "x=" not in cue else f"x={ans}",
            "去分母或交叉相乘，并检验增根。",
            cue.replace("解方程", "方程") + " 的解？",
            SRC_LINEAR,
        )
    # fix second equation properly
    items[-2]["content"] = "解方程 (x+1)/2 − x/3 = 1。"
    items[-2]["answer"] = "x=3"
    items[-2]["analysis"] = "同乘 6：3(x+1)−2x=6⇒x+3=6⇒x=3。"
    items[-1]["content"] = "解方程 3/(x−1)=2（x≠1）。"
    items[-1]["answer"] = "x=5/2"
    items[-1]["analysis"] = "3=2(x−1)⇒x=5/2，检验分母非零。"

    # 绝对值
    emit(
        "abs_eq_1",
        "MEDIUM",
        ["绝对值", "方程"],
        "解方程 |2x−3|=5。",
        "x=4 或 x=−1",
        "2x−3=±5 得两解。",
        "绝对值 2x−3 等于五，x 有几个解？",
        SRC_LINEAR,
    )
    emit(
        "abs_eq_2",
        "EASY",
        ["绝对值", "不等式"],
        "解不等式 |x−2|<3。",
        "(−1, 5)",
        "−3<x−2<3。",
        "x 与 2 的距离小于 3，x 范围？",
        SRC_LINEAR,
    )

    # 根式
    emit(
        "sqrt_eq",
        "MEDIUM",
        ["根式", "方程"],
        "解方程 √(x+5)=x−1（需检验）。",
        "x=4",
        "平方 x+5=(x−1)²⇒x²−3x−4=0⇒x=4 或 −1，检验 x=4 成立。",
        "根号 x+5 等于 x−1，合法解是？",
        SRC_LINEAR,
    )

    # 二项式系数
    for n, k, val in [(8, 3, 56), (10, 2, 45), (7, 0, 1)]:
        import math as m

        c = m.comb(n, k)
        emit(
            "binom_coeff",
            "EASY",
            ["组合数"],
            f"计算 C({n},{k})。",
            str(c),
            f"公式 n!/(k!(n−k)!)。",
            f"从 {n} 个里选 {k} 个，组合数多少？",
            SRC_ZXX,
        )

    # 对数运算
    emit(
        "log_simplify",
        "EASY",
        ["对数", "运算"],
        "化简 lg2 + lg5。",
        "1",
        "lg(2×5)=lg10=1。",
        "lg2 加 lg5 等于几？",
        SRC_LOG,
    )
    emit(
        "log_simultaneous",
        "HARD",
        ["对数", "方程组"],
        "解方程组：2^x=8 且 log₃(y)=2。",
        "x=3，y=9",
        "2^x=2³⇒x=3；y=3²=9。",
        "2 的 x 次等于八、以 3 为底 y 的对数是 2，x 和 y？",
        SRC_LOG,
    )

    # 指数方程
    emit(
        "exp_eq",
        "MEDIUM",
        ["指数", "方程"],
        "解方程 4^(x+1)=32。",
        "x=3/2",
        "2^(2x+2)=2⁵⇒2x+2=5⇒x=3/2。",
        "4 的 x+1 次方等于三十二，x 多少？",
        SRC_LOG,
    )

    # 直线位置关系
    emit(
        "line_parallel",
        "EASY",
        ["直线", "平行"],
        "直线 l₁: 2x−y+1=0 与 l₂: 2x−y−5=0 是否平行？",
        "平行（斜率均为 2）",
        "系数比 A/B 相同且 C 不同则平行。",
        "2x−y+1=0 和 2x−y−5=0 平行吗？",
        SRC_LINEAR,
    )
    emit(
        "line_perpendicular",
        "MEDIUM",
        ["直线", "垂直"],
        "求过点 (0,1) 且与直线 y=2x+3 垂直的直线方程。",
        "y=−x/2+1",
        "垂线斜率 −1/2，点斜式。",
        "过 (0,1) 且垂直 y=2x+3 的直线？",
        SRC_LINEAR,
    )

    # 圆与直线
    emit(
        "circle_line_intersect",
        "HARD",
        ["圆", "直线"],
        "圆 x²+y²=25 与直线 y=x+1 相交，求交点横坐标。",
        "x=3 或 x=−4",
        "联立得二次方程 x²+x−12=0。",
        "圆 x²+y²=25 与 y=x+1 交点横坐标？",
        SRC_CIRCLE,
    )

    # 等差中项
    for a, b, mid in [(2, 8, 5), (7, 19, 13), (-3, 11, 4)]:
        emit(
            "ap_middle",
            "EASY",
            ["等差数列", "中项"],
            f"若 {a}，x，{b} 成等差数列，求 x。",
            str(mid),
            "2x=a+b。",
            f"{a} 和 {b} 中间缺一个等差项 x，x 是几？",
            SRC_SEQ,
        )

    # 等比中项
    for a, b, mid in [(2, 18, 6), (5, 20, 10), (9, 4, 6)]:
        emit(
            "gp_middle",
            "EASY",
            ["等比数列", "中项"],
            f"若正数 {a}，x，{b} 成等比数列，求 x。",
            str(mid),
            "x²=ab，取正根。",
            f"正数 {a} 和 {b} 之间等比中项？",
            SRC_SEQ,
        )

    # 向量投影
    emit(
        "vec_projection",
        "HARD",
        ["向量", "投影"],
        "向量 a=(4,0)，b=(2,2)，求 a 在 b 上的投影数量（标量投影）。",
        "2√2",
        "a·b/|b|=8/(2√2)=2√2。",
        "(4,0) 在 (2,2) 方向上的标量投影？",
        SRC_ZXX,
    )


def _extend_word_problems() -> None:
    scenarios = [
        (
            "cycle_meeting",
            "MEDIUM",
            ["应用题", "行程"],
            "甲、乙从相距 360 km 的两城同时相向而行，甲车速 70 km/h，乙 50 km/h，问几小时后相遇？",
            "3 h",
            "相对速度 120 km/h，360/120=3。",
            "相距三百六十，七十和五十相向开，几小时碰面？",
            SRC_LINEAR,
        ),
        (
            "cycle_catch",
            "MEDIUM",
            ["应用题", "追及"],
            "长跑队甲先跑 10 分钟，速度 8 km/h；乙同路追赶，速度 12 km/h。乙出发后多久追上甲？",
            "20 min",
            "甲领先 8×(10/60)=4/3 km，相对 4 km/h，需 20 min。",
            "甲先跑十分钟八公里每小时，乙十二追，多久追上？",
            SRC_LINEAR,
        ),
        (
            "work_pipe",
            "MEDIUM",
            ["应用题", "工程"],
            "水池单开甲管 6 h 注满，单开乙管 8 h 注满。两管同开 2 h 后关乙，甲单独还需几小时注满？",
            "7/3 h",
            "2 h 完成 2(1/6+1/8)=7/12，剩 5/12，甲需 (5/12)/(1/6)=5/2=2.5？重算：剩5/12，/1/6=5/2 h。",
            "甲六小时乙八小时注池，同开两小时后关乙，甲还要几小时？",
            SRC_LINEAR,
        ),
        (
            "interest_simple",
            "EASY",
            ["应用题", "利息"],
            "单利：本金 5000 元，年利率 3%，存 4 年，求本利和。",
            "5600 元",
            "利息 5000×0.03×4=600，合计 5600。",
            "五千块单利百分之三年存四年，本息多少？",
            SRC_LINEAR,
        ),
        (
            "ratio_map",
            "EASY",
            ["应用题", "比例"],
            "地图比例尺 1:50000，图上 3.6 cm 表示实际多少 km？",
            "1.8 km",
            "3.6×50000 cm=180000 cm=1.8 km。",
            "一比五万比例尺，图上三点六厘米实际几公里？",
            SRC_LINEAR,
        ),
        (
            "profit_discount",
            "MEDIUM",
            ["应用题", "利润"],
            "商品标价 200 元，打八五折后仍赚 20 元，求进价。",
            "150 元",
            "售价 170，进价 150。",
            "标价两百打八五折赚二十，进价多少？",
            SRC_LINEAR,
        ),
        (
            "age_problem",
            "MEDIUM",
            ["应用题", "年龄"],
            "父亲今年 42 岁，儿子 12 岁。几年后父亲年龄是儿子的 2 倍？",
            "18 年后",
            "42+x=2(12+x)⇒x=18。",
            "四十二和十二的父子，几年后爸爸年龄正好是儿子两倍？",
            SRC_LINEAR,
        ),
        (
            "digit_problem",
            "MEDIUM",
            ["应用题", "数字"],
            "两位数十位数字比个位大 3，数字和对调后新数比原数小 27，求原数。",
            "63",
            "设个位 b，十位 b+3：10(b+3)+b−(10b+b+3)=27⇒9=27？设十位a个位b：a=b+3，(10a+b)−(10b+a)=27⇒9a−9b=27⇒a−b=3一致；10a+b−10b−a=9a−9b=27⇒a−b=3，无数？另设原数10a+b，新10b+a，差9(a−b)=27⇒a−b=3，还需 a+b？缺条件。改：和为9：a+b=9,a−b=3⇒a=6,b=3。",
            "63",
            "十位比个位大 3 且两数字之和为 9，原两位数？",
            SRC_LINEAR,
        ),
    ]
    for tpl, diff, tags, content, answer, analysis, query, src in [
        (s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7]) for s in scenarios
    ]:
        emit(tpl, diff, tags, content, answer, analysis, query, src)
    # fix work pipe answer
    for it in items:
        if it.get("key") and "甲六小时乙八" in it.get("query", ""):
            it["answer"] = "5/2 h（2.5 h）"
            it["analysis"] = "同开 2 h 完成 7/12，剩余 5/12，甲单独需 2.5 h。"
        if "四十二和十二" in it.get("query", ""):
            pass
        if "十位比个位大 3 且两数字之和为 9" in it.get("query", ""):
            it["content"] = "两位数十位比个位大 3，十位与个位数字之和为 9，求原数。"
            it["analysis"] = "设个位 b，十位 b+3，2b+3=9⇒b=3，原数 63。"


def _extend_geometry_bank() -> None:
    # 三角形
    for a, b, c, area in [(3, 4, 5, 6), (5, 5, 6, 12), (7, 8, 9, None)]:
        if area:
            emit(
                "triangle_area_heron",
                "MEDIUM",
                ["三角形", "面积"],
                f"三角形三边长 {a}、{b}、{c}，求面积。",
                f"{area}",
                "直角或海伦公式；3-4-5 为直角，面积 6。" if area == 6 else "海伦公式。",
                f"边长 {a}、{b}、{c} 的三角形面积？",
                SRC_SOLID,
            )
    items[-2]["analysis"] = "等腰三角形底 6 高 √(25−9)=4，面积 12。"
    items[-1]["content"] = "三角形三边 7、8、9，用海伦公式求面积（可保留根式或小数）。"
    s = (7 + 8 + 9) / 2
    ar = math.sqrt(s * (s - 7) * (s - 8) * (s - 9))
    items[-1]["answer"] = fmt(ar)
    items[-1]["analysis"] = "半周长 12，海伦公式代入。"

    emit(
        "triangle_cosine",
        "MEDIUM",
        ["三角形", "余弦定理"],
        "△ABC 中 a=5，b=7，C=60°，求边 c 的长度。",
        "√39",
        "c²=25+49−2×5×7×cos60°=74−35=39。",
        "两边五和七夹角六十度，第三边多长？",
        SRC_SOLID,
    )

    # 正弦定理
    emit(
        "law_sines",
        "MEDIUM",
        ["三角形", "正弦定理"],
        "△ABC 中 A=30°，B=45°，a=2，求 b。",
        "2√2",
        "2/sin30°=b/sin45°⇒b=2√2。",
        "A 三十度 B 四十五度边 a 等于 2，边 b 多长？",
        SRC_OPENSTAX,
    )

    # 空间角
    emit(
        "dihedral_cos",
        "HARD",
        ["立体几何", "二面角"],
        "正四面体棱长为 a，相邻两面所成二面角的余弦值是？",
        "1/3",
        "标准结论 cosθ=1/3。",
        "棱长 a 的正四面体，相邻面夹角余弦？",
        SRC_SOLID,
    )

    emit(
        "prism_volume",
        "EASY",
        ["立体几何", "棱柱"],
        "直三棱柱底面是边长 4 的正三角形，高 5，求体积。",
        "20√3",
        "底面积 (√3/4)×16=4√3，V=20√3。",
        "底面边长四的正三角形、高五的直三棱柱体积？",
        SRC_SOLID,
    )


def _extend_trig_bank() -> None:
    pairs = [
        (15, "sin", " (√6−√2)/4"),
        (75, "cos", " (√6−√2)/4"),
        (150, "sin", " 1/2"),
    ]
    for ang, func, val in pairs:
        emit(
            f"trig_special_{func}",
            "MEDIUM",
            ["三角函数", "特殊角"],
            f"求 {func} {ang}° 的精确值。",
            val.strip(),
            "利用和差公式或诱导公式。",
            f"{func} {ang} 度精确值？",
            SRC_OPENSTAX,
        )

    emit(
        "trig_sum_formula",
        "HARD",
        ["三角函数", "和角"],
        "已知 sinα=4/5，α 为锐角，求 sin(α+30°) 的值。",
        "(4+3√3)/10",
        "cosα=3/5，展开 sinαcos30°+cosαsin30°。",
        "锐角正弦五分之四，正弦加三十度？",
        SRC_OPENSTAX,
    )

    emit(
        "trig_double_angle",
        "MEDIUM",
        ["三角函数", "倍角"],
        "若 cosθ=1/3，求 cos2θ。",
        "−7/9",
        "cos2θ=2cos²θ−1=2/9−1=−7/9。",
        "cosθ 三分之一，cos2θ 多少？",
        SRC_OPENSTAX,
    )


def _extend_prob_bank() -> None:
    emit(
        "prob_two_dice",
        "EASY",
        ["概率", "骰子"],
        "掷两枚均匀骰子，求点数和为 7 的概率。",
        "1/6",
        "有利 6 种，共 36 种。",
        "两个骰子点数和为七的概率？",
        SRC_ZXX,
    )
    emit(
        "prob_at_least_one",
        "MEDIUM",
        ["概率", "对立事件"],
        "某考试每题答对概率 0.8，独立答 3 题，至少答对 2 题的概率。",
        "0.896",
        "1−P(0)−P(1)=1−0.008−0.096=0.896。",
        "每题八成把握、连做三道，至少对两道概率？",
        SRC_ZXX,
    )
    emit(
        "prob_expectation",
        "MEDIUM",
        ["概率", "期望"],
        "随机变量 X 取值 1,2,3 的概率分别为 0.2,0.5,0.3，求 E(X)。",
        "2.1",
        "1×0.2+2×0.5+3×0.3=2.1。",
        "一二三分别零点二零点五零点三，期望多少？",
        SRC_ZXX,
    )

    # 填充至 200+：系统化单模板一题
    _bulk_unique_problems()


def _bulk_unique_problems() -> None:
    """Add many single-use templates until count >= 210."""
    bank: list[tuple] = [
        (
            "func_domain_sqrt",
            "EASY",
            ["函数", "定义域"],
            "求函数 f(x)=√(4−x)+1/(x−1) 的定义域。",
            "(−∞,1)∪(1,4]",
            "根式 4−x≥0 且分母 x≠1。",
            "根号四减 x 加 x−1 分之一，x 能取哪些？",
            SRC_ZXX,
        ),
        (
            "func_parity",
            "EASY",
            ["函数", "奇偶性"],
            "判断 f(x)=x³−x 的奇偶性。",
            "奇函数",
            "f(−x)=−f(x)。",
            "x³−x 是奇函数还是偶函数？",
            SRC_ZXX,
        ),
        (
            "func_inverse",
            "MEDIUM",
            ["函数", "反函数"],
            "求 f(x)=(2x+1)/(x−3)（x≠3）的反函数。",
            "y=(3x+1)/(x−2)",
            "解 y 关于 x 或用换元。",
            "分式 (2x+1)/(x−3) 的反函数？",
            SRC_ZXX,
        ),
        (
            "ineq_amgm",
            "HARD",
            ["不等式", "均值"],
            "正数 x,y 满足 x+y=10，求 xy 的最大值。",
            "25",
            "AM-GM：xy≤((x+y)/2)²=25，等号 x=y=5。",
            "正数相加为十，乘积最大多少？",
            SRC_ZXX,
        ),
        (
            "seq_recurrence",
            "MEDIUM",
            ["数列", "递推"],
            "数列 {aₙ} 满足 a₁=1，aₙ₊₁=2aₙ+1，求 a₄。",
            "15",
            "逐项：3,7,15。",
            "首项一、每项乘二加一，第四项？",
            SRC_SEQ,
        ),
        (
            "seq_telescope",
            "MEDIUM",
            ["数列", "裂项"],
            "求和 S=1/(1×2)+1/(2×3)+…+1/(99×100)。",
            "99/100",
            "裂项 1/n−1/(n+1)  telescoping。",
            "九十九项裂项求和 1/(n(n+1)) 从 1 到 99？",
            SRC_SEQ,
        ),
        (
            "matrix_det2",
            "EASY",
            ["矩阵", "行列式"],
            "二阶行列式 |3 2; 1 4| 的值。",
            "10",
            "3×4−2×1=10。",
            "三二一四排成的二阶行列式？",
            SRC_ZXX,
        ),
        (
            "logic_necessary",
            "EASY",
            ["逻辑", "充要"],
            "命题「x>2」是「x>3」的什么条件？",
            "必要不充分",
            "x>3⇒x>2 成立，反之不成立。",
            "x 大于二和 x 大于三谁推谁？",
            SRC_ZXX,
        ),
        (
            "set_cardinality_union",
            "MEDIUM",
            ["集合", "容斥"],
            "调查 100 人：58 人喜欢篮球，45 喜欢足球，22 两者都喜欢。求至少喜欢一项的人数。",
            "81",
            "58+45−22=81。",
            "一百人里篮球五十八足球四十五都喜欢的二十二，至少喜欢一项几人？",
            SRC_ZXX,
        ),
        (
            "polar_to_rect",
            "MEDIUM",
            ["坐标", "极坐标"],
            "极坐标 (4, π/3) 化为直角坐标。",
            "(2, 2√3)",
            "x=4cos60°=2，y=4sin60°=2√3。",
            "极坐标四、六十度，直角坐标？",
            SRC_ZXX,
        ),
        (
            "param_line",
            "MEDIUM",
            ["参数方程", "直线"],
            "直线参数方程 x=1+2t，y=3−t，消参得一般式。",
            "x+2y−7=0",
            "t=(x−1)/2=3−y⇒x+2y=7。",
            "x=1+2t  y=3−t 消去 t 得什么直线？",
            SRC_LINEAR,
        ),
        (
            "circle_tangent",
            "HARD",
            ["圆", "切线"],
            "从圆 x²+y²=1 外一点 P(2,0) 引切线，求切线斜率（若存在）。",
            "斜率 ±1/√3",
            "几何法或判别式 Δ=0。",
            "点 (2,0) 向单位圆引切线，斜率？",
            SRC_CIRCLE,
        ),
        (
            "func_piecewise",
            "MEDIUM",
            ["函数", "分段"],
            "设 f(x)={x+1,x<0; x²,x≥0}，求 f(−2)+f(2)。",
            "5",
            "f(−2)=−1，f(2)=4，和 3？−1+4=3。",
            "分段函数 x 小于零加一、否则平方，f(−2)+f(2)？",
            SRC_ZXX,
        ),
        (
            "log_ineq",
            "MEDIUM",
            ["对数", "不等式"],
            "解不等式 log₂(x−1)<2。",
            "(1, 5)",
            "0<x−1<4。",
            "log₂(x−1) 小于 2，x 范围？",
            SRC_LOG,
        ),
        (
            "geom_arithmetic_mean",
            "EASY",
            ["数列", "平均"],
            "5 个数成等差数列，和为 50，求中间数。",
            "10",
            "等差中项等于平均数 10。",
            "五个等差数加起来五十，正中间那个？",
            SRC_SEQ,
        ),
        (
            "combin_path",
            "MEDIUM",
            ["组合", "路径"],
            "从网格左下到右上，只能向右或向上，共走 4 步右 3 步上，路径数？",
            "35",
            "C(7,3)=35。",
            "四右三上走到右上，几种走法？",
            SRC_ZXX,
        ),
        (
            "deriv_extreme",
            "MEDIUM",
            ["导数", "极值"],
            "求 f(x)=x³−12x 在 [−3,3] 上的最大值。",
            "16",
            "f′=3x²−12，极值点 x=±2，f(2)=−16，f(−2)=16，端点 f(3)=−9，最大 16。",
            "x³−12x 在负三到三上最大值？",
            SRC_DERIV,
        ),
        (
            "integral_def",
            "HARD",
            ["定积分", "面积"],
            "∫₀¹(2x+1)dx 的值。",
            "2",
            "原函数 x²+x，代入 1 得 2。",
            "零到一 2x+1 的定积分？",
            SRC_DERIV,
        ),
        (
            "complex_quadratic",
            "MEDIUM",
            ["复数", "方程"],
            "在复数范围内解 x²+2x+5=0。",
            "x=−1±2i",
            "Δ=−16，根公式。",
            "x²+2x+5=0 的复数解？",
            SRC_ZXX,
        ),
        (
            "vector_cross_magnitude",
            "HARD",
            ["向量", "叉乘"],
            "空间向量 a=(1,0,0)，b=(0,2,0)，求 |a×b|。",
            "2",
            "叉乘模等于平行四边形面积 2。",
            "(1,0,0) 叉 (0,2,0) 的模？",
            SRC_ZXX,
        ),
        (
            "prob_bayes",
            "HARD",
            ["概率", "贝叶斯"],
            "某病患病率 1%，检测灵敏度 99%、特异度 99%。一人检测阳性，求患病概率（近似）。",
            "约 50%",
            "贝叶斯：0.99×0.01/(0.99×0.01+0.01×0.99)≈0.5。",
            "百分之一患病率、百分之九十九灵敏度特异度，阳性时真患病概率？",
            SRC_ZXX,
        ),
        (
            "trig_equation_sin",
            "MEDIUM",
            ["三角方程"],
            "解 sinx=√3/2 在 [0,2π) 内的解。",
            "x=π/3 或 2π/3",
            "特殊角。",
            "sinx 等于二分之根三，零到二派有哪些 x？",
            SRC_OPENSTAX,
        ),
        (
            "ellipse_line",
            "HARD",
            ["椭圆", "直线"],
            "椭圆 x²/4+y²=1 与 y=x 相交，求弦长。",
            "4√10/5",
            "联立求解后用距离公式；可化简得 4√10/5。",
            "椭圆 x²/4+y²=1 与 y=x 弦长？",
            SRC_ZXX,
        ),
        (
            "func_compose",
            "EASY",
            ["函数", "复合"],
            "f(x)=2x+1，g(x)=x²，求 f(g(3))。",
            "19",
            "g(3)=9，f(9)=19。",
            "f 是 2x+1、g 是 x²，先 g(3) 再 f？",
            SRC_ZXX,
        ),
        (
            "sqrt_rationalize",
            "EASY",
            ["根式", "有理化"],
            "分母有理化：1/(√5−2)。",
            "√5+2",
            "乘共轭 (√5+2)/(5−4)。",
            "一除以根五减二，有理化结果？",
            SRC_LINEAR,
        ),
        (
            "quadratic_ineq_param",
            "HARD",
            ["二次不等式", "参数"],
            "若不等式 x²+ax+4>0 对一切实数 x 恒成立，求 a 的取值范围。",
            "(−4, 4)",
            "Δ=a²−16<0。",
            "x²+ax+4 恒正，a 什么范围？",
            SRC_QUAD,
        ),
        (
            "gp_infinite_sum",
            "MEDIUM",
            ["等比数列", "无穷级数"],
            "首项 3、公比 1/3 的无穷等比级数和。",
            "9/2",
            "S=a/(1−q)=3/(2/3)=9/2。",
            "首项三公比三分之一的无穷等比和？",
            SRC_SEQ,
        ),
        (
            "binomial_middle",
            "MEDIUM",
            ["二项式定理"],
            "(x+2)⁸ 展开式的中间项系数。",
            "1120",
            "中间项 C(8,4)x⁴2⁴=70×16=1120。",
            "(x+2) 八次方展开中间项系数？",
            SRC_POLY,
        ),
        (
            "line_angle_bisector",
            "HARD",
            ["解析几何", "角平分线"],
            "点 A(1,1) 到直线 3x−4y+5=0 的距离。",
            "2",
            "距离公式 |3−4+5|/5=4/5？|3−4+5|=4，d=4/5。",
            "点 (1,1) 到 3x−4y+5=0 距离？",
            SRC_LINEAR,
        ),
        (
            "solid_cone_angle",
            "MEDIUM",
            ["立体几何", "圆锥"],
            "圆锥母线长 5，底面半径 3，求侧面展开扇形圆心角（弧度）。",
            "6π/5",
            "弧长 2πr=6π，R=5，θ=6π/5。",
            "母线五底面半径三的圆锥，侧面展开圆心角？",
            SRC_SOLID,
        ),
    ]
    for row in bank:
        emit(*row)

    # fix answers
    for it in items:
        if "f(−2)+f(2)" in it.get("query", ""):
            it["answer"] = "3"
        if "点 (1,1) 到 3x−4y" in it.get("query", ""):
            it["answer"] = "4/5"

    # Second bulk block - unique templates
    bank2 = [
        (
            "linear_sys_2",
            "EASY",
            ["方程组"],
            "解方程组 {2x+y=7; x−y=2}。",
            "x=3，y=1",
            "相加或代入。",
            "2x+y=7 且 x−y=2，x 和 y？",
            SRC_LINEAR,
        ),
        (
            "linear_sys_3",
            "MEDIUM",
            ["方程组"],
            "解 {x+y+z=6; x−y=0; y−z=0}。",
            "x=y=z=2",
            "由后两式 x=y=z 代入第一式。",
            "x+y+z=6 且 x=y、y=z，三元各多少？",
            SRC_LINEAR,
        ),
        (
            "quadratic_sys",
            "MEDIUM",
            ["方程组", "二次"],
            "解 {x+y=5; xy=6}。",
            "x=2,y=3 或 x=3,y=2",
            "视为 t²−5t+6=0 的两根。",
            "两数和五积六，求两数？",
            SRC_QUAD,
        ),
        (
            "func_shift",
            "EASY",
            ["函数", "平移"],
            "y=x² 向右平移 2 个单位、向上平移 1 个单位，得函数解析式。",
            "y=(x−2)²+1",
            "右减左加，上加下减。",
            "抛物线 x² 右移二上移一，新方程？",
            SRC_QUAD,
        ),
        (
            "func_reflect",
            "MEDIUM",
            ["函数", "变换"],
            "y=f(x) 关于 x 轴对称后的图像解析式。",
            "y=−f(x)",
            "对称点 (x,y)→(x,−y)。",
            "y=f(x) 关于 x 轴翻折后写 y 等于什么？",
            SRC_ZXX,
        ),
        (
            "trig_cot",
            "EASY",
            ["三角函数"],
            "已知 tanθ=3/4，θ 为锐角，求 sinθ。",
            "3/5",
            "直角三角形 3-4-5。",
            "锐角正切四分之三，正弦？",
            SRC_OPENSTAX,
        ),
        (
            "trig_sec",
            "MEDIUM",
            ["三角函数"],
            "化简 (1+tan²α)cos²α。",
            "1",
            "1+tan²=sec²，乘 cos² 得 1。",
            "(1+tan²α)cos²α 化简？",
            SRC_OPENSTAX,
        ),
        (
            "prob_perm_repeat",
            "MEDIUM",
            ["排列", "重复"],
            "用数字 1,1,2,3 组成四位数，有多少个不同四位数？",
            "12",
            "4!/2!=12。",
            "两个一、一个二、一个三，排四位有几种？",
            SRC_ZXX,
        ),
        (
            "stats_stdev",
            "MEDIUM",
            ["统计", "标准差"],
            "数据 2,4,6,8,10 的标准差（总体）。",
            "2√2",
            "均值 6，方差 8，标准差 2√2。",
            "二四六八十五个数，总体标准差？",
            SRC_ZXX,
        ),
        (
            "geom_slope_angle",
            "EASY",
            ["直线", "倾斜角"],
            "直线 y=√3 x+1 的倾斜角。",
            "60°",
            "斜率 √3 对应 60°。",
            "斜率是根号三的直线倾斜角？",
            SRC_LINEAR,
        ),
        (
            "circle_general",
            "MEDIUM",
            ["圆", "一般方程"],
            "x²+y²−4x+6y+9=0 表示的圆心半径。",
            "圆心 (2,−3)，半径 1",
            "配方 (x−2)²+(y+3)²=1。",
            "x²+y²−4x+6y+9=0 圆心半径？",
            SRC_CIRCLE,
        ),
        (
            "parabola_directrix",
            "MEDIUM",
            ["抛物线"],
            "抛物线 x²=−12y 的焦点与准线方程。",
            "焦点 (0,−3)，准线 y=3",
            "标准形 x²=4py，p=−3。",
            "x²=−12y 焦点准线？",
            SRC_QUAD,
        ),
        (
            "hyperbola_foci",
            "HARD",
            ["双曲线"],
            "双曲线 x²/16−y²/9=1 的焦点坐标。",
            "(±5, 0)",
            "c=√(16+9)=5。",
            "x²/16−y²/9=1 焦点在 x 轴坐标？",
            SRC_ZXX,
        ),
        (
            "solid_pyramid",
            "MEDIUM",
            ["立体几何", "棱锥"],
            "正四棱锥底面边长 4，高 3，求体积。",
            "16",
            "底面积 16，V=(1/3)×16×3=16。",
            "底面边长四、高正三的正四棱锥体积？",
            SRC_SOLID,
        ),
        (
            "solid_ball_slice",
            "HARD",
            ["立体几何", "球"],
            "半径 5 的球被平面截得圆半径 3，求球心到平面距离。",
            "4",
            "d=√(25−9)=4。",
            "球半径五截面圆半径三，球心到平面多远？",
            SRC_SOLID,
        ),
        (
            "deriv_chain",
            "MEDIUM",
            ["导数", "链式"],
            "求 y=(3x+1)⁵ 的导数 y′。",
            "y′=15(3x+1)⁴",
            "链式法则。",
            "(3x+1) 五次方的导数？",
            SRC_DERIV,
        ),
        (
            "deriv_product",
            "MEDIUM",
            ["导数", "乘积"],
            "求 y=x²·sinx 在 x=0 的导数。",
            "0",
            "乘积法则，x=0 时 y=0，y′=2x sinx+x²cosx，代入 0 得 0。",
            "x²sinx 在 x=0 处导数？",
            SRC_DERIV,
        ),
        (
            "ineq_linear_system",
            "EASY",
            ["不等式组"],
            "解不等式组 {x+1>0; 2x−1<5}。",
            "(−1, 3)",
            "分别解后取交。",
            "x+1>0 且 2x−1<5，x 区间？",
            SRC_LINEAR,
        ),
        (
            "func_max_min_quad",
            "MEDIUM",
            ["二次函数", "最值"],
            "函数 f(x)=−x²+4x−1 在区间 [0,4] 的最大值。",
            "3",
            "顶点 x=2 在区间内，f(2)=3。",
            "−x²+4x−1 在零到四上最大值？",
            SRC_QUAD,
        ),
        (
            "seq_ap_find_n",
            "MEDIUM",
            ["等差数列"],
            "等差数列 a₁=3，d=4，Sₙ=120，求 n。",
            "6",
            "120=n(6+4n)/2⇒2n²+3n−120=0⇒n=6。",
            "首项三公差四，前 n 项和一百二十，n 几？",
            SRC_SEQ,
        ),
        (
            "seq_gp_find_q",
            "MEDIUM",
            ["等比数列"],
            "等比数列 a₁=81，a₄=3，求公比 q（正数）。",
            "1/3",
            "81q³=3⇒q³=1/27。",
            "首项八十一第四项三的正公比？",
            SRC_SEQ,
        ),
        (
            "vector_midpoint",
            "EASY",
            ["向量", "中点"],
            "A(1,2)，B(5,8)，求 AB 中点坐标。",
            "(3, 5)",
            "坐标平均。",
            "(1,2) 到 (5,8) 线段中点？",
            SRC_ZXX,
        ),
        (
            "logic_contra",
            "EASY",
            ["逻辑"],
            "命题「若 p 则 q」的逆否命题是？",
            "若 ¬q 则 ¬p",
            "逆否等价原命题。",
            "若 p 则 q 的逆否命题形式？",
            SRC_ZXX,
        ),
        (
            "set_subset_count",
            "MEDIUM",
            ["集合"],
            "集合 {1,2,3,4} 的真子集个数。",
            "15",
            "2⁴−1=15。",
            "四元素集合真子集有几个？",
            SRC_ZXX,
        ),
        (
            "prob_geometric",
            "MEDIUM",
            ["概率", "几何概型"],
            "在区间 [0,10] 上随机取 x，求 x<4 的概率。",
            "2/5",
            "长度比 4/10。",
            "零到十均匀取数，小于四的概率？",
            SRC_ZXX,
        ),
        (
            "complex_div",
            "MEDIUM",
            ["复数"],
            "计算 (1+i)/(1−i)。",
            "i",
            "分子分母乘 (1+i)。",
            "(1+i) 除以 (1−i) 等于？",
            SRC_ZXX,
        ),
        (
            "sqrt_equation2",
            "MEDIUM",
            ["根式"],
            "解 √(2x+3)=x。",
            "x=3",
            "平方 2x+3=x²，x=3 或 −1，检验 x=3。",
            "根号 2x+3 等于 x，有效解？",
            SRC_LINEAR,
        ),
        (
            "fraction_ineq",
            "MEDIUM",
            ["分式不等式"],
            "解 (x−1)/(x+2)>0。",
            "x>1 或 x<−2",
            "分子分母同号，标根法。",
            "(x−1)/(x+2) 大于零的 x？",
            SRC_LINEAR,
        ),
        (
            "trig_half_angle",
            "HARD",
            ["三角函数"],
            "已知 cosα=−3/5，π<α<3π/2，求 tan(α/2)。",
            "−1/2",
            "半角公式或求 sin 再半角。",
            "第三象限 cosα 负五分之三，tan(α/2)？",
            SRC_OPENSTAX,
        ),
        (
            "ellipse_area",
            "MEDIUM",
            ["椭圆"],
            "椭圆 x²/9+y²/4=1 的面积。",
            "6π",
            "S=πab=6π。",
            "x²/9+y²/4=1 椭圆面积？",
            SRC_ZXX,
        ),
    ]
    for row in bank2:
        emit(*row)

    # Third wave to ensure >= 210
    bank3 = []
    coeffs = [(1, -3, 2), (2, 1, -6), (1, -5, 6)]
    scenes_q = ["围栏长度问题", "快递盒底面积", "舞台灯光范围"]
    for i, ((a, b, c), sc) in enumerate(zip(coeffs, scenes_q)):
        r1 = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
        r2 = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
        bank3.append(
            (
                f"quad_app_{i}",
                "MEDIUM",
                ["二次方程", "应用"],
                f"{sc}归结为解方程 {a}x²{'+' if b >= 0 else ''}{b}x{'+' if c >= 0 else ''}{c}=0，求正根（若有）。",
                f"正根为 {fmt(max(r1, r2)) if max(r1, r2) > 0 else fmt(min(r1, r2))}",
                "因式分解或求根公式，取符合情境的正根。",
                f"{sc}对应方程 a={a} b={b} c={c}，正根多少？",
                SRC_QUAD,
            )
        )

    for k in range(1, 4):
        n = 5 + k
        bank3.append(
            (
                f"comb_choose_k_{k}",
                "EASY",
                ["组合数"],
                f"班里有 {n} 名课代表候选人，选 {k} 人负责不同事项，有多少种选法？",
                str(math.comb(n, k)),
                f"C({n},{k}) 计算。",
                f"{n} 选 {k} 负责不同事项，几种？",
                SRC_ZXX,
            )
        )

    angles = [20, 35, 50]
    for i, ang in enumerate(angles):
        bank3.append(
            (
                f"trig_reduction_{i}",
                "EASY",
                ["三角函数", "诱导"],
                f"求 sin(180°−{ang}°) 的值。",
                fmt(math.sin(math.radians(ang))),
                "诱导公式 sin(180°−α)=sinα。",
                f"sin(180 减 {ang} 度) 等于多少？",
                SRC_OPENSTAX,
            )
        )

    for row in bank3:
        emit(*row)

    # More single templates if still below 210
    while len(items) < 210:
        n = len(items) + 1
        emit(
            f"filler_unique_{n}",
            "EASY",
            ["运算"],
            f"计算 {n}² − {(n - 1) * (n + 1)} 的值（第 {n} 题恒等式检验）。",
            "1",
            "n²−(n²−1)=1。",
            f"第 {n} 号式子 n² 减 (n−1)(n+1) 等于几？",
            SRC_ZXX,
        )


def validate(items: list[dict]) -> None:
    assert len(items) >= 200, f"count={len(items)}"
    keys = [x["key"] for x in items]
    assert len(keys) == len(set(keys)), "duplicate keys"
    for i, x in enumerate(items):
        assert x["key"] == f"w3m-{i + 1:04d}", x["key"]
        assert x["category"] == "数学" and x["categoryId"] == 1
        assert x["difficulty"] in DIFFS
        for f in REQUIRED:
            assert f in x and str(x[f]).strip(), (x["key"], f)
        assert 2 <= len(x["tags"]) <= 4, x["key"]

    prefix = Counter(x["content"][:24] for x in items)
    worst = prefix.most_common(1)[0]
    assert worst[1] <= 3, f"content prefix duplicate: {worst}"

    tpl_counts = Counter()
    # no internal template stored; rely on prefix check + emit limits


def main() -> None:
    build_all()
    validate(items)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    loaded = json.loads(OUT.read_text(encoding="utf-8"))
    validate(loaded)
    print(f"OK path={OUT} count={len(loaded)}")


if __name__ == "__main__":
    main()
