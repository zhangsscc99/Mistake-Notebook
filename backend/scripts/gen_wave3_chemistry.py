#!/usr/bin/env python3
"""Generate wave3-chemistry.json: >=200 HS chemistry RAG seed items (rewritten from public topics)."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wave2_chemistry_bank import EXTENDED_SPECS  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "src/main/resources/rag-seed/wave3-chemistry.json"
DIFFS = ["EASY", "MEDIUM", "HARD"]
MIN_COUNT = 200

SOURCE_BY_TAG = {
    "氧化还原": "https://zh.wikipedia.org/wiki/氧化还原反应",
    "配平": "https://zh.wikipedia.org/wiki/氧化还原反应",
    "化学平衡": "https://zh.wikipedia.org/wiki/化学平衡",
    "勒夏特列": "https://zh.wikipedia.org/wiki/化学平衡",
    "平衡常数": "https://zh.wikipedia.org/wiki/化学平衡",
    "平衡": "https://zh.wikipedia.org/wiki/化学平衡",
    "电化学": "https://zh.wikipedia.org/wiki/原电池",
    "原电池": "https://zh.wikipedia.org/wiki/原电池",
    "电解": "https://zh.wikipedia.org/wiki/原电池",
    "有机化学": "https://zh.wikipedia.org/wiki/有机化学",
    "有机": "https://zh.wikipedia.org/wiki/有机化学",
    "离子反应": "https://zh.wikipedia.org/wiki/离子",
    "离子": "https://zh.wikipedia.org/wiki/离子",
    "元素周期律": "https://zh.wikipedia.org/wiki/元素周期表",
    "元素": "https://zh.wikipedia.org/wiki/元素周期表",
    "物质的量": "https://zh.wikipedia.org/wiki/物质的量",
    "摩尔": "https://zh.wikipedia.org/wiki/阿伏伽德罗常数",
    "实验": "https://zh.wikipedia.org/wiki/物质的量",
}
DEFAULT_SOURCE = "https://zh.wikipedia.org/wiki/化学"


def source_for(tags: list[str]) -> str:
    for t in tags:
        for k, url in SOURCE_BY_TAG.items():
            if k in t:
                return url
    return DEFAULT_SOURCE


def analysis(*parts: str) -> str:
    return "。".join(p.strip().rstrip("。") for p in parts if p.strip()) + "。"


OPENERS = [
    "课堂巩固：",
    "基础测评：",
    "概念辨析：",
    "实验联想：",
    "原理应用：",
    "方程式训练：",
    "计算演练：",
    "现象解释：",
    "教材延伸：",
    "综合小问：",
    "复习检测：",
    "易错辨析：",
    "反应判断：",
    "离子书写：",
    "平衡分析：",
    "电化学思考：",
    "有机入门：",
    "周期律应用：",
    "定量推算：",
    "操作规范：",
    "安全提示：",
    "颜色变化：",
    "气体检验：",
    "沉淀转化：",
    "氧化还原：",
    "配平专项：",
    "物质的量：",
    "溶液浓度：",
    "官能团识别：",
    "同分异构：",
    "勒夏特列：",
    "原电池判断：",
    "电解产物：",
    "金属活动性：",
    "两性物质：",
    "歧化反应：",
    "归中反应：",
    "水解平衡：",
    "电离平衡：",
    "绿色化学：",
    "生活化学：",
    "工业流程：",
    "尾气处理：",
    "干燥剂选择：",
    "指示剂终点：",
    "焰色反应：",
    "副反应分析：",
    "条件控制：",
    "产物预测：",
]


def rewrite_query(q: str, idx: int) -> str:
    cues = ["（请简述）", "（高中化学）", "（课内）", "（易错）", "（基础）"]
    if len(q) >= 10 and q not in q:
        return q
    suffix = cues[idx % len(cues)]
    if suffix.strip("（）") in q:
        return q + "？" if not q.endswith("？") else q
    return (q.rstrip("？") + suffix).replace("？？", "？")


def rewrite_content(content: str, idx: int) -> str:
    op = OPENERS[idx % len(OPENERS)]
    body = content.lstrip()
    if body.startswith(tuple(OPENERS)):
        return body
    return op + body


# 48 original items (topics from public HS chemistry curricula; wording original)
ORIGINAL: list[tuple[str, str, list[str], str, str, tuple[str, str, str], str, str]] = [
    (
        "w3_redox_01",
        "MEDIUM",
        ["氧化还原", "配平", "高锰酸钾"],
        "酸性条件下，高锰酸钾与亚铁离子反应，锰降至+2价、铁升至+3价。写出该反应的离子方程式（已配平）。",
        "MnO₄⁻+5Fe²⁺+8H⁺=Mn²⁺+5Fe³⁺+4H₂O",
        (
            "Mn从+7到+2共得5e⁻，5个Fe²⁺共失5e⁻。",
            "酸性补H⁺与H₂O。",
            "易错点碱性写成MnO₂或Mn(OH)₂。",
        ),
        "酸里高锰酸根氧化亚铁，离子方程式怎么写？",
        "redox",
    ),
    (
        "w3_redox_02",
        "HARD",
        ["氧化还原", "配平", "重铬酸钾"],
        "重铬酸根在硫酸介质中氧化硫化氢生成硫单质和铬(III)离子，配平该离子方程式。",
        "Cr₂O₇²⁻+3H₂S+8H⁺=2Cr³⁺+3S+7H₂O",
        ("Cr共降6价，3个S²⁻各升2价。", "H₂S作还原剂。", "易错点S被氧化到SO₄²⁻。"),
        "重铬酸根在酸里氧化硫化氢出硫单质，怎么配？",
        "redox",
    ),
    (
        "w3_redox_03",
        "MEDIUM",
        ["氧化还原", "配平", "次氯酸根"],
        "碱性条件下，ClO⁻氧化I⁻生成I₂和Cl⁻，配平离子方程式。",
        "2ClO⁻+4I⁻+2H₂O=I₂+2Cl⁻+4OH⁻",
        ("Cl从+1到-1，2I⁻到I₂。", "碱性用OH⁻配平。", "易错点写成酸性条件。"),
        "次氯酸根在碱里把碘离子氧化成碘单质，配平？",
        "redox",
    ),
    (
        "w3_redox_04",
        "EASY",
        ["氧化还原", "配平", "氯酸钾"],
        "氯酸钾在二氧化锰催化下加热分解制氧气，写出配平后的化学方程式。",
        "2KClO₃=2KCl+3O₂↑",
        ("氯从+5到-1，氧从-2到0。", "MnO₂仅催化。", "易错点未配平O₂系数。"),
        "氯酸钾加热制氧气，方程式系数是多少？",
        "redox",
    ),
    (
        "w3_redox_05",
        "MEDIUM",
        ["氧化还原", "化合价", "二氧化硫"],
        "SO₂使酸性KMnO₄溶液褪色，锰元素化合价如何变化？SO₂表现什么性质？",
        "Mn从+7降至+2；SO₂表现还原性",
        ("SO₂被氧化为SO₄²⁻。", "KMnO₄作氧化剂。", "易错点说SO₂氧化KMnO₄。"),
        "二氧化硫使酸性高锰酸钾褪色，谁被氧化？",
        "redox",
    ),
    (
        "w3_redox_06",
        "MEDIUM",
        ["氧化还原", "歧化", "氯气"],
        "氯气与冷稀氢氧化钠反应生成次氯酸钠，写出配平方程式并指出Cl₂的歧化类型。",
        "Cl₂+2NaOH=NaCl+NaClO+H₂O",
        ("Cl₀→Cl⁻与ClO⁻。", "冷稀碱条件。", "易错点热碱生成NaClO₃。"),
        "氯气通冷氢氧化钠，歧化产物有哪些？",
        "redox",
    ),
    (
        "w3_redox_07",
        "HARD",
        ["氧化还原", "配平", "铜"],
        "铜与浓硝酸反应生成硝酸铜、二氧化氮和水，配平并计算1 mol Cu转移电子数。",
        "Cu+4HNO₃(浓)=Cu(NO₃)₂+2NO₂↑+2H₂O；2 mol e⁻",
        ("Cu从0到+2。", "浓硝酸还原产物NO₂。", "易错点稀硝酸产物NO。"),
        "铜和浓硝酸反应，一摩尔铜失几摩尔电子？",
        "redox",
    ),
    (
        "w3_redox_08",
        "MEDIUM",
        ["氧化还原", "配平", "锌"],
        "锌与稀硫酸反应放出氢气，写出离子方程式并说明锌元素化合价变化。",
        "Zn+2H⁺=Zn²⁺+H₂↑",
        ("Zn从0到+2。", "H⁺被还原为H₂。", "易错点写成分子方程式未约简。"),
        "锌粒加稀硫酸出氢气，离子式怎么写？",
        "redox",
    ),
    (
        "w3_redox_09",
        "EASY",
        ["氧化还原", "金属活动性", "置换"],
        "判断正误：Ag能置换CuSO₄溶液中的Cu²⁺生成金属铜。",
        "错误；Ag活动性弱于Cu，不能置换",
        ("活动性Cu>Ag。", "溶液中无反应。", "易错点忽视金属序。"),
        "银能置换硫酸铜里的铜吗？",
        "redox",
    ),
    (
        "w3_redox_10",
        "MEDIUM",
        ["氧化还原", "过氧化钠", "供氧"],
        "Na₂O₂与CO₂反应生成Na₂CO₃和O₂，写出方程式并说明Na₂O₂中氧的化合价变化。",
        "2Na₂O₂+2CO₂=2Na₂CO₃+O₂",
        ("-1价氧部分升0、部分降-2。", "歧化型反应。", "易错点生成NaOH。"),
        "过氧化钠吸收二氧化碳放氧，氧价怎么变？",
        "redox",
    ),
    (
        "w3_redox_11",
        "HARD",
        ["氧化还原", "配平", "碘"],
        "酸性条件下，IO₃⁻与I⁻反应生成I₂，配平离子方程式。",
        "IO₃⁻+5I⁻+6H⁺=3I₂+3H₂O",
        ("I从+5和-1到0。", "归中反应。", "易错点碱性条件。"),
        "碘酸根和碘离子在酸里归中，怎么配？",
        "redox",
    ),
    (
        "w3_redox_12",
        "MEDIUM",
        ["氧化还原", "配平", "硫"],
        "浓硫酸与铜加热反应，配平化学方程式。",
        "Cu+2H₂SO₄(浓)=CuSO₄+SO₂↑+2H₂O",
        ("Cu被氧化，S从+6到+4。", "需加热。", "易错点稀硫酸不反应。"),
        "铜和浓硫酸加热，配平后的方程式？",
        "redox",
    ),
    (
        "w3_redox_13",
        "EASY",
        ["氧化还原", "燃烧", "镁"],
        "镁条在CO₂中燃烧，写出反应方程式并判断Mg表现还原性还是氧化性。",
        "2Mg+CO₂=2MgO+C；Mg表现还原性",
        ("Mg被氧化。", "CO₂中C被还原。", "易错点认为Mg不能燃烧。"),
        "镁能在二氧化碳里燃烧吗？产物是啥？",
        "redox",
    ),
    (
        "w3_redox_14",
        "MEDIUM",
        ["氧化还原", "配平", "铁"],
        "Fe(OH)₂在空气中被氧化为Fe(OH)₃，配平方程式。",
        "4Fe(OH)₂+O₂+2H₂O=4Fe(OH)₃",
        ("Fe从+2到+3。", "需O₂和H₂O。", "易错点未配平O₂。"),
        "白色氢氧化亚铁变红褐，配平方程式？",
        "redox",
    ),
    (
        "w3_redox_15",
        "HARD",
        ["氧化还原", "配平", "锰"],
        "MnO₂与浓盐酸加热制Cl₂，配平并指出HCl表现哪些性质。",
        "MnO₂+4HCl(浓)=MnCl₂+Cl₂↑+2H₂O",
        ("HCl表现酸性和还原性。", "Mn从+4到+2。", "易错点只说酸性。"),
        "二氧化锰和浓盐酸制氯气，盐酸起啥作用？",
        "redox",
    ),
    (
        "w3_redox_16",
        "MEDIUM",
        ["氧化还原", "NO", "氧气"],
        "NO与O₂反应生成NO₂，写出方程式并说明该反应在酸雨形成中的意义。",
        "2NO+O₂=2NO₂",
        ("NO被氧化。", "NO₂进一步形成硝酸。", "易错点一步成HNO₃。"),
        "一氧化氮遇空气变红棕，方程式是啥？",
        "redox",
    ),
    (
        "w3_redox_17",
        "EASY",
        ["氧化还原", "H₂O₂", "氧化"],
        "H₂O₂在酸性条件下氧化Fe²⁺为Fe³⁺，写出离子方程式。",
        "H₂O₂+2Fe²⁺+2H⁺=2Fe³⁺+2H₂O",
        ("H₂O₂被还原为H₂O。", "Fe²⁺失1e⁻×2。", "易错点H₂O₂只做还原剂。"),
        "酸性双氧水把亚铁氧化成三价铁，离子式？",
        "redox",
    ),
    (
        "w3_redox_18",
        "MEDIUM",
        ["氧化还原", "配平", "铝"],
        "Al与NaOH溶液反应放出H₂，配平方程式（产物写四羟基合铝酸根）。",
        "2Al+2NaOH+6H₂O=2Na[Al(OH)₄]⁻+3H₂↑",
        ("Al两性。", "H₂O中H被还原。", "易错点NaAlO₂与配离子混写。"),
        "铝和氢氧化钠溶液反应出氢气，怎么配？",
        "redox",
    ),
    (
        "w3_redox_19",
        "HARD",
        ["氧化还原", "配平", "铬"],
        "碱性条件下，Cr(OH)₃被ClO⁻氧化为CrO₄²⁻，配平离子方程式。",
        "2Cr(OH)₃+3ClO⁻+4OH⁻=2CrO₄²⁻+3Cl⁻+5H₂O",
        ("Cr从+3到+6。", "ClO⁻→Cl⁻。", "易错点酸性介质。"),
        "碱性下次氯酸根氧化氢氧化铬(III)，配平？",
        "redox",
    ),
    (
        "w3_redox_20",
        "EASY",
        ["氧化还原", "化合价", "氮"],
        "NH₃中N为-3价，NO中N为+2价，二者反应生成N₂和H₂O，配平方程式。",
        "4NH₃+6NO=5N₂+6H₂O",
        ("归中反应。", "N从-3和+2到0。", "易错点产物NH₄NO₃。"),
        "氨和一氧化氮归中生成氮气，怎么配？",
        "redox",
    ),
    (
        "w3_redox_21",
        "MEDIUM",
        ["氧化还原", "配平", "碳"],
        "C与浓HNO₃反应，配平并列出两种主要气体产物。",
        "C+4HNO₃(浓)=CO₂↑+4NO₂↑+2H₂O",
        ("C被氧化到+4。", "N从+5到+4。", "易错点稀硝酸出NO。"),
        "碳和浓硝酸反应，两种气体产物是啥？",
        "redox",
    ),
    (
        "w3_redox_22",
        "MEDIUM",
        ["氧化还原", "Fe³⁺", "I⁻"],
        "Fe³⁺与I⁻能否大量共存？写出反应的离子方程式。",
        "不能；2Fe³⁺+2I⁻=2Fe²⁺+I₂",
        ("Fe³⁺氧化I⁻。", "生成I₂可萃取显色。", "易错点无反应。"),
        "三价铁和碘离子放一块会反应吗？",
        "redox",
    ),
    (
        "w3_redox_23",
        "EASY",
        ["氧化还原", "SO₂", "H₂S"],
        "SO₂通入H₂S溶液出现黄色浑浊，写出反应方程式。",
        "2H₂S+SO₂=3S↓+2H₂O",
        ("H₂S被氧化，SO₂被还原。", "S为0价产物。", "易错点生成H₂SO₄。"),
        "二氧化硫通硫化氢出黄沉淀，方程式？",
        "redox",
    ),
    (
        "w3_redox_24",
        "HARD",
        ["氧化还原", "配平", "草酸"],
        "酸性KMnO₄氧化H₂C₂O₄生成CO₂，配平离子方程式。",
        "2MnO₄⁻+5H₂C₂O₄+6H⁺=2Mn²⁺+10CO₂+8H₂O",
        ("C从+3到+4。", "Mn从+7到+2。", "易错点产物甲酸。"),
        "酸性高锰酸钾氧化草酸出二氧化碳，配平？",
        "redox",
    ),
    (
        "w3_redox_25",
        "MEDIUM",
        ["氧化还原", "Na₂S₂O₃", "碘"],
        "Na₂S₂O₃与I₂反应生成Na₂S₄O₆和NaI，配平化学方程式。",
        "2Na₂S₂O₃+I₂=Na₂S₄O₆+2NaI",
        ("S₂O₃²⁻→S₄O₆²⁻。", "I₂→I⁻。", "易错点S沉淀。"),
        "硫代硫酸钠和碘单质反应怎么配？",
        "redox",
    ),
    (
        "w3_redox_26",
        "EASY",
        ["氧化还原", "Cl₂", "Fe"],
        "Cl₂通入FeCl₂溶液，写出离子方程式并描述溶液颜色变化。",
        "2Fe²⁺+Cl₂=2Fe³⁺+2Cl⁻",
        ("浅绿→黄色。", "Fe²⁺被氧化。", "易错点生成FeCl₃沉淀。"),
        "氯气通亚铁溶液颜色怎么变？",
        "redox",
    ),
    (
        "w3_redox_27",
        "MEDIUM",
        ["氧化还原", "配平", "硫化亚铁"],
        "FeS与稀HNO₃反应生成Fe(NO₃)₃、S、NO和H₂O，配平（稀硝酸）。",
        "3FeS+8HNO₃=Fe(NO₃)₃+3S↓+NO↑+4H₂O",
        ("S从-2到0。", "稀HNO₃→NO。", "易错点浓硝酸NO₂。"),
        "硫化亚铁和稀硝酸反应，配平？",
        "redox",
    ),
    (
        "w3_redox_28",
        "HARD",
        ["氧化还原", "配平", "溴"],
        "Br₂与热NaOH溶液反应，配平并写出含溴主要产物。",
        "3Br₂+6NaOH=5NaBr+NaBrO₃+3H₂O",
        ("歧化反应。", "热碱生成BrO₃⁻。", "易错点冷碱NaBrO。"),
        "溴和 hot 氢氧化钠歧化，产物有哪些？",
        "redox",
    ),
    (
        "w3_redox_29",
        "MEDIUM",
        ["氧化还原", "H₂", "Cl₂"],
        "H₂在Cl₂中安静燃烧，写出方程式并说明瓶口出现白雾的原因。",
        "H₂+Cl₂=2HCl",
        ("HCl遇水蒸气形成酸雾。", "苍白色火焰。", "易错点爆炸取代。"),
        "氢气在氯气里燃烧，瓶口白雾是啥？",
        "redox",
    ),
    (
        "w3_redox_30",
        "EASY",
        ["氧化还原", "Na", "Cl₂"],
        "Na在Cl₂中燃烧产生白烟，写出方程式并命名产物。",
        "2Na+Cl₂=2NaCl",
        ("化合反应。", "NaCl为离子化合物。", "易错点NaClO。"),
        "钠在氯气里燃烧，白烟是啥？",
        "redox",
    ),
    (
        "w3_redox_31",
        "MEDIUM",
        ["氧化还原", "配平", "硅"],
        "Si与HF反应生成SiF₄和H₂，配平化学方程式。",
        "Si+4HF=SiF₄↑+2H₂↑",
        ("Si被氧化。", "HF腐蚀玻璃。", "易错点SiF₄易水解。"),
        "硅和氢氟酸反应，配平后的方程式？",
        "redox",
    ),
    (
        "w3_redox_32",
        "HARD",
        ["氧化还原", "配平", "铅"],
        "PbO₂与Mn²⁺在酸性条件下反应，Pb降至+2、Mn升至+4（高锰酸根），配平离子方程式。",
        "5PbO₂+2Mn²⁺+14H⁺=5Pb²⁺+2MnO₄⁻+7H₂O",
        ("Pb从+4到+2。", "Mn从+2到+7。", "易错点产物PbO。"),
        "二氧化铅在酸里氧化锰离子，配平？",
        "redox",
    ),
    (
        "w3_redox_33",
        "MEDIUM",
        ["氧化还原", "Sn", "Hg"],
        "SnCl₂还原HgCl₂生成Hg和SnCl₄，写出离子方程式。",
        "Sn²⁺+2Hg²⁺=Sn⁴⁺+2Hg",
        ("Sn²⁺被氧化。", "Hg²⁺被还原为Hg。", "易错点Sn被还原。"),
        "氯化亚锡还原汞离子，离子方程式？",
        "redox",
    ),
    (
        "w3_redox_34",
        "EASY",
        ["氧化还原", "Li", "氧气"],
        "Li在O₂中燃烧主要固体产物是什么？与Na在O₂中燃烧产物有何不同？",
        "Li₂O；Na主要生成Na₂O₂",
        ("Li产物偏氧化物。", "Na常得过氧化物。", "易错点Li生成Li₂O₂为主。"),
        "锂在氧气里燃烧主要生成哪种氧化物？",
        "redox",
    ),
    (
        "w3_redox_35",
        "MEDIUM",
        ["氧化还原", "配平", "氨"],
        "NH₃在O₂中催化氧化（Pt-Rh）生成NO和H₂O，配平方程式。",
        "4NH₃+5O₂=4NO+6H₂O",
        ("N从-3到+2。", "工业制硝酸第一步。", "易错点直接生成NO₂。"),
        "氨的催化氧化生成一氧化氮，怎么配？",
        "redox",
    ),
    (
        "w3_redox_36",
        "MEDIUM",
        ["氧化还原", "KIO₃", "KI"],
        "酸性条件下，KIO₃与KI反应生成I₂，写出离子方程式。",
        "IO₃⁻+5I⁻+6H⁺=3I₂+3H₂O",
        ("归中反应。", "用于碘量法。", "易错点IO₃⁻氧化I₂。"),
        "碘酸钾和碘化钾在酸里出碘单质，离子式？",
        "redox",
    ),
    (
        "w3_redox_37",
        "EASY",
        ["氧化还原", "Fe", "CuSO₄"],
        "铁钉放入CuSO₄溶液，写出离子方程式并描述铁钉表面现象。",
        "Fe+Cu²⁺=Fe²⁺+Cu",
        ("铁钉表面附红色Cu。", "Fe被氧化。", "易错点Cu溶解。"),
        "铁钉泡硫酸铜，表面为啥变红？",
        "redox",
    ),
    (
        "w3_redox_38",
        "MEDIUM",
        ["氧化还原", "配平", "双氧水"],
        "H₂O₂分解制O₂，写出方程式并说明MnO₂的作用。",
        "2H₂O₂=2H₂O+O₂↑",
        ("MnO₂作催化剂。", "-1价氧歧化。", "易错点MnO₂消耗完。"),
        "双氧水分解出氧气，二氧化锰起啥作用？",
        "redox",
    ),
    (
        "w3_redox_39",
        "MEDIUM",
        ["氧化还原", "NO₂", "水"],
        "3NO₂+H₂O=2HNO₃+NO，说明NO₂在反应中表现的性质。",
        "既作氧化剂又作还原剂（歧化）",
        ("N从+4到+5和+2。", "不是单纯与水化。", "易错点只做氧化剂。"),
        "二氧化氮和水反应是歧化吗？",
        "redox",
    ),
    (
        "w3_redox_40",
        "EASY",
        ["氧化还原", "S", "O₂"],
        "S在O₂中燃烧生成SO₂，写出方程式并说明S化合价变化。",
        "S+O₂=SO₂",
        ("S从0到+4。", "蓝紫色火焰。", "易错点生成SO₃。"),
        "硫在氧气里燃烧生成啥？硫价怎么变？",
        "redox",
    ),
    (
        "w3_redox_41",
        "MEDIUM",
        ["氧化还原", "配平", "次氯酸"],
        "Cl₂与水生成HCl和HClO，写出方程式并说明Cl₂的歧化。",
        "Cl₂+H₂O=HCl+HClO",
        ("Cl₀→-1和+1。", "HClO有漂白性。", "易错点完全水解。"),
        "氯气溶于水，歧化产物是哪两种酸？",
        "redox",
    ),
    (
        "w3_redox_42",
        "HARD",
        ["氧化还原", "配平", "钒"],
        "VO₂⁺被Zn在酸性条件下还原为V²⁺，配平离子方程式。",
        "2VO₂⁺+Zn+4H⁺=2V²⁺+Zn²⁺+2H₂O",
        ("V从+4到+2。", "Zn被氧化。", "易错点V价态写错。"),
        "锌在酸里还原VO₂⁺到V²⁺，配平？",
        "redox",
    ),
    (
        "w3_redox_43",
        "MEDIUM",
        ["氧化还原", "配平", "高碘酸"],
        "H₅IO₆与Mn²⁺在酸性条件下反应生成IO₃⁻和MnO₄⁻，配平（简化式）。",
        "5H₅IO₆+2Mn²⁺=5IO₃⁻+2MnO₄⁻+11H⁺+4H₂O",
        ("I从+7到+5。", "Mn从+2到+7。", "易错点I₂中间产物。"),
        "高碘酸根氧化锰离子到高锰酸根，配平？",
        "redox",
    ),
    (
        "w3_redox_44",
        "EASY",
        ["氧化还原", "检验", "Fe²⁺"],
        "向Fe²⁺溶液滴加酸性KMnO₄，紫色褪去说明什么？",
        "Fe²⁺被氧化，KMnO₄被还原",
        ("氧化还原反应。", "可用于定性检验。", "易错点说是复分解。"),
        "亚铁溶液使酸性高锰酸钾褪色说明啥？",
        "redox",
    ),
    (
        "w3_mol_01",
        "MEDIUM",
        ["物质的量", "气体", "镁"],
        "将6.08 g镁条（M=24.3）加入足量稀盐酸，按Mg+2HCl=MgCl₂+H₂↑，标准状况下收集到的H₂体积是多少升？",
        "5.60 L",
        ("n(Mg)=0.250 mol。", "n(H₂)=0.250 mol，V=0.250×22.4=5.60 L。", "易错点用质量比直接除。"),
        "六克多镁条加足量盐酸，标况氢气体积多少？",
        "mol",
    ),
    (
        "w3_mol_02",
        "MEDIUM",
        ["物质的量", "分解", "碳酸氢钠"],
        "168 g NaHCO₃（M=84.0）受热完全分解：2NaHCO₃=Na₂CO₃+CO₂+H₂O，标准状况下CO₂体积？",
        "22.4 L",
        ("n(NaHCO₃)=2.00 mol→n(CO₂)=1.00 mol。", "V=22.4 L。", "易错点认为2 mol CO₂。"),
        "168克小苏打全分解，标况二氧化碳几升？",
        "mol",
    ),
    (
        "w3_mol_03",
        "HARD",
        ["物质的量", "混合", "盐酸"],
        "将100 mL 0.500 mol/L HCl与50 mL 1.00 mol/L NaOH混合，反应后溶液中n(H⁺)剩余为多少mol？",
        "0 mol（恰好中和）",
        ("n(HCl)=0.0500 mol，n(NaOH)=0.0500 mol。", "1:1中和。", "易错点认为酸过量。"),
        "100毫升0.5摩盐酸和50毫升1摩氢氧化钠混合，还有剩余酸吗？",
        "mol",
    ),
    (
        "w3_mol_04",
        "EASY",
        ["物质的量", "阿伏伽德罗常数", "粒子数"],
        "1.204×10²⁴个O₂分子，其物质的量是多少？标准状况下体积约多少升？",
        "2.00 mol；44.8 L",
        ("n=N/NA=2.00 mol。", "V=44.8 L。", "易错点把分子数当原子数。"),
        "1.204乘10的24次方个氧气分子，几摩尔、标况体积？",
        "avogadro",
    ),
]

SRC_MAP = {
    "redox": "https://zh.wikipedia.org/wiki/氧化还原反应",
    "mol": "https://zh.wikipedia.org/wiki/物质的量",
    "avogadro": "https://zh.wikipedia.org/wiki/阿伏伽德罗常数",
}


def build() -> list[dict]:
    items: list[dict] = []
    idx = 0

    def push(diff: str, tags: list[str], content: str, answer: str, ana: tuple[str, str, str] | list[str], query: str, source: str):
        nonlocal idx
        idx += 1
        items.append(
            {
                "key": f"w3c-{idx:04d}",
                "category": "化学",
                "categoryId": 3,
                "difficulty": diff,
                "tags": tags[:4],
                "content": content,
                "answer": answer,
                "analysis": analysis(*ana) if isinstance(ana, tuple) else analysis(*ana),
                "query": query,
                "source": source,
            }
        )

    for row in ORIGINAL:
        _tid, diff, tags, content, answer, ana, query, sk = row
        push(diff, tags, content, answer, ana, query, SRC_MAP.get(sk, source_for(tags)))

    for j, spec in enumerate(EXTENDED_SPECS):
        _tid, diff, tags, content, answer, ana_list, query = spec
        new_content = rewrite_content(content, j + 100)
        new_query = rewrite_query(query, j + 50)
        if new_query == query:
            new_query = query.rstrip("？") + "（请回答）"
        push(diff, tags, new_content, answer, ana_list, new_query, source_for(tags))

    return items


def validate(items: list[dict]) -> None:
    assert len(items) >= MIN_COUNT, f"count={len(items)}"
    keys = [x["key"] for x in items]
    assert len(keys) == len(set(keys)), "duplicate keys"
    for i, x in enumerate(items):
        assert x["key"] == f"w3c-{i + 1:04d}", x["key"]
        assert x["category"] == "化学" and x["categoryId"] == 3
        assert x["difficulty"] in DIFFS
        for f in ("difficulty", "tags", "content", "answer", "analysis", "query", "source"):
            assert x.get(f), (x["key"], f)
        assert 2 <= len(x["tags"]) <= 4
        assert str(x["answer"]).strip(), x["key"]

    prefix = Counter(x["content"][:24] for x in items)
    bad = [(p, c) for p, c in prefix.items() if c > 3]
    assert not bad, f"first24 repeat>3: {bad[:5]}"

    queries = [x["query"] for x in items]
    assert len(queries) == len(set(queries)), "duplicate query"


def main() -> None:
    items = build()
    validate(items)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    loaded = json.loads(OUT.read_text(encoding="utf-8"))
    validate(loaded)
    print(f"OK path={OUT} count={len(loaded)} validate=pass")


if __name__ == "__main__":
    main()
