"""认主人写的字数，核对出处。全部在本机算，不追加调用。"""
import re

LONG={'字':800,'字符':800,'词':350}  # 单步能写的上限，估计值。再长会被 2400 字符或输出上限挡住

# 位数要有上限，不然粘进来一长串数字，每按一个键都要卡几秒
NUM=r'(\d[\d,，]{0,9}(?:\.\d{1,4})?\s*[千万]?|[零〇一二两三四五六七八九十百千万]{1,9})'
UNIT=r'(个?(?:汉字|中文字|字符|英文词|单词|字(?![节段体幕数典母面帖号眼]|文(?![章稿本]))|词(?![汇典条]))|[-\s]?words?\b|[-\s]?(?:palabras?|mots?|Wörter[n]?|Worte[n]?|caracteres|caractères|Zeichen)\b|文字|단어|자(?![가-힣]))'
MORE=r'不少于|不低于|不得少于|至少|最少|at least|no less than|al menos|como mínimo|au moins|mindestens'
LESS=(r'(?:不(?:要|能|得|可|许|准|应)?|别|勿)(?:超过|多于|大于|超出)|少于|低于|最多|至多|上限|控制在|控制到|限制在|限定在|'
      r'压缩到|压缩成|压缩至|压到|缩到|缩成|缩减到|缩短到|精简到|删到|限|写(?:成|出|到|够|满)?(?:[一1个]?\s?[篇份段则])?|用|'
      r'within|under|up to|at most|no more than|maximum(?: of)?|max|write an?|in|'
      r'(?<![a-z])en|máximo(?: de)?|hasta|no más de|au plus|pas plus de|moins de|höchstens|maximal|bis zu')
ABOUT=r'约|大约|大概|差不多|about|around|roughly|unas|unos|alrededor de|environ|etwa|ungefähr'
LIMIT=re.compile(rf'(?P<more>{MORE})?(?P<less>{LESS})?\s*(?:在|为|是|到|[:：])?\s*(?P<about>{ABOUT})?\s*{NUM}'
                 rf'(?:\s*{UNIT})?\s*(?:[-–—~～]|到|至)?\s*(?:{NUM})?\s*{UNIT}'
                 r'\s*(?P<tail>以内|之内|内(?!容)|以下|左右|上下|以上|起步|封顶|为限|为宜|即可|就行|就好|就够|or less|or fewer|max(?:imum|imal)?|como máximo|máximo|au plus|이내|이하|이상|정도|程度)?',re.I)
# 逗号后面正好三位数字的是千分位，不算断句
CLAUSE=re.compile(r'[。；！？;!?\n]|(?<!\d)[,，]|[,，](?!\d{3}(?!\d))|\.(?=\s|$)')
PART=re.compile(r'每\s?(?:[张题段条个页点人份项章节步方篇]|部分|段落|一)|各(?=\s*(?:约|不|最|写|限|用|\d|[一二两三四五六七八九十百]))|各自|'
                r'(?<!含)(?<!括)标题|题目|注释|脚注|摘录|记录|分工|初稿|草稿|复核|检索|开场|反驳|其中|附')
WHOLE=re.compile(r'汇报|总结|最终|全文|报告|成品|定稿|正文|summary|report|informe|resumen|rapport|résumé|Bericht|Zusammenfassung|報告|レポート|要約|보고서|요약',re.I)
OLD=re.compile(r'[这那有读]\s?(?:[了过])?\s?[一两几\d]?\s?[篇份段个]|原[文稿]|以下是|附件|材料|资料|课件')
DIGIT={c:i for i,c in enumerate('零一二三四五六七八九')}|{'〇':0,'两':2}


LATIN='A-Za-zÀ-ÖØ-öø-ÿŒœ'


def number(s):
    """「1,200」「1.5 千」「一千五百」都换成整数。"""
    s=re.sub(r'[,，\s]','',s)
    if s[0].isdigit():
        k={'千':1000,'万':10000}.get(s[-1],1)
        return round(float(s.rstrip('千万'))*k)
    total=part=digit=0
    last=1
    for c in s:
        if c in DIGIT:digit=DIGIT[c]
        elif c=='万':total,part,digit,last=(total+part+digit)*10000,0,0,10000
        else:
            last={'十':10,'百':100,'千':1000}[c]
            part+=(digit or 1)*last
            digit=0
    # 「一千五」是 1500，「一百零五」是 105
    return total+part+digit*(last//10 if last>10 and '零' not in s and '〇' not in s else 1)


def word_limit(task):
    """主人对最终成品的字数要求：(最少, 最多或 None, 单位)。认不出就返回 None。"""
    best=None
    for clause in CLAUSE.split(task):
        if not clause.strip():continue
        for m in LIMIT.finditer(clause):
            a,_,b,unit=m[4],m[5],m[6],m[7]
            unit='词' if re.search('word|词|palabra|mot|W[öo]rt|단어',unit,re.I) else '字符' if re.search('字符|caract|Zeichen',unit,re.I) else '字'
            try:nums=[number(x) for x in (a,b) if x]
            except (ValueError,KeyError):continue
            if not all(20<=n<=20000 for n in nums):continue
            before,after=clause[:m.start()],clause[m.end():].strip(' \t）)」』】.…')
            alone=not before.strip(' \t（(「『【') and not after
            said=re.search(r'字数|篇幅|长度|limit',clause,re.I)
            loose=WHOLE.search(before) and not after and not OLD.search(clause)
            one=re.search(r'[一1]\s?[篇份段]\s*$',before) and not OLD.search(clause)
            if not (m['more'] or m['less'] or m['tail'] or len(nums)==2 or alone or said or loose or one):continue
            if PART.search(clause):continue
            tail=(m['tail'] or '').lower()
            if len(nums)==2:low,high=sorted(nums)
            elif m['more'] or tail in ('以上','起步','이상'):low,high=nums[0],None
            elif m['about'] or tail in ('左右','上下','程度','정도'):low,high=round(nums[0]*.85),round(nums[0]*1.15)
            else:low,high=0,nums[0]
            rank=bool(WHOLE.search(clause))
            if best is None or rank>=best[0]:best=(rank,(low,high,unit))
    return best and best[1]


def split_note(text):
    """汇报末尾「附注：」以后是分工和分歧，不算成品。"""
    parts=re.split(r'(?:^|\n)[\s#>*]*附注\s*\**\s*[:：]\**',text,maxsplit=1)
    return parts[0].strip(),parts[1].strip() if len(parts)>1 else ''


def too_long(limit):
    return bool(limit) and max(limit[0],limit[1] or 0)>LONG[limit[2]]


def count(text,unit='字'):
    """链接不算。汉字、假名、谚文一个算一个，连着的西文或数字算一个。"""
    text=re.sub(r'https?://[^\s<>）】」]+','',text)
    if unit=='字符':return len(re.sub(r'\s','',text))
    words=len(re.findall(rf"[{LATIN}][{LATIN}'’-]*|[가-힣]+",text))
    if unit=='词':return words
    return len(re.findall(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]',text))+len(re.findall(rf"[{LATIN}0-9][{LATIN}0-9.,%'’-]*",text))


# ---------- 出处 ----------

SOURCE=re.compile(r'(?<![A-Za-z])S\s?(\d)(?!\d)')
SPAN=r'\d[\d\s、,，\-–—~～至和及到]*'
PAGE=re.compile(rf'第\s*({SPAN})(?:\s*·\s*OCR)?\s*页|(?<![A-Za-z])pp?\.\s*({SPAN})|(\d+\s*[-–—~～至到]\s*\d+)\s*页')
LABEL=re.compile(r'\[S(\d) 第 (\d+)(?: · OCR)? 页\]')


def pages(text):
    """写法不同的页码换成同一套数字。「11–13」展开成三页。"""
    out=set()
    text=re.sub(r'页\s*([至到\-–—~～])\s*第',r'\1',text)
    for m in PAGE.finditer(text):
        s=m[1] or m[2] or m[3]
        for a,b in re.findall(r'(\d+)(?:\s*[-–—~～至到]\s*(\d+))?',s):
            a,b=int(a),int(b or a)
            out.update(range(a,b+1) if a<=b<a+300 else (a,b))
    return out


def marks(text):
    return {int(n) for n in SOURCE.findall(text)}


def spans(nums):
    """{11,12,13,15} 写回「11–13、15」。"""
    rows=[]
    for n in sorted(nums):
        if rows and n==rows[-1][1]+1:rows[-1][1]=n
        else:rows.append([n,n])
    return '、'.join(str(a) if a==b else f'{a}–{b}' for a,b in rows)


def cites(text,known=None):
    """正文里用到的出处，页码跟着最近的 S 编号。known 是资料里真有的页码，用来剔除期刊页码。"""
    book,free={},pages(text)
    found=list(SOURCE.finditer(text))
    for i,m in enumerate(found):
        end=found[i+1].start() if i+1<len(found) else len(text)
        near=re.split(r'[。；;\n]',text[m.end():min(end,m.end()+40)])[0]
        book.setdefault(int(m[1]),set()).update(pages(near))
    for k,got in book.items():
        free-=got
        if known and got&known:book[k]=got&known
    rows=[f'S{k}'+(f' 第 {spans(v)} 页' if v else '') for k,v in sorted(book.items())]
    if known:free&=known
    elif book:free=set()  # 说不清是哪份的页码，不硬塞进提示
    if free:rows.append(f'第 {spans(free)} 页')
    return rows
