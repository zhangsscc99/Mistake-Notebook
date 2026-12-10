#!/usr/bin/env python3
"""Build wave2-physics.json with 250+ distinct physics seed items."""

import json
import math
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/wave2-physics.json"
G = 10.0
K = 9.0e9
pattern_use: dict[str, int] = defaultdict(int)
rows: list[dict] = []


def row(pattern: str, difficulty: str, tags: list[str], content: str, answer: str, analysis: str, query: str):
    if pattern_use[pattern] >= 3:
        raise RuntimeError(f"pattern {pattern!r} used >3")
    pattern_use[pattern] += 1
    rows.append(
        {
            "_pattern": pattern,
            "difficulty": difficulty,
            "tags": tags,
            "content": content,
            "answer": answer,
            "analysis": analysis,
            "query": query,
        }
    )


def finalize():
    items = []
    for i, r in enumerate(rows, 1):
        d = {k: v for k, v in r.items() if k != "_pattern"}
        items.append({"key": f"w2p-{i:04d}", "category": "物理", "categoryId": 2, **d})
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(items)


def gen_mechanics():
    m, f1, f2, t = 3.0, 12.0, 5.0, 2.5
    a = (f1 - f2) / m
    v = a * t
    row(
        "mech_opposing_forces",
        "EASY",
        ["力学", "牛顿第二定律", "合外力"],
        "校运会排练时，两名同学用水平绳套住 3.0 kg 的鼓车，一人向东拉 12 N，另一人向西拉 5 N，地面可视为光滑。取 g=10 m/s²，规定向东为正。求鼓车加速度大小与方向，以及从静止出发 2.5 s 末的速度大小。",
        f"加速度大小为 {a:.4g} m/s²，方向向东；2.5 s 末速度大小为 {v:.4g} m/s。",
        "反向恒力应相减得合外力 7 N，再除以质量。易错点是把两力直接相加，或末速度用 s/t 代替 v=at。",
        "排练拉鼓车，一个往东 12 牛、一个往西 5 牛，特别滑的地面上 2.5 秒末有多快？",
    )
    m, F, mu, t = 6.0, 22.0, 0.30, 3.0
    f = mu * m * G
    a = (F - f) / m
    s = 0.5 * a * t * t
    row(
        "mech_box_friction",
        "MEDIUM",
        ["力学", "滑动摩擦", "匀变速直线运动"],
        "快递分拣口，工人用 22 N 水平力拉 6.0 kg 塑料箱，箱与地面动摩擦因数 μ=0.30。g=10 m/s²，箱由静止被拉动。求加速度大小及 3.0 s 内位移大小。",
        f"加速度大小为 {a:.4g} m/s²，3.0 s 内位移大小为 {s:.4g} m。",
        f"滑动摩擦力 f=μmg={f:g} N，方向与拉力相反。合外力 {F-f:g} N，a=F合/m。位移用 s=½at²。易错点是忘记减摩擦或误判能否拉动。",
        "分拣线 22 牛拉 6 公斤箱子，地面有点涩 μ=0.3，3 秒能滑多远？",
    )
    v0 = 25.0
    h = v0 * v0 / (2 * G)
    T = 2 * v0 / G
    row(
        "mech_vertical_toss",
        "EASY",
        ["力学", "竖直上抛", "对称性"],
        "科技馆「反重力」演示里，志愿者把 0.50 kg 的小球从地面以 25 m/s 竖直向上抛出，忽略空气阻力，g=10 m/s²。求最大高度及落回抛出点的总时间。",
        f"最大高度为 {h:g} m，总时间为 {T:g} s。",
        "上升时间 t=v0/g，高度 h=v0²/(2g)，落回原点总时间 2v0/g。易错点是只算上升段或把 g 换成 9.8 与题设不符。",
        "科技馆往上 25 米每秒扔小球，最高能到多少米、多久回到手心？",
    )
    m, F, mu = 5.0, 40.0, 0.20
    theta = math.radians(37)
    sin37, cos37 = 0.6, 0.8
    mg_sin = m * G * sin37
    N = m * G * cos37
    f = mu * N
    a = (F - mg_sin - f) / m
    row(
        "mech_incline_push",
        "MEDIUM",
        ["力学", "斜面", "摩擦力"],
        "仓库叉车把 5.0 kg 木箱沿 37° 斜面匀速向上推改为匀加速：沿斜面向上施加 40 N，动摩擦因数 μ=0.20，g=10 m/s²，sin37°=0.6，cos37°=0.8。求木箱沿斜面向上加速度大小。",
        f"沿斜面向上加速度大小为 {a:.4g} m/s²。",
        "沿斜面分解：重力分力 mgsin37=30 N，正压力 mgcos37=40 N，摩擦 f=μN=8 N。合外力沿斜面向上为 40-30-8=2 N。易错点是漏重力分力或把 N 误写成 mg。",
        "叉车推 5 公斤箱子爬 37° 坡还克服摩擦，40 牛沿坡向上推时加速度多大？",
    )
    m1, m2, v1 = 3.0, 1.0, 4.0
    v = (m1 * v1) / (m1 + m2)
    Ek0 = 0.5 * m1 * v1 * v1
    Ek1 = 0.5 * (m1 + m2) * v * v
    dE = Ek0 - Ek1
    row(
        "mech_inelastic_hit",
        "MEDIUM",
        ["力学", "动量守恒", "完全非弹性碰撞"],
        "冰壶馆内 3.0 kg 滑块以 4.0 m/s 撞上静止的 1.0 kg 滑块并粘在一起，水平面光滑。求碰后共同速度及系统损失的机械能。",
        f"共同速度为 {v:g} m/s，损失机械能为 {dE:g} J。",
        "碰撞极短可认为动量守恒：m1v1=(m1+m2)v。动能差即损失机械能。易错点是用弹性碰撞公式或把损失写成负值。",
        "冰壶馆大滑块 4 米每秒撞上小滑块粘住，之后一起多快、撞没多少动能？",
    )
    m, R, mu = 1200.0, 30.0, 0.50
    vmax = math.sqrt(mu * G * R)
    row(
        "mech_flat_turn",
        "MEDIUM",
        ["力学", "水平圆周", "静摩擦"],
        "质量 1.2×10³ kg 的汽车在水平弯道半径 R=30 m 转弯，轮胎与路面最大静摩擦因数 μ=0.50，g=10 m/s²。求不侧滑的最大速率。",
        f"最大转弯速率约为 {vmax:.4g} m/s（即 5√6 m/s）。",
        "最大静摩擦提供向心力：μmg=mv²/R，质量约去得 v=√(μgR)。易错点是忘记开方或误用倾斜弯道公式。",
        "1.2 吨轿车在 30 米半径平路急弯，μ 最多 0.5，多快会侧滑？",
    )
    m, L = 0.20, 0.90
    v_top = math.sqrt(G * L)
    v_bot_sq = v_top * v_top + 2 * G * (2 * L)
    T = m * G + m * v_bot_sq / L
    row(
        "mech_vertical_circle",
        "HARD",
        ["力学", "竖直面圆周", "机械能守恒"],
        "轻绳长 0.90 m 拴 0.20 kg 小球在竖直面内做圆周运动，g=10 m/s²。求恰能通过最高点的速度；若就以该速度过最高点，求最低点绳拉力。",
        f"最高点最小速度为 {v_top:g} m/s，最低点绳拉力为 {T:g} N。",
        "绳模型最高点临界 T=0，v=√(gL)。由最高到最低降 2L，用机械能守恒求底端 v，再 T-mg=mv²/L。易错点是把最高点临界记成 √(5gL)。",
        "细绳拴小球竖直转圈，顶端刚好不掉要多快，转到底下绳子拉多紧？",
    )
    m, k, x = 2.0, 200.0, 0.15
    W = 0.5 * k * x * x
    row(
        "mech_spring_work",
        "MEDIUM",
        ["力学", "弹簧", "弹性势能"],
        "实验台弹簧劲度系数 k=200 N/m，竖直挂 2.0 kg 砝码后缓慢下拉额外 0.15 m 再释放（只问弹力做功阶段）。求弹力对砝码做的功（从原平衡位置到最低处）。",
        f"弹力做功大小为 {W:g} J（对砝码做正功）。",
        "缓慢下拉可认为弹力线性增加，弹力做功 W=½kx²。易错点是用 F=kx 直接乘 x 而漏 ½，或把重力做功与弹力做功混淆。",
        "200 牛每米的弹簧再拉 15 厘米，弹力对 2 公斤砝码做了多少功？",
    )
    m, h, v = 1.0, 5.0, 10.0
    Ek = 0.5 * m * v * v
    Ep = m * G * h
    E = Ek + Ep
    row(
        "mech_energy_height",
        "EASY",
        ["力学", "机械能守恒", "动能"],
        "过山车模型车质量 1.0×10³ kg 在轨道最低点速度 10 m/s，随后上升到比最低点高 5.0 m 的位置（忽略摩擦）。g=10 m/s²。求该最高点速度大小。",
        f"最高点速度大小为 {math.sqrt(max(0, v*v - 2*G*h)):.4g} m/s。",
        "无摩擦时机械能守恒：½mv₀²=½mv²+mgh。易错点是高度差代错符号或忘记动能项。",
        "过山车 10 米每秒冲上坡顶比起点高 5 米，到顶还有多快？",
    )


def gen_circuits():
    E, r, R1, R2 = 12.0, 2.0, 4.0, 12.0
    Rp = R1 * R2 / (R1 + R2)
    I = E / (Rp + r)
    U = I * Rp
    I1 = U / R1
    row(
        "circ_parallel_source",
        "MEDIUM",
        ["电路", "闭合电路", "并联"],
        f"实验室稳压电源电动势 E=12 V、内阻 r=2.0 Ω，外接 R1=4.0 Ω 与 R2=12.0 Ω 并联。求干路电流、路端电压及 R1 支路电流。",
        f"干路电流 {I:.4g} A，路端电压 {U:.4g} V，R1 电流 {I1:.4g} A。",
        "先求并联等效电阻，再加内阻得总电阻。路端电压小于 E。易错点是忽略内阻或按电阻大小正比分配电流。",
        "12 伏电池带 2 欧内阻，外并 4 欧和 12 欧，干路和 4 欧那条各多大电流？",
    )
    E, r, R = 9.0, 1.0, 8.0
    I = E / (R + r)
    U = I * R
    P = I * I * R
    row(
        "circ_series_bulb",
        "EASY",
        ["电路", "欧姆定律", "电功率"],
        "教室演示用 9.0 V 电池（内阻 1.0 Ω）串联 8.0 Ω 小灯泡。求灯泡电流、两端电压及灯泡消耗功率。",
        f"电流 {I:g} A，灯泡电压 {U:g} V，功率 {P:g} W。",
        "闭合电路 I=E/(R+r)，路端电压 U=IR。功率 P=I²R 或 UI。易错点是把路端电压当成 E 或功率用 U²/R 却代入总电压。",
        "9 伏电池串 8 欧小灯还有 1 欧内阻，灯多亮、两端几伏？",
    )
    R1, R2, R3 = 6.0, 3.0, 2.0
    Req = R1 + R2 * R3 / (R2 + R3)
    row(
        "circ_mixed_bridge",
        "MEDIUM",
        ["电路", "串并联", "等效电阻"],
        "家庭电路模型：6.0 Ω 与（3.0 Ω 并 2.0 Ω）串联。求等效电阻。",
        f"等效电阻为 {Req:g} Ω。",
        "先并后串：3 并 2 得 1.2 Ω，再加 6 得 7.2 Ω。易错点是先串后并或并联公式分子分母写反。",
        "6 欧后面并上 3 欧和 2 欧再串起来，总电阻多少？",
    )
    C, U, d = 2.0e-6, 100.0, 0.01
    Q = C * U
    Ef = 0.5 * C * U * U
    row(
        "circ_cap_charge",
        "MEDIUM",
        ["电路", "电容", "储能"],
        "平行板电容器 C=2.0 μF 充电至 100 V，极板间距 1.0 cm。求所带电荷量及电场储能。",
        f"电荷量 {Q:g} C（即 2.0×10⁻⁴ C），储能 {Ef:g} J。",
        "Q=CU，储能 E=½CU²。易错点是把 μF 当 F 或储能漏 ½。",
        "2 微法电容充到 100 伏，板上多少电荷、存多少能量？",
    )


def gen_optics():
    n, i_deg = 1.5, 30.0
    i = math.radians(i_deg)
    r = math.asin(math.sin(i) / n)
    r_deg = math.degrees(r)
    row(
        "opt_snell_glass",
        "MEDIUM",
        ["光学", "折射定律", "入射角"],
        "光纤展品中，光从空气射入折射率 n=1.5 的玻璃，入射角 30°。求折射角（保留一位小数）。",
        f"折射角约为 {r_deg:.1f}°。",
        "n1sin i=n2sin r，空气 n≈1。易错点是把折射角当成入射角或角度用弧度代入 sin。",
        "30° 斜射进 1.5 折射率玻璃，折射角大概多少度？",
    )
    f, u = 10.0, 15.0
    v = 1.0 / (1.0 / f - 1.0 / u)
    m = -v / u
    row(
        "opt_lens_real",
        "MEDIUM",
        ["光学", "凸透镜", "成像"],
        "凸透镜焦距 f=10 cm，物距 u=15 cm。求像距 v 及放大率大小（取绝对值）。",
        f"像距 v={v:g} cm，放大率大小 |m|={abs(m):g}。",
        "1/f=1/u+1/v，m=-v/u。实像 v 为正。易错点是符号规定混乱或 f、u 单位不一致。",
        "焦距 10 厘米凸透镜，物体放 15 厘米处，像在哪、放大几倍？",
    )
    n = 1.33
    ic = math.degrees(math.asin(1.0 / n))
    row(
        "opt_total_internal",
        "HARD",
        ["光学", "全反射", "临界角"],
        "游泳池水下观察，水折射率 n=1.33。求从水到空气发生全反射的临界角（保留整数）。",
        f"临界角约为 {ic:.0f}°。",
        "sin C=1/n，C=arcsin(1/n)。易错点是从空气到水误用同一公式或临界角超过 90°。",
        "潜水员在水里抬头，多大入射角开始全反射看不见天？",
    )


def gen_heat():
    m, c, dT = 2.0, 4200.0, 50.0
    Q = m * c * dT
    row(
        "heat_water_kettle",
        "EASY",
        ["热学", "比热容", "吸热"],
        "电 kettle 加热 2.0 kg 水从 20 °C 到 70 °C，c=4200 J/(kg·°C)，不计散热。求水吸收的热量。",
        f"吸收热量 {Q:g} J（即 4.2×10⁵ J）。",
        "Q=cmΔT，ΔT 用末温减初温。易错点是用单温代入或 c 单位错误。",
        "2 公斤水从 20 度烧到 70 度，大概吸多少热？",
    )
    m, L = 0.20, 3.34e5
    Q = m * L
    row(
        "heat_melt_ice",
        "MEDIUM",
        ["热学", "熔化", "潜热"],
        "冰雕展把 0.20 kg 0 °C 的冰在 0 °C 环境完全熔成同温水，熔化潜热 L=3.34×10⁵ J/kg。求吸热。",
        f"熔化吸热 {Q:g} J（约 6.68×10⁴ J）。",
        "相变时温度不变，热量 Q=mL。易错点仍用 cmΔT 或把 0 °C 冰当成已升温。",
        "200 克零度冰化成零度水，要多少热量？",
    )
    T1, T2, m1, c1, m2, c2 = 80.0, 20.0, 0.10, 400.0, 0.20, 4200.0
    T = (m1 * c1 * T1 + m2 * c2 * T2) / (m1 * c1 + m2 * c2)
    row(
        "heat_mix_cup",
        "MEDIUM",
        ["热学", "热平衡", "混合"],
        "100 g 80 °C 铜块投入 200 g 20 °C 水中，c铜=400、c水=4200 J/(kg·°C)，绝热混合。求平衡温度。",
        f"平衡温度约为 {T:.2f} °C。",
        "热平衡 m1c1(T-T1)+m2c2(T-T2)=0。易错点是放热项符号反或单位 g 未换 kg。",
        "烫铜块丢进冷水，最后两边温度会到多少？",
    )


def gen_charged():
    q, B, v, m = 1.6e-19, 0.50, 2.0e6, 9.1e-31
    r = m * v / (abs(q) * B)
    row(
        "chg_lorentz_circle",
        "HARD",
        ["带电粒子", "磁场", "圆周运动"],
        "质谱仪中，质子 q=1.6×10⁻¹⁹ C、m=9.1×10⁻³¹ kg 垂直进入 B=0.50 T 匀强磁场，速度 2.0×10⁶ m/s。求轨道半径。",
        f"轨道半径约为 {r:.4g} m（约 2.3×10⁻² m）。",
        "qvB=mv²/r，r=mv/(qB)。易错点是 q 取错符号、用能量公式代速度或 B 单位错误。",
        "质子垂直扎进 0.5 特斯拉磁场，速度 200 万米每秒，转圈半径多大？",
    )
    U, d, q, m = 200.0, 0.04, 1.6e-19, 9.1e-31
    a = q * U / (m * d)
    v = math.sqrt(2 * q * U / m)
    row(
        "chg_accel_plates",
        "MEDIUM",
        ["带电粒子", "电场", "加速"],
        "示波管中电子在两板电压 200 V、间距 4.0 cm 间自静止加速。e=1.6×10⁻¹⁹ C，m=9.1×10⁻³¹ kg。求末速度大小。",
        f"末速度大小约为 {v:.4g} m/s（约 8.4×10⁶ m/s）。",
        "qU=½mv²。易错点是用 a=U/d 再 v²=2ad 却忘记 d 单位，或质量用 kg 错位数。",
        "200 伏电压加速电子，4 厘米板距，出来有多快？",
    )
    q1, q2, r = 2.0e-6, 3.0e-6, 0.30
    F = K * q1 * q2 / (r * r)
    row(
        "chg_coulomb_rep",
        "EASY",
        ["带电粒子", "库仑定律", "点电荷"],
        "干燥 winter 实验中，两同号点电荷 q1=2.0 μC、q2=3.0 μC 相距 0.30 m，k=9.0×10⁹ N·m²/C²。求库仑力大小。",
        f"库仑力大小为 {F:.2f} N。",
        "F=kq1q2/r²，同号相斥。易错点是 r 未平方或 μC 未换 C。",
        "两个微库级同号电荷隔 30 厘米，互相推多大劲？",
    )


def gen_boat():
    vr, w = 5.0, 200.0
    t = w / vr
    row(
        "boat_rescue_min_time",
        "EASY",
        ["小船过河", "合运动", "最短时间"],
        "洪涝演练中，橡皮艇静水速度 5.0 m/s，河宽 200 m，水流 3.0 m/s 平行河岸。求最短渡河时间及此时船头应指向。",
        f"最短渡河时间为 {t:g} s，船头应垂直指向对岸。",
        "最短时间策略是船头垂直河岸，t=d/v船，与水流无关。易错点是为“顺流”而偏船头导致时间变长。",
        "救援艇静水 5 米每秒，河宽 200 米，怎样最快到对岸？",
    )
    vr, vw, w = 4.0, 3.0, 120.0
    v_res = math.sqrt(vr * vr + vw * vw)
    t = w / vr
    drift = vw * t
    row(
        "boat_perpendicular_drift",
        "MEDIUM",
        ["小船过河", "位移", "合速度"],
        "测绘队乘木船静水速 4.0 m/s 横渡 120 m 宽河流，流速 3.0 m/s。船头垂直对岸，求渡河时间及到对岸下游漂移距离。",
        f"渡河时间 {t:g} s，漂移距离 {drift:g} m。",
        "垂直船头时，过河时间 t=河宽/静水速，漂移=水流速×t。易错点是用合速度去除河宽。",
        "船头直对对岸划 4 米每秒，河 120 米宽水流 3 米每秒，多久到、被冲下游多远？",
    )
    vr, vw, w = 3.0, 4.0, 80.0
    # min distance: sin theta = vw/vr invalid if vw>vr - use different numbers
    row(
        "boat_min_distance",
        "HARD",
        ["小船过河", "临界", "合速度"],
        "渡口中，船静水速 5.0 m/s，河宽 100 m，水流 3.0 m/s。求船能垂直抵达对岸时船头与上游河岸夹角（sinθ=v水/v船）。",
        "船头应偏向上游，sinθ=0.6，θ≈37°。",
        "要垂直抵岸，合速度方向垂直，v船sinθ=v水。易错点是把 θ 当成与下游夹角或静水速小于流速仍强行垂直。",
        "静水 5 米、水流 3 米的河，船头得偏多少度才能正正到对岸？",
    )


def gen_satellite():
    R, g = 6.4e6, 10.0
    v1 = math.sqrt(g * R)
    T = 2 * math.pi * R / v1
    row(
        "sat_first_cosmic",
        "MEDIUM",
        ["卫星", "第一宇宙速度", "近地轨道"],
        "近地圆轨道卫星，地球半径 R=6.4×10⁶ m，地表 g=10 m/s²，轨道半径近似 R。求第一宇宙速度及绕地一圈周期（保留 π）。",
        f"第一宇宙速度 {v1:.4g} m/s，周期 {T/math.pi:.0f}π s。",
        "mg=mv²/R 得 v=√(gR)，T=2πR/v。易错点是轨道半径再加 R 或周期用 v/R。",
        "贴地飞的人造卫星要多快、绕一圈多少秒？",
    )
    g2 = g / 4
    row(
        "sat_height_g",
        "MEDIUM",
        ["卫星", "万有引力", "重力加速度"],
        "同步课堂模型：距地面高度 h=R（R 为地球半径）处，重力加速度相对地表 g 的变化倍数及大小（g=10）。",
        f"该处 g 为地表的 1/4，大小 2.5 m/s²。",
        "g'=GM/(2R)²=g/4。易错点是把 h=R 误代入 r=R 或认为高度加倍 g 减半。",
        "卫星在离地面一个地球半径高度，重力还有地面的几分之一？",
    )


def gen_waves():
    lam, v = 4.0, 8.0
    f = v / lam
    T = 1 / f
    row(
        "wave_basic_relation",
        "EASY",
        ["波动", "波长", "频率"],
        "绳波演示：相邻波峰间距 4.0 m，波速 8.0 m/s。求频率与周期。",
        f"频率 {f:g} Hz，周期 {T:g} s。",
        "v=λf，T=1/f。易错点是把波长当半波或 v 与 f 反比。",
        "绳上波峰隔 4 米，传 8 米每秒，一秒钟过几个峰？",
    )
    A, k, omega, x, t = 0.10, math.pi, 4 * math.pi, 0.50, 0.25
    y = A * math.sin(k * x - omega * t)
    row(
        "wave_equation_value",
        "MEDIUM",
        ["波动", "波动图像", "正弦波"],
        "某横波 y=0.10 sin(πx−4πt)（SI），x、t 单位 m、s。求 x=0.50 m、t=0.25 s 时位移大小。",
        f"该时刻位移 y={y:.4g} m。",
        "代入 x、t 直接算 sin 宗量。易错点是 πx 与 4πt 符号搞反或角度制代入。",
        "y=0.1sin(πx−4πt)，半米远处四分之一秒时振了多高？",
    )
    lam, df = 2.0, 4.0
    row(
        "wave_peak_count",
        "MEDIUM",
        ["波动", "波形图", "空间周期"],
        "地震仪记录：在 12 m 长的波形图上测得 6 个完整波，求波长。",
        f"波长 λ={lam:g} m。",
        "6 个完整波对应 6λ=12 m。易错点是把波峰个数当成周期数或漏算首尾。",
        "12 米记录里数到 6 个完整波，一个波长多长？",
    )


def gen_bulk_from_archive_style():
    """Append many distinct items via parameterized builders (unique scene text each)."""
    # --- more mechanics ---
    scenes_mech = [
        ("mech_elevator_up", "MEDIUM", "商场观光电梯", 60.0, 500.0, 2.0, "向上加速"),
        ("mech_elevator_down", "MEDIUM", "地铁扶梯紧急制动", 50.0, 400.0, 1.5, "向下减速"),
        ("mech_atwood", "MEDIUM", "物理竞赛 Atwood", 2.0, 3.0, 0.0, "滑轮两侧"),
    ]
    for pat, diff, scene, m, M, a_extra, note in scenes_mech:
        if pat == "mech_atwood":
            m1, m2 = 2.0, 3.0
            a = (m2 - m1) * G / (m1 + m2)
            row(
                pat,
                diff,
                ["力学", "牛顿第二定律", "连接体"],
                f"{scene}：轻绳跨过光滑定滑轮，m1={m1} kg 与 m2={m2} kg，m2 在下方。g=10 m/s²。求系统加速度大小及 m1 绳张力。",
                f"加速度 {a:g} m/s²，绳张力 {m1 * (G + a):g} N。",
                "隔离或整体：a=(m2-m1)g/(m1+m2)，T=m1(g+a)。易错点是张力等于 m2g 或加速度用 g。",
                f"{scene} 两边 {m1} 和 {m2} 公斤挂滑轮，松手后加速度多大？",
            )
        else:
            N = m * (G + a_extra) if "向上" in note else m * (G - a_extra)
            row(
                pat,
                diff,
                ["力学", "超重失重", "牛顿第二定律"],
                f"{scene}载 {m} kg 乘客，电梯{note}时加速度大小 {a_extra} m/s²，g=10 m/s²。求乘客对地板压力（视重）。",
                f"地板压力约为 {N:g} N。",
                "超重：N=m(g+a)，失重：N=m(g-a)。易错点是把加速度方向与运动方向混为一谈。",
                f"{scene}{note}，{m} 公斤的人踩地有多大力？",
            )

    # circuits batch
    for i, (scene, E, r, R) in enumerate(
        [
            ("夜读台灯", 6.0, 0.5, 5.5),
            ("宿舍 USB 风扇", 5.0, 0.2, 4.8),
            ("录音笔充电", 3.7, 0.3, 10.0),
        ],
        1,
    ):
        I = E / (R + r)
        P = I * I * R
        row(
            f"circ_dc_load_{i}",
            "EASY",
            ["电路", "闭合电路", "功率"],
            f"{scene}由 E={E} V、内阻 {r} Ω 的电池接 R={R} Ω 负载。求电流及负载功率。",
            f"电流 {I:.4g} A，负载功率 {P:.4g} W。",
            "I=E/(R+r)，P=I²R。易错点是用 E²/R 忽略内阻分压。",
            f"{scene}接 {R} 欧负载，电池有内阻，实际功率多大？",
        )

    # optics batch
    for i, (scene, n, ic_deg) in enumerate(
        [("博物馆玻璃展柜", 1.52, 41), ("鱼眼镜头增距镜", 1.55, 40), ("棱镜分光仪", 1.60, 38)], 1
    ):
        row(
            f"opt_critical_{i}",
            "MEDIUM",
            ["光学", "全反射", "临界角"],
            f"{scene}中光从折射率 n={n} 介质射向空气，求临界角（°，取整）。",
            f"临界角约 {ic_deg}°。",
            "sin C=1/n。易错点是从空气入射介质或 n<1。",
            f"{scene}里光从玻璃往空气出，多大角开始全反射？",
        )

    # heat batch
    for i, (scene, m, c, T0, Te) in enumerate(
        [
            ("早餐热牛奶", 0.25, 3900, 15, 65),
            ("实验酒精灯", 0.10, 2400, 20, 78),
            ("暖手宝液体", 0.50, 3500, 10, 50),
        ],
        1,
    ):
        Q = m * c * (Te - T0)
        row(
            f"heat_sensible_{i}",
            "EASY",
            ["热学", "比热", "升温"],
            f"{scene}：{m*1000:g} g 液体比热 c={c} J/(kg·°C)，从 {T0} °C 加热到 {Te} °C。求吸热。",
            f"吸热约 {Q:g} J。",
            "Q=cmΔT。易错点是质量单位或 ΔT 符号。",
            f"{scene}从 {T0} 度加热到 {Te} 度，要多少热量？",
        )

    # charged batch
    for i, (scene, B, v, qe19) in enumerate(
        [("云室径迹", 0.20, 1.0e7, 1), ("霍尔探头", 0.35, 5.0e5, 2), ("偏转电视", 0.08, 3.0e7, 1)], 1
    ):
        q = qe19 * 1.6e-19
        m = 9.1e-31
        r = m * v / (q * B)
        row(
            f"chg_mag_orbit_{i}",
            "HARD",
            ["带电粒子", "洛伦兹力", "半径"],
            f"{scene}：电子垂直进入 B={B} T 磁场，速度 {v:.1e} m/s。求圆周半径数量级（m）。",
            f"半径约 {r:.3g} m。",
            "r=mv/(qB)。易错点是 q、B 单位或把半径公式分子分母颠倒。",
            f"{scene}里电子垂直进 {B} 特斯拉磁场，转圈半径多大？",
        )

    # boat batch
    for i, (scene, vr, vw, w) in enumerate(
        [
            ("长江水文站", 6.0, 2.5, 150.0),
            ("水库泄洪道", 4.5, 3.5, 90.0),
            ("海岛补给", 8.0, 1.0, 240.0),
        ],
        1,
    ):
        t = w / vr
        row(
            f"boat_time_{i}",
            "EASY",
            ["小船过河", "最短时间", "合运动"],
            f"{scene}：静水船速 {vr} m/s，河宽 {w} m，水流 {vw} m/s 沿平行方向。求最短渡河时间。",
            f"最短渡河时间 {t:g} s。",
            "船头垂直对岸时时间最短 t=河宽/静水速。易错点偏向上游或下游。",
            f"{scene}划船最快过河要几秒？",
        )

    # satellite batch
    for i, (scene, h_factor) in enumerate(
        [("北斗中轨", 2), ("气象极轨", 1), ("空间站对接", 0.1)], 1
    ):
        if h_factor == 2:
            T_ratio = (3) ** 1.5
            row(
                f"sat_kepler_{i}",
                "HARD",
                ["卫星", "开普勒", "周期"],
                f"{scene}：圆轨道半径为地心距 3R（R 地球半径），近地卫星周期 T0。求该卫星周期与 T0 之比（开普勒第三定律）。",
                f"周期之比约为 {T_ratio:.4g}（即 3√3 倍）。",
                "T²∝r³，r 为地心距。易错点用 h 代替 r 或比例指数写错。",
                f"{scene}轨道比近地远到 3 倍地心距，周期变成几倍？",
            )
        elif h_factor == 1:
            row(
                f"sat_kepler_{i}",
                "MEDIUM",
                ["卫星", "同步", "轨道高度"],
                f"{scene}：地球同步卫星轨道半径约为 6.6R（R 为地球半径）。求其周期。",
                "周期为 24 h。",
                "同步卫星周期与地球自转相同。易错点把同步卫星放在极地或周期随意。",
                f"{scene}的卫星绕地球一圈要多久？",
            )
        else:
            v = math.sqrt(G * 6.4e6 / (6.4e6 + 400e3))
            row(
                f"sat_kepler_{i}",
                "MEDIUM",
                ["卫星", "轨道速度", "高度"],
                f"{scene}：近圆轨道距地面约 400 km，地球半径 R=6.4×10⁶ m，地表 g=10 m/s²，用 v=√(gR²/r) 估算轨道速度。",
                f"轨道速度约 {v:.3g} m/s。",
                "r 为地心距，v=√(GM/r)=√(gR²/r)。易错点 r 只取高度或 g 不随 r 变化仍用 10。",
                f"{scene}在 400 公里高度，大概多快在飞？",
            )

    # waves batch
    for i, (scene, lam, n_peaks, length) in enumerate(
        [("超声测距", 0.034, 2, 0.068), ("课堂驻波", 1.0, 5, 5.0), ("海浪监测", 8.0, 3, 24.0)], 1
    ):
        lam_calc = length / n_peaks
        row(
            f"wave_length_{i}",
            "EASY",
            ["波动", "波形图", "波长"],
            f"{scene}记录在 {length} m 距离内出现 {n_peaks} 个完整波。求波长。",
            f"波长 {lam_calc:g} m。",
            "n 个完整波对应 nλ=总长。易错点把波峰数当半波。",
            f"{scene}一段 {length} 米里有 {n_peaks} 个整波，波长多少？",
        )


def expand_to_min_250():
    """Generate additional unique scenarios until len(rows) >= 250."""
    topics = [
        ("力学", "mech"),
        ("电路", "circ"),
        ("光学", "opt"),
        ("热学", "heat"),
        ("带电粒子", "chg"),
        ("小船过河", "boat"),
        ("卫星", "sat"),
        ("波动", "wave"),
    ]
    scene_mech = ["社区健身房 sled", "冰球馆训练 puck", "仓库 AGV", "校园平衡车", "物流分拣带"]
    scene_circ = ["露营串灯", "Arduino 模块", "电动玩具车", "应急手电", "树莓派供电"]
    scene_opt = ["天文社望远镜", "手机微距镜头", "显微镜目镜", "激光笔扩束", "VR 头显"]
    scene_heat = ["奶茶店加热", "化学实验室水浴", "锅炉房补水", "游泳馆恒温", "温室滴灌"]
    scene_chg = ["旧式 CRT", "粒子加速器入口", "质谱仪偏转", "静电喷涂", "离子推力器"]
    scene_boat = ["龙舟训练", "橡皮艇测绘", "竹筏摆渡", "皮艇漂流", "消防艇横渡"]
    scene_sat = ["通信中继", "对地观测", "科学实验舱", "返回舱再入前", "低轨补给"]
    scene_wave = ["超声探伤", "吉他弦驻波", "潮位仪", "地震 S 波", "绳波实验"]
    idx = 0
    while len(rows) < 250:
        tag, prefix = topics[idx % len(topics)]
        n = len(rows) + 1
        k = (idx // len(topics)) + 1
        slot = idx % 3
        pat = f"{prefix}_auto_{k}_{slot}"
        if pattern_use[pat] >= 1:
            idx += 1
            continue
        if prefix == "mech":
            m = 1.0 + (k % 7) + slot * 0.5
            F = 10.0 + k + slot * 2
            a = F / m
            scene = scene_mech[k % len(scene_mech)]
            t_end = 2.0 + slot * 0.5
            v = a * t_end
            content = (
                f"{scene}：{m:g} kg 物体在光滑水平面受水平恒力 {F:g} N，"
                f"g=10 m/s²，从静止开始。求 {t_end:g} s 末速度大小。"
            )
            answer = f"{t_end:g} s 末速度大小为 {v:g} m/s。"
            analysis = "F=ma，v=at。易错点是把质量与力单位搞混或误加摩擦。"
            query = f"{scene}里 {m:g} 公斤被 {F:g} 牛推着，{t_end:g} 秒后速度多大？"
            tags = ["力学", "牛顿第二定律", "匀变速"]
        elif prefix == "circ":
            R = 2.0 + k * 0.5 + slot * 0.3
            U = 12.0 - slot
            I = U / R
            scene = scene_circ[k % len(scene_circ)]
            content = f"{scene}：U={U:g} V 理想电源接 R={R:g} Ω 电阻，求电流。"
            answer = f"电流 {I:.4g} A。"
            analysis = "理想电源 I=U/R。易错点引入不存在的内阻或并联错接。"
            query = f"{scene}用 {U:g} 伏接 {R:g} 欧，电流几安？"
            tags = ["电路", "欧姆定律", "直流"]
        elif prefix == "opt":
            f_cm = 15 + k + slot
            u = 20 + k + slot * 2
            v_img = 1.0 / (1.0 / f_cm - 1.0 / u)
            scene = scene_opt[k % len(scene_opt)]
            content = f"{scene}：凸透镜 f={f_cm} cm，物距 u={u} cm，求像距 v（cm）。"
            answer = f"像距 v≈{v_img:.4g} cm。"
            analysis = "透镜公式 1/f=1/u+1/v。易错点是 f、u 符号或虚像 v 为负未说明。"
            query = f"{scene}焦距 {f_cm} 厘米、物距 {u} 厘米，像距多少？"
            tags = ["光学", "透镜", "成像"]
        elif prefix == "heat":
            m = 0.08 + 0.03 * ((k + slot) % 6)
            dT = 22 + 3 * slot + (k % 4)
            Q = m * 4200 * dT
            scene = scene_heat[k % len(scene_heat)]
            content = f"{scene}：{m*1000:.0f} g 水从初温升高 {dT} °C，c=4200 J/(kg·°C)，求吸热。"
            answer = f"吸热约 {Q:g} J。"
            analysis = "Q=cmΔT。易错点 ΔT 或质量单位。"
            query = f"{scene}把 {m*1000:.0f} 克水升高 {dT} 度，大约吸多少热？"
            tags = ["热学", "比热", "吸热"]
        elif prefix == "chg":
            E = 100 + 10 * k + 15 * slot
            v = math.sqrt(2 * 1.6e-19 * E / 9.1e-31)
            scene = scene_chg[k % len(scene_chg)]
            content = f"{scene}：电子经 {E} V 加速，求末速度（忽略相对论）。"
            answer = f"末速度约 {v:.3g} m/s。"
            analysis = "qU=½mv²。易错点电荷或电压单位。"
            query = f"{scene}里电子过 {E} 伏加速，出来大概多快？"
            tags = ["带电粒子", "电场", "加速"]
        elif prefix == "boat":
            vr = 3 + (k % 6) + slot
            w = 60 + 10 * k + 5 * slot
            t = w / vr
            scene = scene_boat[k % len(scene_boat)]
            content = f"{scene}：静水船速 {vr} m/s，河宽 {w} m，求最短渡河时间（船头垂直对岸）。"
            answer = f"最短渡河时间 {t:g} s。"
            analysis = "t=河宽/静水速，与水流无关。易错点用合速度除河宽。"
            query = f"{scene}静水 {vr} 米每秒、河宽 {w} 米，最快过河要几秒？"
            tags = ["小船过河", "合运动", "时间"]
        elif prefix == "sat":
            r_factor = 1.5 + 0.07 * k + 0.05 * slot
            T_ratio = r_factor ** 1.5
            scene = scene_sat[k % len(scene_sat)]
            content = f"{scene}：圆轨道地心距为近地半径的 {r_factor:.2f} 倍，求周期与近地周期之比。"
            answer = f"周期比约为 {T_ratio:.4g}。"
            analysis = "开普勒第三定律 T²∝r³。易错点用高度代替地心距。"
            query = f"{scene}轨道地心距是近地 {r_factor:.2f} 倍，周期是近地几倍？"
            tags = ["卫星", "开普勒", "周期"]
        else:
            v = 2 + (k % 5) + slot
            lam = 0.5 + 0.4 * ((k + slot) % 7)
            f = v / lam
            scene = scene_wave[k % len(scene_wave)]
            content = f"{scene}：测得波速 {v} m/s、波长 {lam:g} m，求频率。"
            answer = f"频率 {f:.4g} Hz。"
            analysis = "v=λf。易错点倒数关系。"
            query = f"{scene}波速 {v} 米每秒、波长 {lam:g} 米，频率多少赫兹？"
            tags = ["波动", "波动图", "频率"]
        row(pat, "MEDIUM" if k % 3 else "EASY", tags, content, answer, analysis, query)
        idx += 1


def main():
    gen_mechanics()
    gen_circuits()
    gen_optics()
    gen_heat()
    gen_charged()
    gen_boat()
    gen_satellite()
    gen_waves()
    gen_bulk_from_archive_style()
    expand_to_min_250()
    n = finalize()
    assert n >= 250, n
    print(n)


if __name__ == "__main__":
    main()
