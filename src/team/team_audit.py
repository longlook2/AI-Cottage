"""只对交付正文和本单已有材料做本地验收，不追加请求。"""
from dataclasses import dataclass, field
import re

from src.life import cards
from src.team import team_check as check
from src.team.team_bridge import links

FIX, REVIEW, PASS = '需修改', '待核实', '通过'


@dataclass
class Audit:
    rows: list = field(default_factory=list)

    def add(self, level, item, detail):
        self.rows.append((level, item, detail))

    @property
    def status(self):
        levels = {level for level, _, _ in self.rows}
        if not levels:
            return '待交付'
        if FIX in levels:
            return FIX
        return REVIEW if REVIEW in levels else '规则通过'

    @property
    def issues(self):
        return [detail for level, _, detail in self.rows if level == FIX]

    def text(self):
        if not self.rows:
            return '尚未收到成品，暂不验收。'
        lines = ['【成果验收 · ' + self.status + '】']
        for level in (FIX, REVIEW, PASS):
            lines.extend(f'{level} · {item}　{detail}' for state, item, detail in self.rows if state == level)
        lines.append('只核对本单可见文字与出处标记。论据是否可靠、是否完整回答了问题，仍需人工判断。')
        return '\n\n'.join(lines)

    def suggestions(self):
        lines = [f'- {item}：{detail}' for state, item, detail in self.rows if state != PASS]
        return '请按以下清单核对并修订成品，保留有依据的出处，不能确认的地方请明确标注。\n' + '\n'.join(lines)


# 仅接收小屋生成的行首标记。正文中的「第 8 页」和初稿里的引文不能证明附件有这一页。
LABEL = re.compile(r'^\[S([1-4]) (?:第 (\d{1,6})(?: · OCR)? 页|(块|条目) (\d{1,6})|属性|正文)\]', re.M)
ENTRY = re.compile(r'(块|条目)\s*(\d{1,6})')
ASK_PAGES = re.compile(r'(?<!不)(?:保留|注明|标注|列出|给出|附上|包含|写明)[^。；，\n]{0,12}页码')
ASK_LINK = re.compile(r'(?<!不)(?:保留|注明|标注|列出|给出|附上|包含|写明)[^。；，\n]{0,12}(?:链接|网址|URL)', re.I)
URL = re.compile(r'https?://[^\s<>\]，。；）]+')
ISSUE = re.compile(r'待核实|尚未核实|尚需核实|无法核实|有待查证|存在争议|尚未确认|证据不足|疑似错误|无法验证|待确认|\bTODO\b|\bTBD\b|待补充', re.I)
SOURCE = re.compile(r'(?<![A-Za-z])S\s?(\d{1,6})(?!\d)')


SIDES = {  # 外文交稿时，双方和分歧各自的说法
    '正方': r'\bpros?\b|in favou?r|case for|affirmative|supporter|賛成|찬성|a favor|camp pour|défenseur|dafür|befürwort',
    '反方': r'\bcons?\b|\bkontra\b|\bcontra\b|against|opponent|反対|반대|en contra|camp contre|\bcontre\b|dagegen|gegner',
    '证据': r'evidence|sources?\b|証拠|根拠|근거|증거|pruebas|evidencia|preuve|beleg|beweis|nachweis',
    '分歧': r'disagree|unresolved|open question|dispute|食い違い|対立|争点|未解決|이견|쟁점|엇갈|desacuerdo|sin resolver|désaccord|non résolu|streitpunkt|uneinig|ungelöst|offene frage'}


def requested(pattern, task):
    return any(not re.search(r'(?:不必|不用|不需要|不要|无需|禁止|避免|别|不)\s*$',task[:m.start()])
               for m in pattern.finditer(task))


def citations(text):
    """只把紧随来源编号的页码、块和条目归给该来源，避免误收后面的期刊页码。"""
    refs = {}
    for m in SOURCE.finditer(text):
        near = text[m.end():].lstrip(' \t:：、，,·【[（(')
        pages, entries = refs.setdefault(int(m[1]), (set(), set()))
        page = check.PAGE.match(near)
        if page:
            pages.update(check.pages(page[0]))
        entry = ENTRY.match(near)
        if entry:
            entries.add((entry[1], int(entry[2])))
    return refs


def anchors(t):
    actual = {}
    for source in t.sources.values():
        for k, p, kind, n in LABEL.findall(source):
            pages, entries = actual.setdefault(int(k), (set(), set()))
            if p:
                pages.add(int(p))
            if n:
                entries.add((kind, int(n)))
    return actual


def evidence(a, t, text):
    actual = anchors(t)
    raw = URL.sub('', text)
    base = URL.sub('', t.basis())
    refs, prior = citations(raw), citations(base)
    got = check.pages(raw)
    real = {p for pages, _ in actual.values() for p in pages}
    valid = set(actual) or set(range(1, len(t.names) + 1))
    start = len(a.rows)
    omitted = prior.keys() - refs.keys()
    if invented := omitted - valid - check.marks(t.task):
        a.add(REVIEW, '原稿', '原稿的 ' + '、'.join(f'S{k}' for k in sorted(invented)) + ' 未在资料中找到，请先核实。')
    if lost := omitted - invented:
        a.add(FIX, '资料编号', '缺 ' + '、'.join(f'S{k}' for k in sorted(lost)))
    if valid and not refs and not prior and t.kind != 'quiz':
        a.add(REVIEW, '资料编号', '正文没有 S 编号，请核对所用资料。')
    # 无附件的旧任务可能直接把带编号的资料贴在任务里。
    for k, (ps, entries) in refs.items():
        if k not in (valid or check.marks(t.task)):
            a.add(FIX, '资料编号', f'S{k} 查无出处')
            if ps:
                a.add(FIX, '页码', f'S{k} 第 {check.spans(ps)} 页查无出处')
            continue
        if k not in actual:
            if ps or entries:
                a.add(REVIEW, '出处', f'S{k} 缺少可核对的原始标记。')
            continue
        known, rows = actual[k]
        if wrong := ps - known:
            a.add(FIX, '页码', f'S{k} 第 {check.spans(wrong)} 页查无出处')
        for kind, n in sorted(entries - rows)[:5]:
            a.add(FIX, '出处', f'S{k} {kind} {n} 查无出处')
        if t.kind != 'debate' and k in prior:
            old_pages, old_rows = prior[k]
            if missing := (old_pages & known & got) - ps:
                a.add(REVIEW, '页码', f'请核对第 {check.spans(missing)} 页是否仍对应 S{k}。')
            if (old_rows & rows) - entries:
                a.add(FIX, '出处', f'S{k} 缺少原稿的块或条目编号')
    if t.kind != 'debate' and (t.names or not t.query):
        need = check.pages(base)
        if real:
            need &= real
        for clause in check.CLAUSE.split(t.task):
            if re.search(r'逐页|每页|每一页|全部页码',clause):
                requested_pages = check.pages(clause)
                if absent := requested_pages - real:
                    a.add(REVIEW, '选页', f'摘录里未找到第 {check.spans(absent)} 页，请核对附件范围。')
                need.update(requested_pages & real)
        if lost := need - got:
            a.add(FIX, '页码', '缺页码 ' + check.spans(lost))
    if not got and requested(ASK_PAGES,t.task) and not any(item == '页码' for _, item, _ in a.rows):
        a.add(FIX if real else REVIEW, '页码', '任务要求保留页码，正文未见页码。')
    free = got - {p for ps, _ in refs.values() for p in ps}
    if free and real and len(actual) > 1:
        a.add(REVIEW, '页码', '未明确对应资料的页码 ' + check.spans(free))
    if free:
        other = check.pages(t.replies.get('search', ''))
        if unknown := free - real - other - (check.pages(t.task) if not actual else set()):
            a.add(REVIEW if t.query else FIX, '页码', f'第 {check.spans(unknown)} 页查无出处')
    if len(a.rows) == start and (refs or got & real) and actual:
        a.add(PASS, '资料出处', '编号与本单摘录相符' + (f'，第 {check.spans(got & real)} 页' if got & real else ''))


def references(a, t, text):
    urls = links(text)
    original = links(t.replies.get('search', ''))
    if not urls:
        if original or requested(ASK_LINK,t.task):
            a.add(FIX, '链接', '正文缺少要求保留的链接。')
        return
    known = original if t.query else links(t.task) | {url for s in t.sources.values() for url in links(s)}
    if extra := urls - known:
        a.add(REVIEW, '链接', f'{len(extra)} 个链接未在原始材料中找到，请检查来源。')
    else:
        a.add(PASS, '链接', f'{len(urls)} 个链接与原始材料一致，未访问网页。')


ITEMS = re.compile(r'(?:给我|给出|写出|列出|列举|提供|整理出|写|给|列|生成|分成|分为|共|需要|要求)\s*'
                   r'(?P<mode>至少|最多|恰好)?\s*(?P<n>[一二两三四五六七八九十]{1,3}|\d{1,3})\s*'
                   r'(?P<unit>条|点(?!出发|钟|半|开|上课|\d)|题|个例子|个建议)')
BULLET = re.compile(r'^( *)(?:[-+*•]\s+|(?:\d{1,3}|[一二三四五六七八九十]{1,3})[.．、)）](?!\d)|[（(]\d{1,3}[）)])', re.M)
MUST = re.compile(r'(?:必须包含|必须包括|关键词|必含词)\s*[:：]\s*([^。；;！!？?\n]{1,160})')
TABLE = re.compile(r'(?:用|以|做成|整理成|列成|输出|提供|制作)(?:一[张个份])?(?:\s*Markdown\s*)?表格', re.I)


def table_rows(body):
    lines = [line.strip().strip('|') for line in body.splitlines()]
    for i,line in enumerate(lines):
        if not i or '|' not in line or '|' not in lines[i-1]:
            continue
        if all(re.fullmatch(r':?-+:?',cell.strip()) for cell in line.split('|')):
            n = 0
            for row in lines[i+1:]:
                if '|' not in row:break
                n += 1
            return n
    return 0


def requirements(a, t, text):
    body = URL.sub('', text)
    table = table_rows(body)
    if requested(TABLE, t.task):
        if table:
            a.add(PASS, '表格', f'识别到 {table} 行数据。')
        elif '|' in body or '\t' in body:
            a.add(REVIEW, '表格', '存在分隔符，请核对表格排版。')
        else:
            a.add(FIX, '表格', '任务要求表格，成品未见表格。')
    for clause in MUST.findall(t.task):
        clause = re.split(r'[,，]\s*(?=汇报|总结|正文|全文|最终|字数|控制|不超过|至少|最多|保留|用表格)',clause)[0]
        terms = [s.strip(' “ ”「」‘’"') for s in re.split('[、,，]', clause)]
        terms = [s for s in terms if s]
        if not terms:
            continue
        missing = [s for s in terms if s.casefold() not in body.casefold()]
        if missing:
            a.add(FIX, '必含词', '未找到 ' + '、'.join(missing))
        else:
            a.add(PASS, '必含词', f'已找到 {len(terms)} 个指定词。')
    if t.kind == 'quiz':
        pairs = cards.lines(text + '\n' + t.replies.get('probe', ''))
        n = len(pairs)
        if bad := cards.broken(text):
            a.add(FIX, '抽问', f'有 {bad} 题不完整，已略过')
        else:
            a.add(PASS, '抽问', f'有 {n} 道完整问答。')
        for key, label in [('src', '出处'), ('ask', '追问')]:
            if missing := sum(not c[key] for c in pairs):
                a.add(REVIEW, '抽问', f'{missing} 题缺少{label}。')
        if doubts := sum(bool(c['doubt']) for c in pairs):
            a.add(REVIEW, '抽问', f'复核对 {doubts} 题有疑问，请查看追问。')
    else:
        indents = BULLET.findall(body)
        n = indents.count(min(indents)) if indents else table
    requests = list(ITEMS.finditer(t.task))
    if len(requests) == 1:
        m = requests[0]
        want = check.number(m['n'])
        prefix = re.search(r'(至少|最多|恰好)\s*$',t.task[:m.start()])
        mode = m['mode'] or (prefix[1] if prefix else '')
        ok = n >= want if mode == '至少' else n <= want if mode == '最多' else n == want
        level = REVIEW if not n else PASS if ok else FIX
        a.add(level, '数量', f'要求{mode} {want} {m["unit"]}，' + (f'识别到 {n} 项。' if n else '未识别出分条，请人工核对。'))
    elif requests:
        a.add(REVIEW, '数量', '有多组数量要求，请逐项核对。')
    if t.kind == 'debate':
        missed = [s for s in ('正方', '反方', '证据', '分歧') if s not in body and not (t.speech != 'zh' and re.search(SIDES[s], body, re.I))]
        a.add(REVIEW if missed else PASS, '辩论结构', '请检查是否包含' + '、'.join(missed) if missed else '涵盖双方、证据和分歧。')
    if re.search(r'(?:用|给出|列举|举)(?:一|1)?个?(?:[\u4e00-\u9fff]{0,6})(?:例子|案例)', t.task):
        seen = re.search(r'例如|举例|案例|示例|假设|比如|比方说', body)
        a.add(PASS if seen else REVIEW, '示例', '发现举例标记，仍需确认相关性。' if seen else '要求举例，未发现常见举例标记。')


def inspect(t):
    a = Audit()
    text = t.product()
    if not text:
        return a
    if limit := t.limit:
        low, high, unit = limit
        n = check.count(text, unit)
        name = '总结' if t.final == 'judge' else '汇报'
        size = f'{name} {n} {"个英文词" if unit=="词" else unit}'
        if high and n > high:
            a.add(FIX, '篇幅', f'{size}，超过 {high}')
        elif n < low:
            a.add(FIX, '篇幅', f'{size}，不到 {low}')
        else:
            a.add(PASS, '篇幅', size + '，符合要求。')
    evidence(a, t, text)
    references(a, t, text)
    requirements(a, t, text)
    for key, title in ((t.final, '成品'), ('review', '复核'), ('record', '秘书记录')):
        if issue := ISSUE.search(text if key == t.final and t.repairs else t.replies.get(key, '')):
            a.add(REVIEW, title, f'出现“{issue[0]}”，请对照原文核实。')
    if not a.rows:
        a.add(REVIEW, '任务要求', '没有识别到可自动判断的要求，请对照任务检查内容。')
    return a
