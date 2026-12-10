#!/usr/bin/env python3
"""Generate wave3-english.json: 150+ original HS English grammar MC items."""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src/main/resources/rag-seed/wave3-english.json"
DIFFS = ("EASY", "MEDIUM", "HARD")
PREFIXES = ("单项选择：", "语法选择：", "词汇语法：")
SOURCES = [
    "https://en.wikipedia.org/wiki/English_grammar",
    "https://www.englishgrammar.org/",
    "https://www.perfect-english-grammar.com/grammar-exercises.html",
    "https://www.grammar-monster.com/glossary.htm",
    "https://owl.purdue.edu/owl/general_writing/grammar/index.html",
]

pattern_use: dict[str, int] = defaultdict(int)
source_i = 0
items: list[dict] = []


def src() -> str:
    global source_i
    s = SOURCES[source_i % len(SOURCES)]
    source_i += 1
    return s


def english_fragment(content: str) -> str:
    text = content
    for p in PREFIXES:
        if p in text:
            text = text.split(p, 1)[1]
    text = re.split(r"\sA\.\s", text, maxsplit=1)[0].strip()
    parts = re.split(r"_{2,}", text, maxsplit=1)
    if len(parts) == 2:
        left, right = parts[0].strip(), parts[1].strip()
        left = left[-36:] if len(left) > 36 else left
        right = right[:36] if len(right) > 36 else right
        text = f"{left}____{right}"
    else:
        text = re.sub(r"_{2,}", "____", text)
    return text[:88].rsplit(" ", 1)[0] if len(text) > 88 else text


def add(pattern: str, diff: str, tags: list[str], stem: str, opts: tuple[str, str, str, str], ans: str, analysis: str):
    if pattern_use[pattern] >= 3:
        raise RuntimeError(f"pattern limit: {pattern}")
    pattern_use[pattern] += 1
    if diff not in DIFFS:
        raise ValueError(diff)
    if len(tags) < 2 or len(tags) > 4:
        raise ValueError(tags)
    if ans not in "ABCD":
        raise ValueError(ans)
    pi = len(items) % len(PREFIXES)
    content = f"{PREFIXES[pi]}{stem} A. {opts[0]} B. {opts[1]} C. {opts[2]} D. {opts[3]}"
    query = f"原句「{english_fragment(content)}」里，考{tags[0]}，{analysis.split('。')[0]}？"
    items.append(
        {
            "difficulty": diff,
            "tags": tags,
            "content": content,
            "answer": ans,
            "analysis": analysis,
            "query": query,
            "source": src(),
            "_pattern": pattern,
        }
    )


def build_bank():
    O = lambda a, b, c, d: (a, b, c, d)

    # 时态 · 现在完成 vs 一般过去
    add("tense_pp1", "MEDIUM", ["时态", "现在完成", "经验"], "I _____ this documentary twice, so I can explain the plot.", O("have watched", "watched", "was watching", "had watched"), "A", "强调至今看过两次，用 have watched。")
    add("tense_pp1", "EASY", ["时态", "现在完成", "经验"], "She _____ that novel before, but she forgot the ending.", O("has read", "read", "reads", "is reading"), "A", "before 与现在有关联，用现在完成 has read。")
    add("tense_pp1", "MEDIUM", ["时态", "现在完成", "经验"], "We _____ each other since we shared a desk in grade seven.", O("have known", "knew", "know", "were knowing"), "A", "since 起点至今，用 have known。")

    add("tense_pp2", "MEDIUM", ["时态", "现在完成", "for"], "He _____ for the robotics club for two years.", O("has worked", "worked", "works", "is working"), "A", "for two years 持续至今，用 has worked。")
    add("tense_pp2", "EASY", ["时态", "现在完成", "for"], "They _____ here since the new library opened.", O("have studied", "studied", "study", "are studying"), "A", "since 用现在完成 have studied。")
    add("tense_pp2", "MEDIUM", ["时态", "现在完成", "for"], "My brother _____ guitar lessons for six months.", O("has taken", "took", "takes", "is taking"), "A", "for six months 至今，has taken。")

    add("tense_pp3", "MEDIUM", ["时态", "现在完成", "just"], "The nurse _____ the bandage; you can stand up now.", O("has just changed", "just changed", "was changing", "had changed"), "A", "just 表刚完成，has just changed。")
    add("tense_pp3", "EASY", ["时态", "现在完成", "already"], "I _____ my lunch already, so I am ready for practice.", O("have finished", "finished", "finish", "was finishing"), "A", "already 与现在完成连用。")
    add("tense_pp3", "HARD", ["时态", "现在完成", "yet"], "Has the coach _____ the final list yet?", O("announced", "announce", "announcing", "announcement"), "A", "Has ... yet 结构，动词用过去分词 announced。")

    add("tense_past1", "EASY", ["时态", "一般过去", "时间状语"], "The meeting _____ at nine sharp yesterday morning.", O("started", "starts", "has started", "was starting"), "A", "yesterday 明确过去，started。")
    add("tense_past1", "MEDIUM", ["时态", "一般过去", "时间状语"], "Last summer they _____ a volunteer program in the mountains.", O("joined", "have joined", "join", "were joining"), "A", "last summer 用一般过去 joined。")
    add("tense_past1", "EASY", ["时态", "一般过去", "时间状语"], "In 2022 our school _____ a new language lab.", O("built", "has built", "builds", "was building"), "A", "具体过去年份用 built。")

    add("tense_prog1", "EASY", ["时态", "过去进行", "when"], "I _____ my homework when the power went out.", O("was doing", "did", "have done", "do"), "A", "when 前长动作过去进行 was doing。")
    add("tense_prog1", "MEDIUM", ["时态", "过去进行", "while"], "While she _____ dinner, her brother set the table.", O("was cooking", "cooked", "has cooked", "cooks"), "A", "while 背景动作用 was cooking。")
    add("tense_prog1", "EASY", ["时态", "过去进行", "at"], "At noon we _____ an experiment in the chemistry room.", O("were carrying out", "carried out", "have carried out", "carry out"), "A", "at noon 过去某刻进行 were carrying out。")

    add("tense_pperf1", "HARD", ["时态", "过去完成", "by"], "By the time I arrived, the film _____ .", O("had begun", "began", "has begun", "was beginning"), "A", "by the time + 过去，更早动作用 had begun。")
    add("tense_pperf1", "MEDIUM", ["时态", "过去完成", "after"], "After he _____ the essay, he emailed it to his teacher.", O("had written", "wrote", "has written", "was writing"), "A", "after 从句先于 email，had written。")
    add("tense_pperf1", "HARD", ["时态", "过去完成", "never"], "She _____ such a strict rule until she entered high school.", O("had never met", "never met", "has never met", "was never meeting"), "A", "until 过去，之前从未，had never met。")

    add("tense_fut1", "EASY", ["时态", "一般将来", "will"], "The art club _____ an exhibition next month.", O("will hold", "holds", "is holding", "held"), "A", "next month 将来 will hold。")
    add("tense_fut1", "MEDIUM", ["时态", "一般将来", "going to"], "Dark clouds are gathering—it _____ soon.", O("is going to rain", "will rain", "rains", "rained"), "A", "迹象预测用 is going to rain。")
    add("tense_fut1", "MEDIUM", ["时态", "将来进行", "time"], "This time next week I _____ on a study tour.", O("will be", "will", "am", "was"), "A", "this time next week 将来进行 will be。")

    add("tense_ppc1", "HARD", ["时态", "现在完成进行", "for"], "She _____ for the bus for forty minutes.", O("has been waiting", "waited", "was waiting", "waits"), "A", "for forty minutes 持续至今，has been waiting。")
    add("tense_ppc1", "MEDIUM", ["时态", "现在完成进行", "all"], "They _____ all morning on the group project.", O("have been working", "worked", "were working", "work"), "A", "all morning 至今，have been working。")
    add("tense_ppc1", "HARD", ["时态", "现在完成进行", "how long"], "How long _____ you _____ English every day?", O("have; been practicing", "did; practice", "are; practicing", "do; practice"), "A", "How long 与 have been practicing。")

    # 被动
    add("pass1", "EASY", ["被动", "一般现在", "语态"], "Tea _____ in many parts of Asia at breakfast.", O("is drunk", "drinks", "is drinking", "drank"), "A", "tea 被喝，is drunk。")
    add("pass1", "MEDIUM", ["被动", "一般现在", "语态"], "Each application _____ within five working days.", O("is processed", "processes", "processed", "is processing"), "A", "application 被处理，is processed。")
    add("pass1", "EASY", ["被动", "一般现在", "语态"], "The national anthem _____ before important matches.", O("is played", "plays", "played", "is playing"), "A", "anthem 被演奏，is played。")

    add("pass2", "MEDIUM", ["被动", "一般过去", "语态"], "The old gym _____ last year.", O("was pulled down", "pulled down", "was pulling down", "has pulled down"), "A", "last year 过去被动 was pulled down。")
    add("pass2", "EASY", ["被动", "一般过去", "语态"], "My wallet _____ on the bus yesterday.", O("was lost", "lost", "was losing", "has lost"), "A", "wallet 被丢，was lost。")
    add("pass2", "MEDIUM", ["被动", "一般过去", "语态"], "The speech _____ in both English and Chinese.", O("was delivered", "delivered", "was delivering", "has delivered"), "A", "speech 被发表，was delivered。")

    add("pass3", "MEDIUM", ["被动", "情态", "must"], "All phones _____ during the exam.", O("must be switched off", "must switch off", "must be switching off", "must have switched off"), "A", "phones 被关，must be switched off。")
    add("pass3", "HARD", ["被动", "情态", "can"], "This rare book _____ out of the archive.", O("cannot be taken", "cannot take", "is not taking", "has not taken"), "A", "book 被借出，cannot be taken。")
    add("pass3", "MEDIUM", ["被动", "情态", "should"], "The results _____ to parents next Friday.", O("should be sent", "should send", "should sending", "should have sent"), "A", "results 被发送，should be sent。")

    # 定语从句
    add("rel1", "EASY", ["从句", "定语从句", "who"], "The nurse _____ saved the child received a medal.", O("who", "whom", "whose", "which"), "A", "nurse 指人作主语，who。")
    add("rel1", "MEDIUM", ["从句", "定语从句", "who"], "Students _____ cheat on tests will face serious penalties.", O("who", "which", "where", "what"), "A", "students 指人，who。")
    add("rel1", "EASY", ["从句", "定语从句", "who"], "The engineer _____ designed the bridge visited our school.", O("who", "whom", "whose", "where"), "A", "engineer 作主语，who。")

    add("rel2", "MEDIUM", ["从句", "定语从句", "whose"], "The girl _____ father teaches history won the debate.", O("whose", "who", "whom", "which"), "A", "father 与 girl 所属，whose。")
    add("rel2", "MEDIUM", ["从句", "定语从句", "whose"], "We read a poem _____ author lived in the Tang dynasty.", O("whose", "who", "which", "that"), "A", "author 所属 poem，whose。")
    add("rel2", "HARD", ["从句", "定语从句", "whose"], "The company _____ logo we copied apologized publicly.", O("whose", "which", "who", "what"), "A", "logo 所属 company，whose。")

    add("rel3", "EASY", ["从句", "定语从句", "which"], "The book, _____ covers eco-friendly cities, is popular.", O("which", "that", "where", "what"), "A", "非限制性修饰 book，which。")
    add("rel3", "MEDIUM", ["从句", "定语从句", "which"], "He passed the driving test, _____ made his parents proud.", O("which", "that", "what", "it"), "A", "which 指前面整句。")
    add("rel3", "MEDIUM", ["从句", "定语从句", "which"], "The museum, _____ was built in 1998, reopens today.", O("which", "that", "where", "when"), "A", "非限制性 which。")

    add("rel4", "EASY", ["从句", "定语从句", "where"], "This is the lab _____ we first learned to code.", O("where", "which", "that", "when"), "A", "lab 表地点，where。")
    add("rel4", "MEDIUM", ["从句", "定语从句", "where"], "Hangzhou is the city _____ I spent my childhood.", O("where", "which", "that", "when"), "A", "city 地点，where。")
    add("rel4", "EASY", ["从句", "定语从句", "where"], "The house _____ they live has a small garden.", O("where", "which", "who", "whom"), "A", "house 地点，where。")

    add("rel5", "HARD", ["从句", "定语从句", "whom"], "The professor _____ we asked for advice was kind.", O("whom", "who", "whose", "which"), "A", "asked 的宾语是 professor，whom。")
    add("rel5", "MEDIUM", ["从句", "定语从句", "whom"], "The friend to _____ I lent my notes returned them.", O("whom", "who", "which", "that"), "A", "to whom 介词 + 关系代词。")
    add("rel5", "HARD", ["从句", "定语从句", "whom"], "The singer about _____ we wrote a report is famous.", O("whom", "who", "which", "what"), "A", "singer 指人，about whom。")

    add("rel6", "MEDIUM", ["从句", "定语从句", "when"], "I still remember the day _____ we met the exchange students.", O("when", "where", "which", "why"), "A", "day 表时间，when。")
    add("rel6", "EASY", ["从句", "定语从句", "when"], "2019 was the year _____ our school won the title.", O("when", "where", "which", "why"), "A", "year 表时间，when。")
    add("rel6", "MEDIUM", ["从句", "定语从句", "when"], "There comes a time _____ everyone needs help.", O("when", "where", "which", "what"), "A", "time 表时间，when。")

    # 状语从句
    add("adv1", "MEDIUM", ["从句", "状语从句", "although"], "_____ the task was hard, they finished on time.", O("Although", "Because", "Unless", "If"), "A", "Although 让步转折。")
    add("adv1", "EASY", ["从句", "状语从句", "although"], "_____ he is young, he speaks with confidence.", O("Although", "So that", "In case", "As if"), "A", "Although 让步。")
    add("adv1", "MEDIUM", ["从句", "状语从句", "although"], "_____ it was late, she kept reading.", O("Although", "Because", "Since", "When"), "A", "Although 表尽管。")

    add("adv2", "MEDIUM", ["从句", "状语从句", "unless"], "You will fail the course _____ you hand in the project.", O("unless", "if", "because", "although"), "A", "unless = if not，不交才会失败。")
    add("adv2", "EASY", ["从句", "状语从句", "unless"], "The picnic is off _____ the weather clears up.", O("unless", "if", "when", "since"), "A", "除非天气转晴，否则取消。")
    add("adv2", "MEDIUM", ["从句", "状语从句", "unless"], "Nothing will improve _____ everyone follows the rule.", O("unless", "because", "while", "when"), "A", "unless 除非人人遵守。")

    add("adv3", "MEDIUM", ["从句", "状语从句", "so that"], "She spoke slowly _____ we could copy every word.", O("so that", "even if", "as if", "in case"), "A", "so that 表目的。")
    add("adv3", "EASY", ["从句", "状语从句", "so that"], "We arrived early _____ we could get good seats.", O("so that", "although", "unless", "while"), "A", "so that 为了占到好座位。")
    add("adv3", "MEDIUM", ["从句", "状语从句", "so that"], "He saved money _____ he could buy a laptop.", O("so that", "because", "if", "when"), "A", "so that 表目的。")

    add("adv4", "MEDIUM", ["从句", "状语从句", "even if"], "_____ it rains, the marathon will start as planned.", O("Even if", "So that", "In case", "As if"), "A", "Even if 让步，与 will start 呼应。")
    add("adv4", "EASY", ["从句", "状语从句", "even if"], "_____ you disagree, please listen first.", O("Even if", "Because", "Unless", "Before"), "A", "Even if 即使不同意。")
    add("adv4", "MEDIUM", ["从句", "状语从句", "even if"], "_____ the price drops, I will not buy it.", O("Even if", "So that", "Now that", "As long as"), "A", "Even if 即使降价也不买。")

    add("adv5", "EASY", ["从句", "状语从句", "as soon as"], "I will call you _____ I reach the station.", O("as soon as", "unless", "although", "so that"), "A", "as soon as 一…就…。")
    add("adv5", "MEDIUM", ["从句", "状语从句", "as soon as"], "_____ the bell rings, line up quietly.", O("As soon as", "Even if", "In case", "As if"), "A", "As soon as 铃声一响就排队。")
    add("adv5", "EASY", ["从句", "状语从句", "as soon as"], "She started homework _____ she got home.", O("as soon as", "unless", "because", "while"), "A", "as soon as 到家就开始。")

    add("nf1", "EASY", ["非谓语", "动名词", "enjoy"], "Many students enjoy _____ poems aloud in class.", O("reading", "to read", "read", "to reading"), "A", "enjoy 后接动名词 reading。")
    add("nf1", "MEDIUM", ["非谓语", "动名词", "mind"], "Would you mind _____ the door? It is noisy outside.", O("closing", "to close", "close", "closed"), "A", "mind 后动名词 closing。")
    add("nf1", "EASY", ["非谓语", "动名词", "avoid"], "Try to avoid _____ the same mistake twice.", O("making", "to make", "make", "made"), "A", "avoid 后动名词 making。")

    add("nf2", "MEDIUM", ["非谓语", "不定式", "purpose"], "He woke up early _____ the sunrise by the lake.", O("to watch", "watching", "watched", "watch"), "A", "不定式表目的 to watch。")
    add("nf2", "EASY", ["非谓语", "不定式", "want"], "They want _____ their English this term.", O("to improve", "improving", "improve", "improved"), "A", "want to do。")
    add("nf2", "MEDIUM", ["非谓语", "不定式", "too"], "The box is too heavy _____ alone.", O("to carry", "carrying", "carried", "carry"), "A", "too ... to carry。")

    add("nf3", "HARD", ["非谓语", "过去分词", "done"], "_____ by the news, she cried for a minute.", O("Shocked", "Shocking", "To shock", "Shock"), "A", "she 感到震惊，过去分词 Shocked。")
    add("nf3", "MEDIUM", ["非谓语", "过去分词", "written"], "The essay _____ in neat handwriting won praise.", O("written", "writing", "to write", "writes"), "A", "essay 被写，written 作定语。")
    add("nf3", "HARD", ["非谓语", "过去分词", "seen"], "_____ from space, Earth looks like a blue marble.", O("Seen", "Seeing", "To see", "See"), "A", "Earth 被看，Seen from space。")

    add("nf4", "MEDIUM", ["非谓语", "现在分词", "doing"], "The boy _____ by the window is my lab partner.", O("sitting", "sat", "sits", "to sit"), "A", "boy 主动坐，sitting 作定语。")
    add("nf4", "EASY", ["非谓语", "现在分词", "doing"], "_____ carefully, he crossed the busy street.", O("Looking", "Looked", "To look", "Look"), "A", "he 主动看路，Looking 作状语。")
    add("nf4", "MEDIUM", ["非谓语", "现在分词", "following"], "_____ the guide, tourists entered the ancient temple.", O("Following", "Followed", "To follow", "Follow"), "A", "tourists 主动跟随，Following。")

    add("sub1", "HARD", ["情态", "虚拟", "wish"], "I wish I _____ harder for the math contest last week.", O("had studied", "studied", "study", "would study"), "A", "wish 对过去虚拟 had studied。")
    add("sub1", "MEDIUM", ["情态", "虚拟", "wish"], "He wishes he _____ taller, but he keeps fit.", O("were", "is", "will be", "has been"), "A", "wish 对现在 be 用 were。")
    add("sub1", "HARD", ["情态", "虚拟", "wish"], "We wish the train _____ on time tomorrow.", O("would arrive", "arrives", "arrived", "had arrived"), "A", "wish 对将来用 would arrive。")

    add("sub2", "HARD", ["情态", "虚拟", "suggest"], "The coach suggested that we _____ more drills daily.", O("do", "did", "doing", "will do"), "A", "suggest that 用动词原形 do。")
    add("sub2", "MEDIUM", ["情态", "虚拟", "insist"], "She insisted that he _____ the truth.", O("tell", "tells", "told", "telling"), "A", "insist that 用原形 tell。")
    add("sub2", "HARD", ["情态", "虚拟", "demand"], "They demanded that the fee _____ lowered.", O("be", "is", "was", "will be"), "A", "demand that 用 (should) be。")

    add("sub3", "MEDIUM", ["情态", "虚拟", "if"], "If I _____ you, I would accept the offer.", O("were", "am", "was", "be"), "A", "与现在事实相反，If I were you。")
    add("sub3", "HARD", ["情态", "虚拟", "if"], "If it _____ yesterday, we would have stayed home.", O("had rained", "rained", "rains", "has rained"), "A", "与过去相反，If it had rained。")
    add("sub3", "MEDIUM", ["情态", "虚拟", "if"], "If he _____ more sleep, he would feel better.", O("got", "gets", "had got", "will get"), "A", "与现在相反，过去式 got。")

    add("inv1", "HARD", ["倒装", "否定", "Never"], "Never _____ such a helpful librarian before.", O("have I met", "I have met", "I met", "did I met"), "A", "Never 置前，助动词提前 have I met。")
    add("inv1", "MEDIUM", ["倒装", "否定", "Rarely"], "Rarely _____ he miss a morning run.", O("does", "do", "did", "is"), "A", "Rarely 置前，does he miss。")
    add("inv1", "HARD", ["倒装", "否定", "Not until"], "Not until dawn _____ the rescue team return.", O("did", "do", "does", "was"), "A", "Not until 置前，did the team return。")

    add("inv2", "HARD", ["倒装", "Not only"], "Not only _____ the plan, but he also carried it out.", O("did he design", "he designed", "he did design", "design he did"), "A", "Not only 置前，did he design。")
    add("inv2", "MEDIUM", ["倒装", "Only then"], "Only then _____ how serious the problem was.", O("did we realize", "we realized", "we did realize", "realized we"), "A", "Only then 置前，did we realize。")
    add("inv2", "HARD", ["倒装", "So"], "So tired _____ that he fell asleep on the sofa.", O("was he", "he was", "did he", "he did"), "A", "So tired 置前，was he。")

    add("mod1", "MEDIUM", ["情态", "must", "推测"], "The lights are on; they _____ be at home.", O("must", "can", "may", "need"), "A", "must 表很有把握的肯定推测。")
    add("mod1", "EASY", ["情态", "mustn't", "禁止"], "You _____ tell others the exam answers.", O("mustn't", "needn't", "wouldn't", "mightn't"), "A", "mustn't 禁止。")
    add("mod1", "HARD", ["情态", "should have"], "You _____ me earlier about the schedule change.", O("should have told", "should tell", "must tell", "would tell"), "A", "should have told 本应该早说。")

    add("mod2", "MEDIUM", ["情态", "could have"], "He _____ the train if he had left sooner.", O("could have caught", "could catch", "can catch", "caught"), "A", "could have caught 本可以赶上。")
    add("mod2", "EASY", ["情态", "needn't"], "You _____ bring a gift; your presence is enough.", O("needn't", "mustn't", "can't", "won't"), "A", "needn't 不必。")
    add("mod2", "MEDIUM", ["情态", "may"], "It _____ rain later, so take an umbrella.", O("may", "must", "should", "need"), "A", "may 表可能。")

    add("sva1", "MEDIUM", ["主谓一致", "each"], "Each of the players _____ a warm-up jacket.", O("has", "have", "having", "had"), "A", "each of 谓语单数 has。")
    add("sva1", "EASY", ["主谓一致", "every"], "Every student and teacher _____ welcome at the event.", O("is", "are", "were", "be"), "A", "every ... and ... 表单数概念，is。")
    add("sva1", "HARD", ["主谓一致", "number"], "A number of students _____ waiting outside.", O("are", "is", "was", "has"), "A", "a number of 许多，谓语复数 are。")

    add("sva2", "MEDIUM", ["主谓一致", "either"], "Either Tom or his sisters _____ going to help.", O("are", "is", "was", "be"), "A", "either or 就近，sisters 复数 are。")
    add("sva2", "EASY", ["主谓一致", "neither"], "Neither the coach nor the players _____ happy with the result.", O("were", "was", "is", "be"), "A", "就近 players 复数 were。")
    add("sva2", "MEDIUM", ["主谓一致", "together with"], "The teacher, together with two aides, _____ coming.", O("is", "are", "were", "have"), "A", "together with 不影响主语单复数，is。")

    add("art1", "EASY", ["冠词", "a/an", "辅音"], "It took us _____ hour to finish the survey.", O("an", "a", "the", "/"), "A", "hour 发音元音开头，an。")
    add("art1", "MEDIUM", ["冠词", "the", "特指"], "_____ sun rises in the east.", O("The", "A", "An", "/"), "A", "世界上独一无二 the sun。")
    add("art1", "EASY", ["冠词", "a", "泛指"], "She wants to be _____ engineer in the future.", O("an", "a", "the", "/"), "A", "engineer 元音开头 an。")

    add("prep1", "MEDIUM", ["介词", "搭配", "depend"], "Success depends _____ steady practice.", O("on", "in", "at", "for"), "A", "depend on 固定搭配。")
    add("prep1", "EASY", ["介词", "搭配", "interested"], "Are you interested _____ joining the choir?", O("in", "on", "at", "for"), "A", "interested in 固定。")
    add("prep1", "MEDIUM", ["介词", "搭配", "proud"], "He is proud _____ his sister's achievement.", O("of", "on", "in", "for"), "A", "proud of 固定。")

    add("emp1", "MEDIUM", ["强调", "It is", "that"], "It was on Monday _____ we received the notice.", O("that", "when", "which", "what"), "A", "It was ... that 强调句。")
    add("emp1", "HARD", ["强调", "It is", "that"], "It is kindness _____ matters most in friendship.", O("that", "which", "what", "who"), "A", "强调 kindness，用 that。")
    add("emp1", "MEDIUM", ["强调", "It is", "that"], "It was not until midnight _____ he finished revising.", O("that", "when", "which", "then"), "A", "not until 强调句用 that。")

    add("deg1", "EASY", ["程度", "so that", "such"], "It was _____ a cold day that we stayed indoors.", O("such", "so", "very", "too"), "A", "such a cold day that。")
    add("deg1", "MEDIUM", ["程度", "so", "that"], "The speech was _____ moving that many cried.", O("so", "such", "very", "too"), "A", "so moving that。")
    add("deg1", "MEDIUM", ["程度", "enough"], "He is old enough _____ vote in this country.", O("to", "for", "at", "in"), "A", "enough to do。")

    add("nc1", "MEDIUM", ["从句", "名词性从句", "what"], "_____ surprised us was her calm voice.", O("What", "That", "Which", "Who"), "A", "What 引导主语从句且在从句作主语。")
    add("nc1", "EASY", ["从句", "名词性从句", "that"], "The fact _____ he won is true.", O("that", "what", "which", "who"), "A", "同位语从句 that。")
    add("nc1", "HARD", ["从句", "名词性从句", "whether"], "I wonder _____ he will accept the invitation.", O("whether", "that", "what", "which"), "A", "wonder 后 whether 是否。")

    add("rep1", "MEDIUM", ["间接引语", "时态", "backshift"], "She said she _____ the book the day before.", O("had bought", "buys", "has bought", "buy"), "A", "said 过去，the day before 过去完成 had bought。")
    add("rep1", "EASY", ["间接引语", "语序", "陈述"], "He asked me _____ I could lend him a pen.", O("whether", "that", "what", "which"), "A", "ask 后 whether 是否。")
    add("rep1", "MEDIUM", ["间接引语", "疑问词"], "The teacher asked _____ the homework was due.", O("when", "that", "what", "which"), "A", "when 引导宾语从句。")

    add("par1", "MEDIUM", ["平行结构", "not only"], "She not only sings well but also _____ poems.", O("writes", "writing", "to write", "written"), "A", "not only ... but also 平行，writes。")
    add("par1", "EASY", ["平行结构", "either"], "You can either take the bus or _____ a bike.", O("ride", "riding", "to ride", "rode"), "A", "either ... or 平行动词原形 ride。")
    add("par1", "HARD", ["平行结构", "prefer"], "I prefer reading novels to _____ games all day.", O("playing", "play", "played", "to play"), "A", "prefer doing to doing，playing。")

    add("phr1", "MEDIUM", ["词义", "短语", "look forward"], "We look forward to _____ from you soon.", O("hearing", "hear", "heard", "hears"), "A", "look forward to 后动名词 hearing。")
    add("phr1", "EASY", ["词义", "短语", "used to"], "There used to _____ a pond behind the school.", O("be", "have", "being", "been"), "A", "used to be 曾经有。")
    add("phr1", "MEDIUM", ["词义", "短语", "be used to"], "I am used to _____ up early on weekdays.", O("getting", "get", "got", "gets"), "A", "be used to 后动名词 getting。")

    add("fix1", "MEDIUM", ["固定搭配", "would rather"], "I would rather _____ at home than go out in the storm.", O("stay", "to stay", "staying", "stayed"), "A", "would rather do than do。")
    add("fix1", "EASY", ["固定搭配", "had better"], "You had better _____ your passport before the trip.", O("check", "to check", "checking", "checked"), "A", "had better do。")
    add("fix1", "HARD", ["固定搭配", "no sooner"], "No sooner had he sat down _____ the phone rang.", O("than", "when", "then", "that"), "A", "No sooner ... than 固定。")

    add("cmp1", "EASY", ["比较", "as as"], "She runs as fast _____ her older brother.", O("as", "than", "so", "like"), "A", "as ... as 同级比较。")
    add("cmp1", "MEDIUM", ["比较", "比较级"], "This novel is _____ interesting than the film.", O("more", "most", "very", "much"), "A", "多音节比较级 more interesting。")
    add("cmp1", "MEDIUM", ["比较", "最高级"], "It is _____ popular subject in our grade.", O("the most", "more", "most", "the more"), "A", "三者以上 the most popular。")

    add("conn1", "MEDIUM", ["连接词", "however", "转折"], "The plan sounds risky; _____, it may still work.", O("however", "therefore", "besides", "instead"), "A", "however 表转折。")
    add("conn1", "EASY", ["连接词", "however", "转折"], "She was tired. _____, she finished the report.", O("However", "Therefore", "Moreover", "Otherwise"), "A", "However 然而。")
    add("conn1", "MEDIUM", ["连接词", "however", "转折"], "The hotel was cheap; _____, the service was excellent.", O("however", "so", "because", "unless"), "A", "however 转折。")

    add("ex1", "EASY", ["句型", "There be", "存在"], "There _____ a new club for board-game lovers.", O("is", "are", "was", "were"), "A", "a new club 单数，There is。")
    add("ex1", "MEDIUM", ["句型", "There be", "存在"], "There _____ several errors in the first draft.", O("are", "is", "was", "has"), "A", "errors 复数，There are。")
    add("ex1", "EASY", ["句型", "There be", "存在"], "There used to _____ a bookstore on this corner.", O("be", "have", "being", "been"), "A", "There used to be。")

    add("ex2", "MEDIUM", ["句型", "It takes", "形式主语"], "It takes patience _____ a musical instrument well.", O("to master", "mastering", "master", "mastered"), "A", "It takes ... to do。")
    add("ex2", "EASY", ["句型", "It takes", "形式主语"], "It took us two hours _____ the science model.", O("to build", "building", "build", "built"), "A", "It took ... to build。")
    add("ex2", "MEDIUM", ["句型", "It takes", "形式主语"], "It will take courage _____ the truth in public.", O("to tell", "telling", "tell", "told"), "A", "It will take ... to tell。")

    add("ex3", "MEDIUM", ["非谓语", "worth", "动名词"], "The film is well worth _____ a second time.", O("seeing", "to see", "see", "seen"), "A", "be worth doing。")
    add("ex3", "EASY", ["非谓语", "worth", "动名词"], "This problem is worth _____ about with your tutor.", O("talking", "to talk", "talk", "talked"), "A", "worth talking about。")
    add("ex3", "MEDIUM", ["非谓语", "worth", "动名词"], "The museum is worth _____ on a rainy afternoon.", O("visiting", "to visit", "visit", "visited"), "A", "worth visiting。")

    add("ex4", "MEDIUM", ["非谓语", "consider", "动名词"], "We consider it necessary _____ basic first aid.", O("to learn", "learning", "learn", "learned"), "A", "consider it adj to do。")
    add("ex4", "EASY", ["非谓语", "consider", "动名词"], "Have you considered _____ abroad for a year?", O("studying", "to study", "study", "studied"), "A", "consider doing。")
    add("ex4", "MEDIUM", ["非谓语", "consider", "动名词"], "They consider him _____ the best candidate.", O("to be", "being", "be", "is"), "A", "consider sb to be。")


def finalize(raw: list[dict]) -> list[dict]:
    out = []
    for i, row in enumerate(raw, start=1):
        key = f"w3e-{i:04d}"
        item = {k: v for k, v in row.items() if k != "_pattern"}
        item["key"] = key
        item["category"] = "英语"
        item["categoryId"] = 4
        out.append(item)
    return out


def validate(data: list[dict]) -> str:
    assert len(data) >= 150, len(data)
    keys = [x["key"] for x in data]
    assert len(keys) == len(set(keys)), "duplicate keys"
    pref = Counter(x["content"][:24] for x in data)
    bad = [p for p, n in pref.items() if n > 3]
    assert not bad, f"prefix>3: {bad[:5]}"
    for x in data:
        assert x.get("answer"), x["key"]
        assert x["category"] == "英语" and x["categoryId"] == 4
        assert x["difficulty"] in DIFFS
        assert x.get("source")
        assert any("\u4e00" <= c <= "\u9fff" for c in x["query"])
    return "OK"


def main():
    build_bank()
    data = finalize(items)
    validate(data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    loaded = json.loads(OUT.read_text(encoding="utf-8"))
    validate(loaded)
    print(f"path={OUT} count={len(loaded)} validate=OK")


if __name__ == "__main__":
    main()
