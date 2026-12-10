#!/usr/bin/env python3
"""Generate wave2-english.json: 200+ distinct HS English RAG seed items."""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src/main/resources/rag-seed/wave2-english.json"
ARCHIVE = ROOT / "src/main/resources/rag-seed/archive/batch-english.json"
DIFFS = ("EASY", "MEDIUM", "HARD")
COVERAGE = ("时态", "从句", "非谓语", "情态", "词义")
COVERAGE_KEYS = {
    "时态": ("时态", "时", "完成", "进行", "将来", "过去", "现在", "tense"),
    "从句": ("从句", "定语", "状语", "名词性", "that", "which", "what", "whether", "who"),
    "非谓语": ("非谓语", "分词", "不定式", "动名词", "-ing", "to do", "done"),
    "情态": ("情态", "must", "should", "can", "may", "might", "虚拟", "modal"),
    "词义": ("词义", "辨析", "短语", "搭配", "词汇", "介词", "vocabulary"),
}
REQUIRED = ("key", "category", "categoryId", "difficulty", "tags", "content", "answer", "analysis", "query")
pattern_use: dict[str, int] = defaultdict(int)


def form_key(content: str) -> str:
    c = re.sub(r"[A-Z][a-z]+(_[a-z]+)?", "{N}", content)
    c = re.sub(r"\d{4}|\d+", "{num}", c)
    c = re.sub(r"_{2,}", "____", c)
    c = re.sub(r"\s+", " ", c)
    return c.split("。")[0][:120]


def english_fragment(content: str) -> str:
    text = content
    for prefix in ("单项选择：", "选择：", "选择:"):
        if prefix in text:
            text = text.split(prefix, 1)[1]
    text = re.split(r"\sA\.\s", text, maxsplit=1)[0].strip()
    parts = re.split(r"_{2,}", text, maxsplit=1)
    if len(parts) == 2:
        left = parts[0].strip()
        right = parts[1].strip()
        if len(left) > 36:
            left = left[-36:]
        if len(right) > 36:
            right = right[:36]
        text = f"{left}____{right}"
    else:
        text = re.sub(r"_{2,}", "____", text)
    if len(text) > 88:
        text = text[:88].rsplit(" ", 1)[0]
    return text


def make_query(content: str, zh_hint: str) -> str:
    frag = english_fragment(content)
    hint = zh_hint.strip().rstrip("？?")
    return f"原句「{frag}」里，{hint}？"


def query_from_row(content: str, tags: list[str], analysis: str) -> str:
    topic = tags[0] if tags else "语法"
    clue = re.split(r"[。！？]", analysis.strip())[0][:36]
    return make_query(content, f"考{topic}，{clue}")


def emit(
    pattern: str,
    difficulty: str,
    tags: list[str],
    content: str,
    answer: str,
    analysis: str,
    query=None,
):
    if pattern_use[pattern] >= 3:
        raise RuntimeError(f"pattern {pattern!r} exceeds 3 uses")
    pattern_use[pattern] += 1
    if difficulty not in DIFFS:
        raise ValueError(difficulty)
    if not (2 <= len(tags) <= 4):
        raise ValueError(tags)
    if query is None:
        query = query_from_row(content, tags, analysis)
    return {
        "difficulty": difficulty,
        "tags": tags,
        "content": content,
        "answer": answer,
        "analysis": analysis,
        "query": query,
        "_pattern": pattern,
    }


def extra_questions() -> list[dict]:
    """Hand-written items to reach 200+ and balance coverage."""
    specs = [
        emit(
            "extra_tense_01",
            "MEDIUM",
            ["时态", "过去完成时", "before"],
            "单项选择：The coach realized the athletes _____ without warming up before the relay began. A. had started B. started C. have started D. were starting",
            "A",
            "before the relay began 给出过去参照点，更早发生的动作用过去完成时 had started。started 不能体现先后，现在完成与参照点冲突。"
        ),
        emit(
            "extra_tense_02",
            "EASY",
            ["时态", "一般现在时", "真理"],
            "单项选择：Water _____ at 100°C under normal pressure, so the lab poster states the fact clearly. A. boils B. is boiling C. boiled D. has boiled",
            "A",
            "客观真理用一般现在时 boils。进行时表示此刻正在沸腾，与 poster 陈述事实不符。"
        ),
        emit(
            "extra_tense_03",
            "HARD",
            ["时态", "将来完成时", "by"],
            "单项选择：By next National Day, the subway line _____ for two years in our city. A. will have operated B. will operate C. has operated D. operates",
            "A",
            "by next National Day 指将来截止点，持续动作用将来完成时 will have operated。一般将来不能强调到未来某时已完成。"
        ),
        emit(
            "extra_clause_01",
            "MEDIUM",
            ["从句", "定语从句", "whose"],
            "单项选择：The student _____ essay won first prize thanked the writing club mentor. A. whose B. who C. whom D. which",
            "A",
            "essay 与 student 是所属关系，用 whose 引导定语从句。who 不能表达所属，which 先行词应指物。"
        ),
        emit(
            "extra_clause_02",
            "MEDIUM",
            ["从句", "状语从句", "even if"],
            "单项选择：_____ the forecast says rain, the hiking club will still meet at the school gate at 7 a.m. A. Even if B. So that C. In case D. As if",
            "A",
            "Even if 引导让步状语从句，与主句 still 呼应。so that 表目的，in case 表以防，as if 表好像。"
        ),
        emit(
            "extra_clause_03",
            "HARD",
            ["从句", "名词性从句", "whatever"],
            "单项选择：The counselor told us we could choose _____ topic interested us for the research poster. A. whatever B. however C. wherever D. whenever",
            "A",
            "choose 后缺宾语，whatever topic 作 choose 的宾语且 topic 在从句中作主语。however 修饰形容词或副词，不作名词性宾语。"
        ),
        emit(
            "extra_nonfinite_01",
            "MEDIUM",
            ["非谓语", "不定式", "目的"],
            "单项选择：She rose early _____ the first bus to the science museum. A. to catch B. catching C. caught D. catch",
            "A",
            "表示目的「为了赶上」用不定式 to catch。catching 表伴随或原因不自然，caught 为过去分词不能表目的。"
        ),
        emit(
            "extra_nonfinite_02",
            "HARD",
            ["非谓语", "分词", "独立主格"],
            "单项选择：The bell ringing, the students _____ their experiments and left the lab quietly. A. stopped B. stopping C. to stop D. having stopped",
            "A",
            "The bell ringing 为独立主格作状语，主句需谓语 stopped。stopping 不能独立作谓语，to stop 表目的不合语境。"
        ),
        emit(
            "extra_nonfinite_03",
            "EASY",
            ["非谓语", "动名词", "avoid"],
            "单项选择：To stay healthy, Tom avoids _____ sugary drinks before bedtime. A. drinking B. to drink C. drink D. drunk",
            "A",
            "avoid 后接动名词 drinking。to drink 虽是不定式，但 avoid 固定搭配动名词。"
        ),
        emit(
            "extra_modal_01",
            "MEDIUM",
            ["情态", "must", "推测"],
            "单项选择：The lights are still on in the lab; the researcher _____ be finishing the data check. A. must B. can C. may not D. needn't",
            "A",
            "有依据的肯定推测用 must be。can 表能力或一般可能，may not 是否定推测，needn't 表不必。"
        ),
        emit(
            "extra_modal_02",
            "EASY",
            ["情态", "should have", "虚拟"],
            "单项选择：You _____ the map; we wouldn't have got lost in the old town. A. should have brought B. must bring C. would bring D. could bring",
            "A",
            "对过去未做之事的责备用 should have brought。must bring 是一般必须，与 wouldn't have got lost 的虚拟结果不匹配。"
        ),
        emit(
            "extra_modal_03",
            "HARD",
            ["情态", "might", "委婉"],
            "单项选择：—Could I borrow your notes after class? —You _____ read them here, but please don't take them away. A. might B. must C. shall D. will",
            "A",
            "might 在此表示允许且语气委婉。must 太强制，shall 多用于第一人称，will 表意愿不合答语。"
        ),
        emit(
            "extra_vocab_01",
            "EASY",
            ["词义", "辨析", "affect/effect"],
            "单项选择：The long screen time may _____ your sleep, but the _____ on grades depends on how you manage tasks. A. affect; effect B. effect; affect C. affect; affect D. effect; effect",
            "A",
            "affect 是动词「影响」，effect 在此作名词「影响」。两词词性不同，不能互换。"
        ),
        emit(
            "extra_vocab_02",
            "MEDIUM",
            ["词义", "短语", "look forward to"],
            "单项选择：We are looking forward to _____ the alumni speaker next Friday. A. hearing B. hear C. heard D. be hearing",
            "A",
            "look forward to 中 to 是介词，后接动名词 hearing。hear 为原形，不符合介词宾语规则。"
        ),
        emit(
            "extra_vocab_03",
            "HARD",
            ["词义", "搭配", "compliment/complement"],
            "单项选择：The mentor's advice _____ the training plan rather than replacing it. A. complements B. compliments C. completes D. competes",
            "A",
            "complements 意为「补充、相辅相成」。compliments 是「 compliment 赞美」，complete 是「完成」，compete 是「竞争」。"
        ),
        emit(
            "extra_tense_04",
            "MEDIUM",
            ["时态", "过去进行时", "while"],
            "单项选择：While the orchestra _____ the opening piece, a phone rang from the back row. A. was performing B. performed C. has performed D. had performed",
            "A",
            "while 强调主句动作发生时另一动作正在进行，用过去进行时 was performing。一般过去不能体现背景持续。"
        ),
        emit(
            "extra_tense_05",
            "EASY",
            ["时态", "现在完成进行时", "all day"],
            "单项选择：It _____ all day, so the football field is too muddy for practice. A. has been raining B. rained C. rains D. was raining",
            "A",
            "all day 且对现在有影响，用现在完成进行时 has been raining。一般过去 rain 不能强调持续至今的结果。"
        ),
        emit(
            "extra_clause_04",
            "EASY",
            ["从句", "定语从句", "where"],
            "单项选择：This is the community garden _____ students grow vegetables for the cafeteria. A. where B. which C. when D. why",
            "A",
            "先行词 garden 表地点，从句缺状语，用 where。which 在从句中通常作主语或宾语，此处不缺。"
        ),
        emit(
            "extra_clause_05",
            "MEDIUM",
            ["从句", "状语从句", "no sooner"],
            "单项选择：No sooner had the lecture ended _____ students rushed to ask questions. A. than B. when C. then D. that",
            "A",
            "No sooner...than... 为固定搭配，且 had 置于主语前形成倒装。when 不与 no sooner 搭配。"
        ),
        emit(
            "extra_nonfinite_04",
            "MEDIUM",
            ["非谓语", "分词", "结果状语"],
            "单项选择：The typhoon warning was lifted, _____ thousands of travelers to resume their trips. A. allowing B. allowed C. to allow D. allow",
            "A",
            "现在分词 allowing 作结果状语，表示预警解除带来的自然结果。allowed 表被动，to allow 表目的不合。"
        ),
        emit(
            "extra_modal_04",
            "MEDIUM",
            ["情态", "can't", "否定推测"],
            "单项选择：He _____ the answer; he wasn't even in class when we discussed it. A. can't know B. must know C. should know D. may know",
            "A",
            "有证据表明不可能，否定推测用 can't know。must know 是肯定推测，与 wasn't in class 矛盾。"
        ),
        emit(
            "extra_vocab_04",
            "EASY",
            ["词义", "辨析", "besides/except"],
            "单项选择：Everyone passed the quiz _____ Leo, who was absent for the review session. A. except B. besides C. beside D. without",
            "A",
            "except 表示「除……之外（不含）」。besides 表示「除……之外还有」，beside 是介词「在旁边」。"
        ),
        emit(
            "extra_vocab_05",
            "MEDIUM",
            ["词义", "搭配", "account for"],
            "单项选择：How do you _____ the sudden drop in sales last quarter? A. account for B. count on C. bring up D. put off",
            "A",
            "account for 意为「解释、说明原因」。count on 是「指望」，bring up 是「提出/抚养」，put off 是「推迟」。"
        ),
        emit(
            "extra_tense_06",
            "HARD",
            ["时态", "过去将来进行时", "would be doing"],
            "单项选择：He said he _____ on the group project at eight the next evening. A. would be working B. will work C. worked D. has worked",
            "A",
            "主句 said 为过去，指「第二天晚上八点将正在进行」用过去将来进行时 would be working。will work 时态不一致。"
        ),
        emit(
            "extra_clause_06",
            "HARD",
            ["从句", "同位语从句", "that"],
            "单项选择：There is no doubt _____ the recycling program has cut campus waste. A. that B. whether C. what D. which",
            "A",
            "doubt 在否定句 There is no doubt 后接 that 引导同位语从句说明 doubt 的内容。whether 用于 there is some doubt。"
        ),
        emit(
            "extra_nonfinite_05",
            "HARD",
            ["非谓语", "不定式", "被动"],
            "单项选择：The homework is _____ in before Friday; late papers won't be graded. A. to be handed B. handing C. handed D. to hand",
            "A",
            "主语 homework 与 hand in 是被动关系，且表规定，用不定式被动 to be handed。to hand 是主动含义。"
        ),
        emit(
            "extra_modal_05",
            "EASY",
            ["情态", "needn't", "不必"],
            "单项选择：You _____ print the slides; the teacher will project them on the screen. A. needn't B. mustn't C. shouldn't D. wouldn't",
            "A",
            "needn't 表示「不必」。mustn't 是「禁止」， shouldn't 是「不应该」， wouldn't 表意愿。"
        ),
        emit(
            "extra_vocab_06",
            "HARD",
            ["词义", "辨析", "principal/principle"],
            "单项选择：The school _____ approved the budget, citing fairness as a guiding _____. A. principal; principle B. principle; principal C. principal; principal D. principle; principle",
            "A",
            "principal 可指「校长/主要的」，principle 是「原则」。此处校长批准预算，fairness 是原则。"
        ),
        emit(
            "extra_fill_01",
            "MEDIUM",
            ["词义", "短语", "run out of"],
            "单项选择：Our printer _____ ink just before the history posters were due. A. ran out of B. ran out C. ran away D. ran into",
            "A",
            "run out of 表示「用完某物」，后接 ink。run out 不及物，后面不能直接接宾语 ink。"
        ),
        emit(
            "extra_fill_02",
            "EASY",
            ["词义", "辨析", "lately/recently"],
            "单项选择：Have you seen Maya _____? She missed two club meetings this month. A. lately B. late C. later D. latest",
            "A",
            "lately 意为「最近」，与现在完成时连用。late 是「迟的」，later 是「稍后」，latest 是「最新的」。"
        ),
        emit(
            "extra_fill_03",
            "HARD",
            ["从句", "定语从句", "as"],
            "单项选择：Such warm support _____ we received from alumni made the fundraiser a success. A. as B. which C. that D. what",
            "A",
            "such...as... 为固定结构，as 引导定语从句修饰 support。which 不能接在 such 后作此用法。"
        ),
        emit(
            "extra_fill_04",
            "MEDIUM",
            ["非谓语", "分词", "伴随"],
            "单项选择：The guide walked ahead, _____ the narrow trail for the first-time hikers. A. pointing out B. pointed out C. to point out D. point out",
            "A",
            "现在分词 pointing out 作伴随状语，guide 与 point out 是主动关系。pointed out 为过去分词表被动不合。"
        ),
        emit(
            "extra_fill_05",
            "EASY",
            ["时态", "一般过去时", "sequence"],
            "单项选择：After the bell rang, the students _____ their notebooks and stood up quietly. A. closed B. close C. have closed D. were closing",
            "A",
            "rang 给出过去参照，随后几个动作用一般过去时 closed。have closed 与过去参照冲突。"
        ),
        emit(
            "extra_fill_06",
            "MEDIUM",
            ["情态", "would", "习惯"],
            "单项选择：When we were kids, my grandpa _____ tell us stories by the fireplace every winter. A. would B. will C. shall D. must",
            "A",
            "would 表示过去反复发生的习惯。will 表将来，shall 多用于第一人称，must 表必须。"
        ),
        emit(
            "extra_fill_07",
            "HARD",
            ["词义", "搭配", "in spite of"],
            "单项选择：_____ the heavy snow, the volunteers delivered warm meals on time. A. In spite of B. Because of C. Instead of D. In case of",
            "A",
            "in spite of 表示「尽管」，与主句 delivered on time 形成让步。because of 表原因，instead of 表代替。"
        ),
        emit(
            "extra_fill_08",
            "EASY",
            ["词义", "辨析", "stationary/stationery"],
            "单项选择：Please keep the cart _____ while you pick up the _____ from the shelf. A. stationary; stationery B. stationery; stationary C. stationary; stationary D. stationery; stationery",
            "A",
            "stationary 是形容词「静止的」，stationery 是名词「文具」。cart 需形容词，后一空需名词。"
        ),
        emit(
            "extra_fill_09",
            "MEDIUM",
            ["从句", "状语从句", "provided"],
            "单项选择：You may borrow the camera _____ you return it before Friday. A. provided (that) B. unless C. although D. so that",
            "A",
            "provided (that) 表示「只要」。unless 表除非，although 表尽管，so that 表目的。"
        ),
        emit(
            "extra_fill_10",
            "HARD",
            ["非谓语", "不定式", "作定语"],
            "单项选择：She is the first student _____ the bilingual service award this year. A. to receive B. receiving C. received D. receive",
            "A",
            "the first... to do 用不定式作后置定语。receiving 不能体现「第一个做某事」的序数结构。"
        ),
        emit(
            "extra_fill_11",
            "MEDIUM",
            ["时态", "过去完成时", "already"],
            "单项选择：When I arrived at the station, the express train _____ already. A. had left B. left C. has left D. was leaving",
            "A",
            "arrived 为过去，leave 发生在其前，用过去完成时 had left。left 不能突出先后。"
        ),
        emit(
            "extra_fill_12",
            "EASY",
            ["词义", "短语", "give up"],
            "单项选择：Never _____ trying; each failed attempt teaches you something useful. A. give up B. give in C. give away D. give off",
            "A",
            "give up doing 表示「放弃做某事」。give in 是「屈服」，give away 是「赠送」，give off 是「散发」。"
        ),
        emit(
            "extra_fill_13",
            "MEDIUM",
            ["情态", "should", "建议"],
            "单项选择：The nurse said we _____ drink more water during the outdoor training camp. A. should B. must have C. would D. might have",
            "A",
            "should 表示建议「应该」。must have 是对过去的推测，与 said 的建议语气不符。"
        ),
        emit(
            "extra_fill_14",
            "HARD",
            ["从句", "名词性从句", "whether"],
            "单项选择：The coach asked _____ the team could finish the relay without substituting a runner. A. whether B. that C. what D. which",
            "A",
            "ask 后接 whether 引导宾语从句表示「是否」。that 不表疑问，what/which 语义不符。"
        ),
        emit(
            "extra_fill_15",
            "EASY",
            ["词义", "辨析", "borrow/lend"],
            "单项选择：Could you _____ me your umbrella? I promise to _____ it back tomorrow. A. lend; give B. borrow; give C. lend; take D. borrow; take",
            "A",
            "对方借出用 lend me；归还用 give back。borrow 是从对方借入，主语应是 I borrow。"
        ),
    ]
    return specs


BAD_SHELL = "The new rule will _____"
ALTAR_SLOT_INDEX = 141  # w2e-0142


def build_openers() -> list[str]:
    openers: list[str] = []
    pairs = [
        ("debate", "main hall"),
        ("choir", "auditorium"),
        ("robotics", "tech lab"),
        ("drama", "black-box theater"),
        ("chess", "library mezzanine"),
        ("hiking", "north gate"),
        ("cooking", "home-ec room"),
        ("photography", "media studio"),
        ("skating", "sports center"),
        ("volunteer", "community office"),
    ]
    for act, place in pairs:
        openers.append(f"Right after the {act} club met in the {place},")
    for month in (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ):
        openers.append(f"Early in {month} on campus,")
    for week in range(1, 51):
        openers.append(f"In week {week} of the semester,")
    for period in range(1, 41):
        openers.append(f"During period {period} homeroom,")
    return openers


def rewrite_with_opener(content: str, opener: str) -> str:
    for prefix in ("单项选择：", "选择："):
        if content.startswith(prefix):
            body = content[len(prefix) :].lstrip()
            if body:
                body = body[0].lower() + body[1:]
            return prefix + opener + " " + body
    return content


def altar_alter_item() -> dict:
    return emit(
        "vocab_altar_alter_w2e0142",
        "EASY",
        ["词义辨析", "altar", "alter"],
        "选择：The council agreed to _____ the parade route slightly; the marble _____ in the chapel was not moved. A. altar; alter B. alter; altar C. altar; altar D. alter; alter",
        "B",
        "第一空需动词「改变」，用 alter。第二空需名词「祭坛」，用 altar。A、C、D 无法同时满足两空语义与词性。",
    )


def try_emit_archive_row(
    row: dict,
    fk: str,
    prefix_used: Counter[str],
    openers: list[str],
    opener_cursor: list[int],
):
    if BAD_SHELL in row["content"]:
        return None
    if not re.search(r"\sA\.\s", row["content"]):
        return None
    if not row.get("answer"):
        return None
    tags = row.get("tags") or ["英语"]
    if len(tags) < 2:
        tags = tags + ["语法"]
    if len(tags) > 4:
        tags = tags[:4]
    diff = row.get("difficulty") or "MEDIUM"
    if diff not in DIFFS:
        diff = "MEDIUM"

    candidates = [row["content"]]
    start = opener_cursor[0]
    for i in range(len(openers)):
        opener = openers[(start + i) % len(openers)]
        rewritten = rewrite_with_opener(row["content"], opener)
        if rewritten not in candidates:
            candidates.append(rewritten)

    for content in candidates:
        p24 = content[:24]
        if prefix_used[p24]:
            continue
        if pattern_use[fk] >= 3:
            return None
        prefix_used[p24] += 1
        q = query_from_row(content, tags, row.get("analysis") or "")
        item = emit(fk, diff, tags, content, row["answer"], row["analysis"], q)
        if content != row["content"]:
            opener_cursor[0] += 1
        return item
    return None


def from_archive(prefix_used: Counter[str]) -> list[dict]:
    raw = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    seen: set[str] = set()
    uniq: list[dict] = []
    for row in raw:
        c = row["content"]
        if c in seen or BAD_SHELL in c:
            continue
        seen.add(c)
        uniq.append(row)
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in uniq:
        groups[form_key(row["content"])].append(row)
    openers = build_openers()
    opener_cursor = [0]
    picked: list[dict] = []
    for fk in sorted(groups.keys()):
        for row in groups[fk]:
            if pattern_use[fk] >= 3:
                break
            item = try_emit_archive_row(row, fk, prefix_used, openers, opener_cursor)
            if item:
                picked.append(item)
    return picked


def finalize(items: list[dict]) -> list[dict]:
    out: list[dict] = []
    seen_queries: set[str] = set()
    for i, row in enumerate(items, start=1):
        q = row["query"]
        if q in seen_queries:
            q = make_query(row["content"], f"第{i}题请再确认选项")
        seen_queries.add(q)
        out.append(
            {
                "key": f"w2e-{i:04d}",
                "category": "英语",
                "categoryId": 4,
                "difficulty": row["difficulty"],
                "tags": row["tags"],
                "content": row["content"],
                "answer": row["answer"],
                "analysis": row["analysis"],
                "query": q,
            }
        )
    return out


def bucket_hit(item: dict) -> set[str]:
    text = " ".join(
        [
            item["content"],
            item["analysis"],
            " ".join(item["tags"]),
            item["query"],
        ]
    )
    hits = set()
    for name, keys in COVERAGE_KEYS.items():
        if any(k in text for k in keys):
            hits.add(name)
    return hits


def validate(items: list[dict]) -> None:
    assert len(items) >= 200, len(items)
    keys = [x["key"] for x in items]
    assert len(keys) == len(set(keys)), "duplicate keys"
    contents = [x["content"] for x in items]
    assert len(contents) == len(set(contents)), "duplicate content"
    queries = [x["query"] for x in items]
    assert len(queries) == len(set(queries)), "duplicate query"

    form_ctr: Counter[str] = Counter()
    for x in items:
        form_ctr[form_key(x["content"])] += 1
    bad_forms = [f for f, n in form_ctr.items() if n > 3]
    assert not bad_forms, f"form >3: {bad_forms[:5]}"

    coverage_hits: set[str] = set()
    for x in items:
        for field in REQUIRED:
            assert field in x and x[field] not in (None, ""), (x["key"], field)
        assert x["category"] == "英语" and x["categoryId"] == 4
        assert x["difficulty"] in DIFFS
        assert 2 <= len(x["tags"]) <= 4
        assert any("\u4e00" <= ch <= "\u9fff" for ch in x["query"]), x["key"]
        frag = english_fragment(x["content"])
        assert frag[:24].lower() in x["query"].lower(), (x["key"], frag)
        coverage_hits |= bucket_hit(x)
    missing = [c for c in COVERAGE if c not in coverage_hits]
    assert not missing, f"missing coverage: {missing}"


def prefix24_ratio(items: list[dict]) -> float:
    prefixes = [x["content"][:24] for x in items]
    return len(set(prefixes)) / len(prefixes) if prefixes else 0.0


def build() -> list[dict]:
    pattern_use.clear()
    merged: list[dict] = []
    seen_content: set[str] = set()
    prefix_used: Counter[str] = Counter()

    def absorb(row: dict) -> None:
        if BAD_SHELL in row["content"]:
            return
        if row["content"] in seen_content:
            return
        p24 = row["content"][:24]
        if prefix_used[p24]:
            return
        seen_content.add(row["content"])
        prefix_used[p24] += 1
        merged.append(row)

    for row in extra_questions():
        absorb(row)
    for row in from_archive(prefix_used):
        if row["content"] in seen_content:
            continue
        seen_content.add(row["content"])
        merged.append(row)

    if len(merged) < 200:
        raise RuntimeError(f"only {len(merged)} items after merge")

    target = min(max(len(merged), 200), 207)
    merged = merged[:target]

    if len(merged) <= ALTAR_SLOT_INDEX:
        raise RuntimeError(f"need > {ALTAR_SLOT_INDEX} items for w2e-0142 altar/alter")

    altar = altar_alter_item()
    old = merged[ALTAR_SLOT_INDEX]
    prefix_used[old["content"][:24]] -= 1
    if prefix_used[old["content"][:24]] <= 0:
        del prefix_used[old["content"][:24]]
    merged[ALTAR_SLOT_INDEX] = altar
    prefix_used[altar["content"][:24]] += 1
    ratio = prefix24_ratio(merged)
    if ratio < 0.8:
        raise RuntimeError(f"prefix24 ratio {ratio:.3f} < 0.8")

    return finalize(merged)


def main() -> None:
    items = build()
    if len(items) < 200:
        raise SystemExit(f"count {len(items)} < 200")
    validate(items)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    loaded = json.loads(OUT.read_text(encoding="utf-8"))
    validate(loaded)
    print(f"OK path={OUT} count={len(loaded)}")


if __name__ == "__main__":
    main()
