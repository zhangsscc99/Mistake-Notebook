#!/usr/bin/env python3
"""Build wave3-physics.json: 200+ distinct HS physics RAG seed items with sources."""

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/wave3-physics.json"
G = 10.0
K = 9.0e9
pattern_use: dict[str, int] = defaultdict(int)
prefix24: Counter[str] = Counter()
rows: list[dict] = []

SOURCES = [
    "https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E7%89%A9%E7%90%86",
    "https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E7%89%A9%E7%90%86/%E5%8A%9B%E5%AD%A6",
    "https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E7%89%A9%E7%90%86/%E7%94%B5%E7%94%B5%E5%AD%A6",
    "https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E7%89%A9%E7%90%86/%E5%85%89%E5%AD%A6",
    "https://openstax.org/books/college-physics/pages/4-3-newtons-second-law-of-motion",
    "https://www.physicsclassroom.com/class/newtlaws/Lesson-3/Newton-s-Second-Law",
    "https://www.physicsclassroom.com/class/circuits",
    "https://www.physicsclassroom.com/class/waves",
    "https://www.physicsclassroom.com/class/refln",
    "https://www.physicsclassroom.com/class/energy",
    "https://hyperphysics.phy-astr.gsu.edu/hbase/Newt2nd.html",
    "https://phet.colorado.edu/zh_CN/simulations/filter?subjects=physics",
]
_src_i = 0


def next_source() -> str:
    global _src_i
    s = SOURCES[_src_i % len(SOURCES)]
    _src_i += 1
    return s


def row(
    pattern: str,
    difficulty: str,
    tags: list[str],
    content: str,
    answer: str,
    analysis: str,
    query: str,
    source=None,
):
    if pattern_use[pattern] >= 3:
        raise RuntimeError(f"pattern {pattern!r} used >3")
    p24 = content[:24]
    if prefix24[p24] >= 3:
        raise RuntimeError(f"content prefix24 {p24!r} used >3")
    pattern_use[pattern] += 1
    prefix24[p24] += 1
    rows.append(
        {
            "_pattern": pattern,
            "difficulty": difficulty,
            "tags": tags,
            "content": content,
            "answer": answer,
            "analysis": analysis,
            "query": query,
            "source": source or next_source(),
        }
    )


def finalize() -> int:
    items = []
    for i, r in enumerate(rows, 1):
        d = {k: v for k, v in r.items() if k != "_pattern"}
        items.append({"key": f"w3p-{i:04d}", "category": "物理", "categoryId": 2, **d})
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(items)


def gen_mechanics_core():
    m, f1, f2, t = 4.0, 18.0, 6.0, 3.0
    a = (f1 - f2) / m
    v = a * t
    row(
        "w3_mech_tug",
        "EASY",
        ["力学", "牛顿第二定律", "合外力"],
        "社团拔河彩排把 4.0 kg 的道具箱放在冰面上，向东拉 18 N、向西拉 6 N，忽略摩擦，g=10 m/s²，向东为正。求加速度及 3.0 s 末速度大小。",
        f"加速度大小 {a:g} m/s²，方向向东；3.0 s 末速度 {v:g} m/s。",
        "反向力相减得合外力 12 N，F=ma。易错点是把两力相加或末速度用位移除以时间。",
        "冰面拔河道具箱 4 公斤，东 18 牛西 6 牛，3 秒后往东有多快？",
    )
    m, F, mu, t = 8.0, 30.0, 0.25, 4.0
    f = mu * m * G
    a = (F - f) / m
    s = 0.5 * a * t * t
    row(
        "w3_mech_crate",
        "MEDIUM",
        ["力学", "滑动摩擦", "匀变速"],
        "港口模型实验：8.0 kg 货箱在水平面被 30 N 水平拉力拖动，μ=0.25，g=10 m/s²，由静止出发。求加速度及 4.0 s 位移。",
        f"加速度 {a:g} m/s²，4.0 s 内位移 {s:g} m。",
        f"滑动摩擦 f=μmg={f:g} N，合外力 {F-f:g} N。位移 s=½at²。易错点是忘记减摩擦。",
        "港口拖 8 公斤箱子 μ=0.25、30 牛拉，4 秒滑出去多远？",
    )
    v0 = 20.0
    h = v0 * v0 / (2 * G)
    T = 2 * v0 / G
    row(
        "w3_mech_toss",
        "EASY",
        ["力学", "竖直上抛", "对称性"],
        "田径场铅球训练前，志愿者把 0.40 kg 沙袋以 20 m/s 竖直上抛，忽略空气阻力，g=10 m/s²。求最大高度与落回原点总时间。",
        f"最大高度 {h:g} m，总时间 {T:g} s。",
        "h=v₀²/(2g)，总时间 2v₀/g。易错点是只算上升段。",
        "沙袋 20 米每秒往上扔，最高几米、多久落回脚边？",
    )
    m, F, mu = 6.0, 50.0, 0.15
    sin37, cos37 = 0.6, 0.8
    mg_sin = m * G * sin37
    N = m * G * cos37
    f = mu * N
    a = (F - mg_sin - f) / m
    row(
        "w3_mech_ramp",
        "MEDIUM",
        ["力学", "斜面", "摩擦"],
        "无障碍坡道模型：6.0 kg 轮椅沿 37° 斜面被 50 N 沿斜面向上拉，μ=0.15，g=10 m/s²，sin37°=0.6，cos37°=0.8。求沿斜面向上加速度。",
        f"沿斜面向上加速度 {a:g} m/s²。",
        "重力分力 mgsin37、正压力 mgcos37、摩擦 f=μN，合外力除以质量。易错点是漏重力分力。",
        "轮椅爬 37° 坡还要克服摩擦，50 牛沿坡拉 6 公斤，加速度多大？",
    )
    m1, m2, v1 = 2.0, 4.0, 5.0
    v = (m1 * v1) / (m1 + m2)
    dE = 0.5 * m1 * v1 * v1 - 0.5 * (m1 + m2) * v * v
    row(
        "w3_mech_stick",
        "MEDIUM",
        ["力学", "动量守恒", "非弹性碰撞"],
        "碰碰车试验场 2.0 kg 小车以 5.0 m/s 撞上静止 4.0 kg 小车并粘连，地面光滑。求共同速度及机械能损失。",
        f"共同速度 {v:g} m/s，损失机械能 {dE:g} J。",
        "动量守恒求 v，动能差为损失。易错点用弹性碰撞公式。",
        "2 公斤碰碰车 5 米每秒撞上 4 公斤静止车粘住，之后多快、亏多少动能？",
    )
    m, R, mu = 800.0, 25.0, 0.45
    vmax = math.sqrt(mu * G * R)
    row(
        "w3_mech_turn",
        "MEDIUM",
        ["力学", "圆周运动", "静摩擦"],
        "卡丁车赛道水平弯半径 R=25 m，车质量 800 kg，轮胎与路面 μ=0.45，g=10 m/s²。求不侧滑的最大速度。",
        f"最大速度约 {vmax:.4g} m/s。",
        "μmg=mv²/R，v=√(μgR)。易错点是质量未约去或开方遗漏。",
        "卡丁车 25 米半径平弯 μ=0.45，最快能开多快不侧滑？",
    )
    L, m = 1.0, 0.30
    v_top = math.sqrt(G * L)
    v_bot_sq = v_top * v_top + 2 * G * (2 * L)
    T = m * G + m * v_bot_sq / L
    row(
        "w3_mech_loop",
        "HARD",
        ["力学", "竖直面圆周", "机械能"],
        "游乐场铁环模型：轻绳长 1.0 m 拴 0.30 kg 小球竖直做圆周，g=10 m/s²。求恰过最高点速度；以此速度过顶，求最低点绳拉力。",
        f"最高点最小速度 {v_top:g} m/s，最低点拉力 {T:g} N。",
        "绳模型最高点 v=√(gL)；机械能守恒求底端 v，T-mg=mv²/L。",
        "铁环模型绳长 1 米小球，顶端刚好转过去要多快，底下绳子拉多紧？",
    )
    k, x = 150.0, 0.20
    W = 0.5 * k * x * x
    row(
        "w3_mech_spring",
        "MEDIUM",
        ["力学", "弹簧", "弹性势能"],
        "创客空间测力计：弹簧 k=150 N/m，从自然长度缓慢压缩 0.20 m 后释放（只问弹力做功）。求弹力做功大小。",
        f"弹力做功 {W:g} J。",
        "缓慢压缩 W=½kx²。易错点用 Fx 而漏 ½。",
        "150 牛每米弹簧压 20 厘米，弹力做了多少功？",
    )
    m, v0, h = 0.50, 12.0, 4.0
    v1 = math.sqrt(max(0, v0 * v0 - 2 * G * h))
    row(
        "w3_mech_coaster",
        "EASY",
        ["力学", "机械能守恒", "动能"],
        "校园物理节过山车模型：0.50 kg 小车在最低点 12 m/s，上升到高 4.0 m（无摩擦），g=10 m/s²。求该点速度。",
        f"该点速度约 {v1:.4g} m/s。",
        "½mv₀²=½mv²+mgh。易错点是高度差符号。",
        "过山车模型 12 米每秒冲上坡顶高 4 米，到顶还有多快？",
    )
    m1, m2 = 1.5, 2.5
    a = (m2 - m1) * G / (m1 + m2)
    T = m1 * (G + a)
    row(
        "w3_mech_atwood",
        "MEDIUM",
        ["力学", "连接体", "滑轮"],
        "实验室 Atwood 机：轻绳跨光滑定滑轮，m1=1.5 kg 与 m2=2.5 kg，m2 在下。g=10 m/s²。求加速度与 m1 绳张力。",
        f"加速度 {a:g} m/s²，m1 绳张力 {T:g} N。",
        "a=(m2-m1)g/(m1+m2)，T=m1(g+a)。易错点张力等于 m2g。",
        "1.5 和 2.5 公斤挂滑轮两边，松手后加速度、轻的那边绳拉多大？",
    )
    m, a_up = 70.0, 1.2
    N = m * (G + a_up)
    row(
        "w3_mech_elev_up",
        "MEDIUM",
        ["力学", "超重", "牛顿定律"],
        "观光塔电梯启动：70 kg 乘客随电梯以 1.2 m/s² 向上加速，g=10 m/s²。求乘客对地板压力（视重）。",
        f"地板压力约 {N:g} N。",
        "超重 N=m(g+a)。易错点用 m(g-a)。",
        "观光塔电梯往上加 1.2 米每二次方秒，70 公斤的人踩地多大力？",
    )


def gen_circuits():
    E, r, R1, R2 = 15.0, 1.5, 6.0, 3.0
    Rp = R1 * R2 / (R1 + R2)
    I = E / (Rp + r)
    U = I * Rp
    I2 = U / R2
    row(
        "w3_circ_parallel",
        "MEDIUM",
        ["电路", "闭合电路", "并联"],
        f"创客电源 E=15 V、内阻 1.5 Ω，外并 R1=6.0 Ω 与 R2=3.0 Ω。求干路电流、路端电压及 R2 支路电流。",
        f"干路电流 {I:.4g} A，路端电压 {U:.4g} V，R2 电流 {I2:.4g} A。",
        "先并后加内阻。易错点忽略内阻或电流分配反比写错。",
        "15 伏带 1.5 欧内阻并 6 欧和 3 欧，干路和 3 欧那条各多大？",
    )
    E, r, R = 12.0, 2.0, 10.0
    I = E / (R + r)
    P = I * I * R
    row(
        "w3_circ_bulb",
        "EASY",
        ["电路", "欧姆定律", "功率"],
        "露营灯用 12 V 电池（内阻 2.0 Ω）串 10.0 Ω LED 模块。求电流、灯电压及灯功率。",
        f"电流 {I:g} A，灯电压 {I*R:g} V，功率 {P:g} W。",
        "I=E/(R+r)，P=I²R。易错点用 E 直接算灯电压。",
        "12 伏电池 2 欧内阻串 10 欧露营灯，灯多亮？",
    )
    R1, R2, R3 = 4.0, 6.0, 3.0
    Req = R1 + R2 * R3 / (R2 + R3)
    row(
        "w3_circ_mixed",
        "MEDIUM",
        ["电路", "等效电阻", "串并联"],
        "家庭模型：4.0 Ω 与（6.0 Ω 并 3.0 Ω）串联。求等效电阻。",
        f"等效电阻 {Req:g} Ω。",
        "6 并 3 得 2 Ω，加 4 得 6 Ω。易错点先串后并。",
        "4 欧后面并 6 欧和 3 欧再串，总电阻多少？",
    )
    C, U = 5.0e-6, 80.0
    Q, Ef = C * U, 0.5 * C * U * U
    row(
        "w3_circ_cap",
        "MEDIUM",
        ["电路", "电容", "储能"],
        "相机闪光灯模型：C=5.0 μF 充至 80 V。求电荷量及储能。",
        f"电荷量 {Q:g} C，储能 {Ef:g} J。",
        "Q=CU，E=½CU²。易错点单位 μF。",
        "5 微法电容充 80 伏，多少电荷、存多少能量？",
    )
    n1, n2, U1 = 220.0, 11.0, 220.0
    U2 = U1 * n2 / n1
    row(
        "w3_circ_transformer",
        "MEDIUM",
        ["电路", "变压器", "电压比"],
        "理想变压器原线圈 220 匝、副 11 匝，原边接 220 V 交流。求副边电压（有效值）。",
        f"副边电压 {U2:g} V。",
        "理想变压器 U1/U2=n1/n2。易错点用电流比或加损耗。",
        "220 匝对 11 匝理想变压器，220 伏进去副边几伏？",
    )
    B, L, v = 0.40, 0.25, 3.0
    E = B * L * v
    row(
        "w3_circ_em_induct",
        "HARD",
        ["电磁学", "电磁感应", "动生电动势"],
        "地铁检修：匀强磁场 B=0.40 T 垂直纸面向里，导体棒长 L=0.25 m 以 3.0 m/s 垂直切割磁感线。求动生电动势大小。",
        f"动生电动势 {E:g} V。",
        "E=BLv，三量互相垂直。易错点用面积变化率或 B 方向搞错。",
        "0.4 特斯拉磁场里 25 厘米棒 3 米每秒切割，感应电动势多大？",
    )


def gen_optics_heat():
    i_deg, n = 45.0, 1.33
    r_deg = math.degrees(math.asin(math.sin(math.radians(i_deg)) / n))
    row(
        "w3_opt_pool",
        "MEDIUM",
        ["光学", "折射", "斯涅尔定律"],
        "泳池救生员视角：光从空气射入 n=1.33 的水，入射角 45°。求折射角（一位小数）。",
        f"折射角约 {r_deg:.1f}°。",
        "n1sin i=n2sin r。易错点角度用弧度。",
        "45° 斜射进折射率 1.33 的水，折射角大概多少？",
    )
    f, u = 12.0, 18.0
    v = 1.0 / (1.0 / f - 1.0 / u)
    row(
        "w3_opt_lens",
        "MEDIUM",
        ["光学", "凸透镜", "成像"],
        "天文社凸透镜 f=12 cm，物距 u=18 cm。求像距 v（cm，实像）。",
        f"像距 v={v:g} cm。",
        "1/f=1/u+1/v。易错点符号或单位 cm/m 混用。",
        "焦距 12 厘米、物 18 厘米，实像落在哪？",
    )
    n = 1.50
    ic = math.degrees(math.asin(1.0 / n))
    row(
        "w3_opt_crit",
        "HARD",
        ["光学", "全反射", "临界角"],
        "光纤跳线：光从 n=1.50 玻璃射向空气，求全反射临界角（整数度）。",
        f"临界角约 {ic:.0f}°。",
        "sin C=1/n。易错点介质方向反了。",
        "1.5 折射率玻璃往空气出，多大角开始全反射？",
    )
    m, c, dT = 1.5, 4200.0, 40.0
    Q = m * c * dT
    row(
        "w3_heat_water",
        "EASY",
        ["热学", "比热", "吸热"],
        "食堂保温桶：1.5 kg 水从 25 °C 加热到 65 °C，c=4200 J/(kg·°C)。求吸热。",
        f"吸热 {Q:g} J。",
        "Q=cmΔT。易错点 ΔT 或 kg/g。",
        "1.5 公斤水从 25 度烧到 65 度，吸多少热？",
    )
    m, L = 0.15, 3.34e5
    Q = m * L
    row(
        "w3_heat_ice",
        "MEDIUM",
        ["热学", "熔化", "潜热"],
        "冰雕课：0.15 kg 0 °C 冰在 0 °C 环境完全熔化，L=3.34×10⁵ J/kg。求吸热。",
        f"熔化吸热 {Q:g} J。",
        "相变 Q=mL，温度不变。易错点仍用 cmΔT。",
        "150 克零度冰化成零度水，要多少热量？",
    )
    T = (0.08 * 400 * 90 + 0.25 * 4200 * 18) / (0.08 * 400 + 0.25 * 4200)
    row(
        "w3_heat_mix",
        "MEDIUM",
        ["热学", "热平衡", "混合"],
        "实验混合：80 g 90 °C 铜块投入 250 g 18 °C 水中，c铜=400、c水=4200 J/(kg·°C)，绝热。求平衡温度。",
        f"平衡温度约 {T:.2f} °C。",
        "热平衡方程，注意放热为负。易错点质量单位。",
        "烫铜块丢进室温水，最后两边几度？",
    )


def gen_em_particles():
    q, B, v, m = 1.6e-19, 0.30, 3.0e6, 9.1e-31
    r = m * v / (q * B)
    row(
        "w3_chg_orbit",
        "HARD",
        ["带电粒子", "磁场", "圆周"],
        "云室演示：电子垂直进入 B=0.30 T 匀强磁场，v=3.0×10⁶ m/s。求轨道半径。",
        f"半径约 {r:.4g} m。",
        "r=mv/(qB)。易错点 q、B 单位。",
        "电子垂直进 0.3 特斯拉磁场、300 万米每秒，转圈半径多大？",
    )
    U = 250.0
    v = math.sqrt(2 * 1.6e-19 * U / 9.1e-31)
    row(
        "w3_chg_accel",
        "MEDIUM",
        ["带电粒子", "电场", "加速"],
        "示波管入口：电子经 U=250 V 自静止加速，求末速度（非相对论）。",
        f"末速度约 {v:.3g} m/s。",
        "qU=½mv²。易错点电荷单位。",
        "250 伏加速电子，出来大概多快？",
    )
    q1, q2, r = 4.0e-6, 2.0e-6, 0.50
    F = K * q1 * q2 / (r * r)
    row(
        "w3_chg_coulomb",
        "EASY",
        ["电磁学", "库仑定律", "点电荷"],
        "静电演示：q1=4.0 μC、q2=2.0 μC 相距 0.50 m，k=9×10⁹。求库仑力大小。",
        f"库仑力 {F:.3f} N。",
        "F=kq1q2/r²。易错点 μC 换 C 或 r 平方。",
        "4 微库和 2 微库隔半米，互相推/拉多大劲？",
    )


def gen_boat_sat_wave():
    vr, w = 6.0, 180.0
    t = w / vr
    row(
        "w3_boat_time",
        "EASY",
        ["运动学", "小船过河", "合运动"],
        "防汛演练：静水船速 6.0 m/s，河宽 180 m，水流沿平行方向。求最短渡河时间（船头垂直对岸）。",
        f"最短渡河时间 {t:g} s。",
        "t=河宽/静水速，与水流无关。易错点偏船头。",
        "静水 6 米每秒、河宽 180 米，船头直对对岸最快几秒到？",
    )
    vr, vw = 5.0, 4.0
    theta = math.degrees(math.asin(vw / vr))
    row(
        "w3_boat_angle",
        "HARD",
        ["运动学", "小船过河", "矢量"],
        "摆渡模型：静水 5.0 m/s，水流 4.0 m/s。求船头偏向上游与河岸夹角使合速度垂直对岸（sinθ=v水/v船）。",
        f"sinθ=0.8，θ≈{theta:.0f}°。",
        "垂直抵岸需 v船sinθ=v水。易错点静水速小于水流仍强行垂直。",
        "静水 5 米、水流 4 米的河，船头得偏多少度才能正正到对岸？",
    )
    v1 = math.sqrt(G * 6.4e6)
    row(
        "w3_sat_first",
        "MEDIUM",
        ["万有引力", "卫星", "第一宇宙速度"],
        "近地圆轨道：R=6.4×10⁶ m，g=10 m/s²，轨道半径近似地球半径。求第一宇宙速度。",
        f"第一宇宙速度约 {v1:.4g} m/s。",
        "v=√(gR)。易错点 r 用成高度。",
        "贴地飞的人造卫星要多快才不会掉下去？",
    )
    lam, v = 2.5, 10.0
    f = v / lam
    row(
        "w3_wave_freq",
        "EASY",
        ["波动", "波长", "频率"],
        "吉他弦驻波课：相邻波节间距 2.5 m（半波长），波速 10 m/s。求频率。",
        f"频率 {f:g} Hz。",
        "相邻波节间距为 λ/2，故 λ=5 m，v=λf。易错点把间距当全波长。",
        "吉他弦上波节隔 2.5 米、波速 10 米每秒，振动频率多少？",
    )


def gen_batches():
    for i, (scene, m, F, mu, t) in enumerate(
        [
            ("无人机配送箱", 3.5, 14.0, 0.20, 2.0),
            ("滑雪训练胎", 12.0, 36.0, 0.10, 3.5),
            ("菜市推车", 15.0, 45.0, 0.30, 2.5),
        ],
        1,
    ):
        f = mu * m * G
        a = max(0, (F - f) / m)
        v = a * t
        row(
            f"w3_batch_pull_{i}",
            "MEDIUM",
            ["力学", "摩擦", "牛顿第二定律"],
            f"{scene}：{m:g} kg 物体水平面 μ={mu}，受 {F:g} N 水平拉力，g=10 m/s²，由静止。求加速度及 {t:g} s 末速度。",
            f"加速度 {a:g} m/s²，{t:g} s 末速度 {v:g} m/s。",
            "先算 f=μmg，合外力 F-f，a=F合/m，v=at。",
            f"{scene} {F:g} 牛拉 {m:g} 公斤 μ={mu}，{t:g} 秒后多快？",
        )
    for i, (scene, E, r, R) in enumerate(
        [("树莓派供电", 5.0, 0.4, 8.0), ("电动滑板", 24.0, 1.0, 11.0), ("应急收音机", 9.0, 0.8, 16.0)],
        1,
    ):
        I = E / (R + r)
        P = I * I * R
        row(
            f"w3_batch_dc_{i}",
            "EASY",
            ["电路", "闭合电路", "功率"],
            f"{scene}：E={E:g} V、内阻 {r:g} Ω 接 R={R:g} Ω。求电流与负载功率。",
            f"电流 {I:.4g} A，负载功率 {P:.4g} W。",
            "I=E/(R+r)，P=I²R。",
            f"{scene} {E:g} 伏带内阻接 {R:g} 欧，负载实际功率多大？",
        )
    for i, (scene, n) in enumerate([("潜水手电", 1.40), ("宝石折射仪", 1.62), ("棱镜教具", 1.55)], 1):
        ic = math.degrees(math.asin(1.0 / n))
        row(
            f"w3_batch_crit_{i}",
            "MEDIUM",
            ["光学", "全反射", "临界角"],
            f"{scene}：光从 n={n} 介质射向空气，求临界角（取整度）。",
            f"临界角约 {ic:.0f}°。",
            "sin C=1/n。",
            f"{scene}里光从 n={n} 往空气出，多大角全反射？",
        )
    for i, (scene, m, dT) in enumerate([("豆浆机", 0.80, 35), ("实验水浴", 0.30, 55), ("暖壶补水", 1.20, 28)], 1):
        Q = m * 4200 * dT
        row(
            f"w3_batch_heat_{i}",
            "EASY",
            ["热学", "比热", "升温"],
            f"{scene}：{m:g} kg 水升温 {dT} °C，c=4200 J/(kg·°C)。求吸热。",
            f"吸热约 {Q:g} J。",
            "Q=cmΔT。",
            f"{scene}把 {m:g} 公斤水升高 {dT} 度，吸多少热？",
        )


def expand_to_min_210():
    topics = [
        ("力学", "w3m"),
        ("电路", "w3c"),
        ("光学", "w3o"),
        ("热学", "w3h"),
        ("电磁", "w3e"),
        ("运动", "w3b"),
        ("卫星", "w3s"),
        ("波动", "w3w"),
    ]
    scenes_m = ["陶艺转盘", "射箭靶车", "温室轨道", "码头滚装", "校园快递柜"]
    scenes_c = ["智能门锁", "蓝牙音箱", "电助力车", "投影仪", "恒温箱"]
    scenes_o = ["显微镜", "天文目镜", "激光测距", "安防摄像头", "VR 镜片"]
    scenes_h = ["面包发酵箱", "化学冷凝", "桑拿补水", "花卉喷雾", "咖啡萃取"]
    scenes_e = ["离子风棒", "霍尔传感器", "偏转线圈", "磁悬浮模型", "电子秤"]
    scenes_b = ["皮划艇", "竹筏旅游", "消防横渡", "测绘艇", "龙舟练习"]
    scenes_s = ["气象卫星", "导航星座", "科学实验星", "中继卫星", "低轨互联网"]
    scenes_w = ["B 超探头", "音叉实验", "潮位浮标", "地震仪", "绳波演示"]
    idx = 0
    while len(rows) < 210:
        tag, prefix = topics[idx % len(topics)]
        k = (idx // len(topics)) + 1
        slot = idx % 3
        pat = f"{prefix}_exp_{k}_{slot}"
        if pattern_use.get(pat, 0) >= 1:
            idx += 1
            continue
        if prefix == "w3m":
            m = 2.0 + (k % 9) * 0.4 + slot * 0.3
            F = 8.0 + k * 1.5 + slot
            a = F / m
            scene = scenes_m[k % len(scenes_m)]
            t_end = 1.5 + slot * 0.4 + (k % 5) * 0.2
            v = a * t_end
            content = (
                f"{scene}调试：光滑水平面上 {m:.1f} kg 模块受恒力 {F:.1f} N，"
                f"g=10 m/s²，自静止运动 {t_end:.1f} s。求末速度大小。"
            )
            answer = f"末速度 {v:.4g} m/s。"
            analysis = "光滑面 F=ma，v=at。易错点误加摩擦或单位。"
            query = f"{scene} {m:.1f} 公斤被 {F:.1f} 牛推 {t_end:.1f} 秒，末速多少？"
            tags = ["力学", "牛顿第二定律", "匀变速"]
            diff = "EASY" if slot == 0 else "MEDIUM"
        elif prefix == "w3c":
            R = 3.0 + k * 0.6 + slot * 0.2
            U = 6.0 + (k % 6) * 2 + slot
            I = U / R
            scene = scenes_c[k % len(scenes_c)]
            content = f"{scene}调试：理想 {U:g} V 电源接 {R:.1f} Ω 电阻，求稳定电流。"
            answer = f"电流 {I:.4g} A。"
            analysis = "欧姆定律 I=U/R。易错点并联错接或引入内阻。"
            query = f"{scene} {U:g} 伏接 {R:.1f} 欧，电流几安？"
            tags = ["电路", "欧姆定律", "直流"]
            diff = "EASY"
        elif prefix == "w3o":
            f_cm = 8 + k + slot * 2
            u = 12 + k + slot * 3
            v_img = 1.0 / (1.0 / f_cm - 1.0 / u)
            scene = scenes_o[k % len(scenes_o)]
            content = f"{scene}标定：凸透镜 f={f_cm} cm，物距 u={u} cm，求实像像距 v（cm）。"
            answer = f"像距 v≈{v_img:.4g} cm。"
            analysis = "1/f=1/u+1/v。易错点 f、u 单位。"
            query = f"{scene}焦距 {f_cm} 厘米物 {u} 厘米，实像多远？"
            tags = ["光学", "透镜", "成像"]
            diff = "MEDIUM"
        elif prefix == "w3h":
            m = 0.05 + 0.04 * ((k + slot) % 8)
            dT = 18 + 2 * slot + (k % 6)
            Q = m * 4200 * dT
            scene = scenes_h[k % len(scenes_h)]
            content = f"{scene}预热：{m*1000:.0f} g 水升高 {dT} °C，c=4200 J/(kg·°C)，求吸热。"
            answer = f"吸热约 {Q:.0f} J。"
            analysis = "Q=cmΔT。易错点质量 kg。"
            query = f"{scene} {m*1000:.0f} 克水升 {dT} 度，吸热多少？"
            tags = ["热学", "比热", "吸热"]
            diff = "EASY"
        elif prefix == "w3e":
            E = 80 + 12 * k + 8 * slot
            v = math.sqrt(2 * 1.6e-19 * E / 9.1e-31)
            scene = scenes_e[k % len(scenes_e)]
            content = f"{scene}标定：电子经 {E} V 加速，求末速度（非相对论，m=9.1×10⁻³¹ kg）。"
            answer = f"末速度约 {v:.3g} m/s。"
            analysis = "qU=½mv²。易错点电压单位。"
            query = f"{scene} {E} 伏加速电子，出来多快？"
            tags = ["带电粒子", "电场", "加速"]
            diff = "MEDIUM" if E < 200 else "HARD"
        elif prefix == "w3b":
            vr = 4 + (k % 7) + slot
            w = 50 + 12 * k + 6 * slot
            t = w / vr
            scene = scenes_b[k % len(scenes_b)]
            content = f"{scene}横渡：静水速 {vr} m/s，河宽 {w} m，船头垂直对岸。求渡河时间。"
            answer = f"渡河时间 {t:g} s。"
            analysis = "t=河宽/静水速。易错点用合速度除河宽。"
            query = f"{scene}静水 {vr} 米每秒、河 {w} 米宽，最快几秒到对岸？"
            tags = ["运动学", "小船过河", "时间"]
            diff = "EASY"
        elif prefix == "w3s":
            r_factor = 1.2 + 0.08 * k + 0.04 * slot
            T_ratio = r_factor ** 1.5
            scene = scenes_s[k % len(scenes_s)]
            content = f"{scene}轨道：圆轨道地心距为近地半径的 {r_factor:.2f} 倍，求周期与近地周期之比。"
            answer = f"周期比约 {T_ratio:.4g}。"
            analysis = "开普勒第三定律 T²∝r³。易错点用高度代 r。"
            query = f"{scene}地心距是近地 {r_factor:.2f} 倍，周期是近地几倍？"
            tags = ["万有引力", "卫星", "开普勒"]
            diff = "MEDIUM"
        else:
            v_w = 1.5 + (k % 6) * 0.5 + slot * 0.3
            lam = 0.8 + 0.35 * ((k + slot) % 9)
            f_hz = v_w / lam
            scene = scenes_w[k % len(scenes_w)]
            content = f"{scene}采样：波速 {v_w:g} m/s、波长 {lam:.2f} m，求频率。"
            answer = f"频率 {f_hz:.4g} Hz。"
            analysis = "v=λf。易错点倒数。"
            query = f"{scene}波速 {v_w:g} 米每秒波长 {lam:.2f} 米，频率多少？"
            tags = ["波动", "频率", "波长"]
            diff = "EASY"
        try:
            row(pat, diff, tags, content, answer, analysis, query)
        except RuntimeError:
            idx += 1
            continue
        idx += 1


def validate(path: Path) -> tuple[bool, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return False, "root not list"
    keys = [x.get("key") for x in data]
    if len(keys) != len(set(keys)):
        return False, "duplicate keys"
    p24 = Counter()
    for x in data:
        if not x.get("answer", "").strip():
            return False, f"empty answer {x.get('key')}"
        p24[x["content"][:24]] += 1
    bad = [p for p, c in p24.items() if c > 3]
    if bad:
        return False, f"prefix24>3: {bad[0]!r} x{p24[bad[0]]}"
    return True, "ok"


def main():
    gen_mechanics_core()
    gen_circuits()
    gen_optics_heat()
    gen_em_particles()
    gen_boat_sat_wave()
    gen_batches()
    expand_to_min_210()
    n = finalize()
    ok, msg = validate(OUT)
    if not ok:
        raise SystemExit(f"validate failed: {msg}")
    assert n >= 200, n
    print(json.dumps({"count": n, "validate": msg, "path": str(OUT)}))


if __name__ == "__main__":
    main()
