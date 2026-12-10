#!/usr/bin/env python3
"""Diverse mistake bank. Each query names the specific numbers or scene, so near-duplicates do not share one ask."""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/diverse-bank.json"
items = []


def add(key, category, category_id, difficulty, tags, content, answer, analysis, query, image_url=""):
    row = {
        "key": key,
        "category": category,
        "categoryId": category_id,
        "difficulty": difficulty,
        "tags": tags,
        "content": content,
        "answer": answer,
        "analysis": analysis,
        "query": query,
    }
    if image_url:
        row["image_url"] = image_url
    items.append(row)


def math_families():
    n = 1
    # Different asks, not the same "求顶点" copied with new coefficients.
    for a, b, c in [(2, -8, 3), (1, 6, 5), (-2, 4, 1), (3, -3, -6)]:
        axis = -b / (2 * a)
        vertex_y = a * axis * axis + b * axis + c
        add(
            f"dv-{n:04d}", "数学", 1, "MEDIUM", ["二次函数", "顶点"],
            f"把 f(x)={a}x²{'+' if b>=0 else ''}{b}x{'+' if c>=0 else ''}{c} 配成顶点式，并写出最小值或最大值。",
            f"顶点式为 {a}(x-{axis:g})²{'+' if vertex_y>=0 else ''}{vertex_y:g}，{'最小' if a>0 else '最大'}值是 {vertex_y:g}。",
            f"对称轴 x={axis:g}。开口{'向上' if a>0 else '向下'}，所以顶点纵坐标是最{'小' if a>0 else '大'}值。",
            f"二次项是 {a}、一次项是 {b}、常数项是 {c} 的抛物线，顶点纵坐标是多少？",
        )
        n += 1
        disc = b * b - 4 * a * c
        if disc > 0:
            roots = "两个不相等实根"
        elif disc == 0:
            roots = "两个相等实根"
        else:
            roots = "没有实根"
        add(
            f"dv-{n:04d}", "数学", 1, "MEDIUM", ["判别式", "根的个数"],
            f"不解方程，判断 {a}x²{'+' if b>=0 else ''}{b}x{'+' if c>=0 else ''}{c}=0 有几个实数根。",
            f"Δ={disc:g}，{roots}。",
            "用 Δ=b²-4ac 判断，不要先配方。",
            f"系数 a={a}、b={b}、c={c} 的二次方程，实根有几个？",
        )
        n += 1
    for first, diff, count in [(3, 4, 8), (7, -3, 10), (1, 5, 6), (20, -4, 9)]:
        last = first + (count - 1) * diff
        total = count * (first + last) // 2
        add(
            f"dv-{n:04d}", "数学", 1, "EASY", ["等差数列", "求和"],
            f"等差数列首项 {first}，公差 {diff}，求前 {count} 项和。",
            str(total),
            f"末项是 {last}。Sn=n(a1+an)/2。",
            f"从 {first} 开始、每次加 {diff}，加到第 {count} 项，总和是多少？",
        )
        n += 1
    for a, b, angle, want in [(5, 5, 60, "等边"), (3, 4, 90, "勾股"), (7, 8, 60, "余弦")]:
        if angle == 90:
            import math
            third = math.sqrt(a * a + b * b)
            ans = f"{third:.3f}".rstrip("0").rstrip(".")
            how = "直角用勾股定理，斜边是两直角边平方和再开方。"
            query = f"直角边分别是 {a} 和 {b} 的直角三角形，斜边多长？"
        elif a == b and angle == 60:
            ans = str(a)
            how = "两边相等且夹角 60°，第三边也等于这两边，是等边三角形。"
            query = f"两条腰都是 {a}、顶角 60 度，底边多长？"
        else:
            import math
            third = math.sqrt(a * a + b * b - 2 * a * b * math.cos(math.radians(angle)))
            ans = f"{third:.3f}"
            how = "用余弦定理 c²=a²+b²-2ab cosC。"
            query = f"两边是 {a} 和 {b}，夹角 {angle} 度，对边有多长？"
        add(
            f"dv-{n:04d}", "数学", 1, "MEDIUM", ["三角形", "边长"],
            f"三角形两边为 {a}、{b}，夹角 {angle}°，求第三边。",
            ans,
            how,
            query,
        )
        n += 1
    for px, py, slope, intercept in [(1, 2, 3, -1), (0, -4, -2, 5), (2, 2, 1, 0)]:
        # distance from point to line slope*x - y + intercept = 0
        import math
        aa, bb, cc = slope, -1, intercept
        dist = abs(aa * px + bb * py + cc) / math.sqrt(aa * aa + bb * bb)
        add(
            f"dv-{n:04d}", "数学", 1, "HARD", ["点到直线", "距离"],
            f"求点 ({px},{py}) 到直线 {slope}x-y{'+' if intercept>=0 else ''}{intercept}=0 的距离。",
            f"{dist:.3f}",
            "写成 Ax+By+C=0 后用 |Ax0+By0+C|/√(A²+B²)。",
            f"点 ({px},{py}) 离直线 y={slope}x{'+' if intercept>=0 else ''}{intercept} 有多远？",
        )
        n += 1


def stories():
    stories = [
        ("st-boat", "物理", 2, "MEDIUM", ["小船过河", "运动合成"],
         "河宽 120 米，船在静水中的速度是 4 米每秒，水流速度 3 米每秒。船头垂直对岸开，求渡河时间和到达点偏下游的距离。",
         "渡河 30 秒，偏下游 90 米。",
         "垂直分速度负责过河，时间=河宽/船速。沿河位移=水速×时间。",
         "船头正对着对岸开，水把船往下冲，靠岸时离正对面多远？河宽 120 米，船速 4，水速 3。"),
        ("st-circuit", "物理", 2, "MEDIUM", ["串联", "电功率"],
         "电源电动势 12 伏、内阻 1 欧，外电路把 5 欧和 3 欧的电阻串联。求干路电流和外电路功率。",
         "电流 1.33 安，外电路功率约 14.2 瓦。",
         "总电阻 5+3+1=9 欧。I=E/R总。外电路功率=I²(R1+R2)。",
         "12 伏电源内阻 1 欧，外面 5 欧再串 3 欧，干路电流是多少？"),
        ("st-optics", "物理", 2, "EASY", ["折射", "全反射"],
         "光从玻璃射向空气，入射角已经大于临界角。问光线还能否进入空气，能量主要去了哪里。",
         "不能进入空气，发生全反射，能量沿反射光线返回玻璃。",
         "从光密介质到光疏介质，入射角大于临界角才发生全反射。",
         "玻璃里的光想射到空气里，角度太大时为什么出不去？"),
        ("st-chem", "化学", 3, "MEDIUM", ["物质的量", "气体体积"],
         "标准状况下 4.48 升二氧化碳，求物质的量和质量。碳相对原子质量取 12，氧取 16。",
         "0.2 摩，质量 8.8 克。",
         "n=V/22.4。摩尔质量 44 克每摩。",
         "标况下不到 5 升的二氧化碳，具体是 4.48 升，有多少克？"),
        ("st-redox", "化学", 3, "MEDIUM", ["氧化还原", "化合价"],
         "高锰酸钾在酸性条件下把亚铁离子氧化成铁离子，锰从 +7 降到 +2。配平 MnO4- + Fe2+ + H+ → Mn2+ + Fe3+ + H2O 时，Fe2+ 的系数是多少。",
         "5",
         "锰得 5 个电子，每个亚铁失 1 个电子，所以亚铁系数是 5。",
         "酸性高锰酸钾氧化亚铁，亚铁前面该配几？"),
        ("st-gene", "生物", 6, "MEDIUM", ["自由组合", "测交"],
         "基因型 AaBb 的豌豆自交，两对基因独立遗传。求后代中 A_B_ 的比例，以及测交后代的表现型比。",
         "自交 A_B_ 占 9/16。测交四种表现型 1:1:1:1。",
         "自交每对 3:1，独立则 9:3:3:1。测交是和双隐性杂交，配子比就是后代表现型比。",
         "两对基因都杂合的豌豆自己授粉，双显性后代占多少？"),
        ("st-sentence", "语文", 5, "EASY", ["病句", "搭配不当"],
         "指出语病并改正：我们要改进并提高学习效率。",
         "搭配不当。改为「改进学习方法并提高学习效率」。",
         "「改进」不能和「效率」搭配，「提高」可以。",
         "「改进并提高学习效率」错在哪？"),
        ("st-poem", "语文", 5, "MEDIUM", ["古诗", "借景抒情"],
         "「孤帆远影碧空尽，唯见长江天际流」写的是谁送谁，情感是什么。",
         "李白送孟浩然，写出目送友人远去后的怅然。",
         "出自《黄鹤楼送孟浩然之广陵》。孤帆是友人的船，不是写战争。",
         "只看见长江流到天边、帆影没了，这句是在送谁？"),
        ("st-history", "历史", 7, "MEDIUM", ["辛亥革命", "局限性"],
         "为什么说辛亥革命推翻了帝制，却没有完成反帝反封建的任务。",
         "它结束君主专制、建立共和，但没有铲除帝国主义和封建土地制度，政权随后落入袁世凯之手。",
         "成功与局限要分开答，不要写成完全失败或完全成功。",
         "辛亥革命把皇帝打倒了，为什么还说民族民主革命没完成？"),
        ("st-geo", "地理", 8, "EASY", ["季风", "降水"],
         "我国东部夏季风来自海洋，对降水有什么影响。冬季呢。",
         "夏季风带来丰沛降水，雨带北进。冬季风来自内陆，寒冷干燥。",
         "东部季风区的雨热同期主要受夏季风控制。",
         "夏天刮从海里来的风时，我国东部为什么更容易下雨？"),
        ("st-english", "英语", 4, "MEDIUM", ["定语从句", "关系代词"],
         "The book which you lent me is interesting. 这里 which 在从句里作什么成分，能不能换成 that。",
         "which 作 lent 的宾语，可以换成 that。",
         "先行词 book 是物，从句缺宾语，which/that 都可以，不能用 what。",
         "you lent me 前面的 which 能不能写成 that？"),
    ]
    for row in stories:
        add(*row)


def figures():
    figures = [
        ("fig-01", "/uploads/fig-triangle-angles.png",
         "图中是一个三角形，三个内角被标出。用这张图说明三角形内角和，并判断如果两个角已经是 50° 和 60°，第三个角是多少。",
         "内角和 180°，第三角 70°。",
         "平面几何里三角形内角和是 180°。50+60=110，第三角=70。图用来核对三个角是否能拼成平角。",
         "图里三角形两个角是 50 度和 60 度，还剩的那个角是多少度？"),
        ("fig-02", "/uploads/fig-right-triangle.png",
         "图是一个直角三角形。直角边如果分别是 6 和 8，结合图形求斜边，并说明直角在图中的位置应当对着斜边。",
         "斜边 10。",
         "勾股定理 6²+8²=10²。斜边是直角的对边，图中最长的那条边。",
         "图上那个直角三角形，两条直角边按 6 和 8 算，最长边是多少？"),
        ("fig-03", "/uploads/fig-triangle-altitudes.jpg",
         "图中画出了直角三角形的三条高。问直角三角形的两条直角边为什么本身就可以当作高，第三条高落在斜边上。",
         "两条直角边互相垂直，所以每一条直角边都是另一条直角边上的高。斜边上的高在形内，垂足在斜边上。",
         "高是顶点到对边所在直线的垂线段。直角处的邻边已经垂直于另一条直角边。",
         "看这张画了三条高的直角三角形，为什么有两条高正好贴着直角边？"),
        ("fig-04", "/uploads/fig-impossible-triangle.png",
         "图用来说明三条线段能否围成三角形。若三条线段是 2、3、6，判断能不能成三角形，并指出图中哪一种关系被破坏。",
         "不能。2+3=5，小于 6，不满足两边之和大于第三边。",
         "任意两边之和必须大于第三边。较短两边加起来仍不超过最长边时，图形无法闭合。",
         "2、3、6 这三根棍子，照图里那种拼法，为什么围不成三角形？"),
    ]
    for key, url, content, answer, analysis, query in figures:
        add(key, "数学", 1, "MEDIUM", ["几何", "看图"], content, answer, analysis, query, url)


def more_subjects():
    n = 1
    for mass, velocity in [(2, 3), (0.5, 8), (4, 2)]:
        ke = 0.5 * mass * velocity * velocity
        add(
            f"ph-{n:04d}", "物理", 2, "EASY", ["动能"],
            f"质量 {mass} 千克的物体速度 {velocity} 米每秒，求动能。",
            f"{ke:g} 焦",
            "Ek=½mv²，先平方速度再乘质量的一半。",
            f"一个 {mass} 千克的物体跑到每秒 {velocity} 米，动能是多少焦？",
        )
        n += 1
        p = mass * velocity
        add(
            f"ph-{n:04d}", "物理", 2, "EASY", ["动量"],
            f"质量 {mass} 千克、速度 {velocity} 米每秒，求动量大小。",
            f"{p:g} 千克米每秒",
            "p=mv，不要再平方。",
            f"{mass} 千克、每秒 {velocity} 米，动量有多大？不要和动能搞混。",
        )
        n += 1
    for r1, r2 in [(4, 6), (10, 10), (2, 8)]:
        series = r1 + r2
        parallel = 1 / (1 / r1 + 1 / r2)
        add(
            f"ph-{n:04d}", "物理", 2, "MEDIUM", ["电阻", "串并联"],
            f"{r1} 欧和 {r2} 欧先串联，总电阻是多少。若改成并联呢。",
            f"串联 {series:g} 欧，并联 {parallel:.3g} 欧。",
            "串联相加。并联是倒数之和再倒数。",
            f"{r1} 欧跟 {r2} 欧并在一起，总电阻比其中较小的那个还小吗？具体是多少？",
        )
        n += 1
    for conc, volume, ion in [("0.2", 0.5, "钠离子"), ("0.1", 2, "氯离子"), ("1", 0.25, "氢离子")]:
        amount = float(conc) * volume
        add(
            f"ch-{n:04d}", "化学", 3, "EASY", ["物质的量浓度"],
            f"{conc} 摩每升的溶液取 {volume} 升，其中{ion}如果就是溶质离子且系数为 1，求该离子的物质的量。",
            f"{amount:g} 摩",
            "n=cV。系数是 1 时离子物质的量等于溶质物质的量。",
            f"浓度 {conc} 摩每升，取了 {volume} 升，{ion}有几摩？",
        )
        n += 1


def main():
    math_families()
    more_subjects()
    stories()
    figures()
    keys = [item["key"] for item in items]
    if len(keys) != len(set(keys)):
        raise SystemExit("key 重复")
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(items)} -> {OUT}")


if __name__ == "__main__":
    main()
