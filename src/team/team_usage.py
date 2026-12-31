"""从本次响应提取计数。只存数值、步骤和固定标签，不记录响应原文或账号。"""
from math import ceil
from src.usage.muse_budget import price, UNIT
from src.team.team import STEPS
from src.team.team_bridge import LABEL, MODELS
from src.ui.wharf import london


FREE='走订阅，没用收费接口'
WORDS={'输出截断':'没写完，到了长度上限'}  # 存盘用旧词，给主人看时换成大白话


def count(value):
    return value if type(value) is int and value >= 0 else None


def receipt(step, who, meter, bill, status):
    """费用单位和 Muse 账本一致。CLI 的 API 等价价格不代表套餐扣款。"""
    u=(bill or meter).get('usage')
    u=u if isinstance(u,dict) else {}
    cost=hold=read=write=None
    model=''
    if who=='muse':
        model=bill['model']
        if bill.get('truncated'):status='输出截断'
        n,m=count(u.get('prompt_tokens')),count(u.get('completion_tokens'))
        info=u.get('prompt_tokens_details')
        if isinstance(info,dict):read=count(info.get('cached_tokens'))
        cost=price(model,u) if bill['sent'] else None
        if bill['sent'] and cost is None:hold=bill['hold']
    elif who=='gemini':
        model=MODELS[who]
        n=count(u.get('promptTokenCount'))
        m=count(u.get('candidatesTokenCount'))
        thoughts=count(u.get('thoughtsTokenCount',0))
        m=m+thoughts if None not in (m,thoughts) else None
        cache=count(u.get('cachedContentTokenCount',0))
        read=count(u.get('cachedContentTokenCount'))
        # Google 标准文本每百万 token $0.25 / $0.025 / $1.50，£0.80/USD
        if model=='gemini-3.1-flash-lite' and None not in (n,m,cache) and cache<=n:
            cost=(n-cache)*200+cache*20+m*1200
    else:
        n,m=count(u.get('input_tokens')),count(u.get('output_tokens'))
        read=count(u.get('cached_input_tokens'))
        if who=='claude':
            read=count(u.get('cache_read_input_tokens'))
            write=count(u.get('cache_creation_input_tokens'))
            parts=[n,count(u.get('cache_creation_input_tokens',0)),count(u.get('cache_read_input_tokens',0))]
            n=sum(parts) if None not in parts else None
    if n is None or (read is not None and read>n):read=None
    return dict(step=step,who=who,status=status,model=model,at=meter['at'],limit=bill.get('limit') if bill else None,
                elapsed_ms=meter['elapsed_ms'],input=n,output=m,read=read,write=write,cost=cost,hold=hold)


def total(rows,key):
    values=[r.get(key) for r in rows]
    return sum(values) if None not in values else None


def cache_stats(rows):
    n,read=total(rows,'input'),total(rows,'read')
    if read is None or n is None:
        line='其中复用 —   新读 —'
    else:
        ratio=f' ({read/n:.1%})' if n else ''
        line=f'其中复用 {read:,}{ratio}   新读 {n-read:,}'
    claude=[r for r in rows if r['who']=='claude']
    if claude:
        made=total(claude,'write')
        line+='   Claude 留着下次复用 '+('—' if made is None else f'{made:,}')
    return line


def money(n,exact=False):
    """总数写到万分之一镑就够，每一步才写准数。"""
    return '没花钱' if not n else f'约 £{n/UNIT:.7f}' if exact else '不到 £0.0001' if 0<n*10000<UNIT else f'约 £{n/UNIT:.4f}'


def fee(rows,short=False,exact=False):
    """short 给只有一行的地方用，拿不准的只说有几次。"""
    api=[r for r in rows if r['who'] in ('muse','gemini')]
    if not api:return FREE
    amount=sum(r['cost'] or 0 for r in api)
    hold=sum(r['hold'] or 0 for r in api)
    parts=[]
    unsure=sum(r['cost'] is None for r in api)
    if any(r['cost'] is not None for r in api):parts.append(money(amount,exact))
    if short and unsure:return '，'.join([*parts,f'{unsure} 次费用没算准'])
    if hold:parts.append(('最多再加' if parts else '最多')+(f' £{hold/UNIT:.7f}（预留）' if exact else f' £{ceil(hold*10000/UNIT)/10000:.4f}（预留）'))
    if n:=sum(r['cost'] is None and not r['hold'] for r in api):parts.append(f'{n} 次费用不清楚')
    return '，'.join(parts)


def stats(rows,exact=False):
    def tokens(k):
        n=total(rows,k)
        return '—' if n is None else f'{n:,}'
    return (f"输入 {tokens('input')}   输出 {tokens('output')}   "
            f"{total(rows,'elapsed_ms')/1000:.2f} 秒   {fee(rows,exact=exact)}")


def details(rows):
    if not rows:return '这一单还没有用量。每做完一步记一次，以前的旧任务没有记。'
    lines=[london(rows[0]['at']).strftime('%Y-%m-%d %H:%M:%S  %Z')+
           f'    ·    共调用 {len(rows)} 次    ·    {fee(rows)}',
           '数字都是 token，AI 按它计字。输入是读的，输出是写的。',
           '复用是读过的内容再用一遍，便宜很多。新读是头一次读。',
           '写着 — 的，是对方没把数字给全。']
    subs=[r for r in rows if r['who'] in ('gpt','claude')]
    if subs:lines.append('Codex 和 Claude 合计   '+cache_stats(subs))
    for who,name in LABEL.items():
        group=[r for r in rows if r['who']==who]
        lines.append(f'{name} · {len(group)} 次   '+(stats(group) if group else '没有调用'))
        if group:lines.append('       '+cache_stats(group))
    lines.extend(['','每一步'])
    for i,r in enumerate(rows,1):
        lines.append(f"{i:02}   {' '.join(filter(None,(LABEL[r['who']],r['model'])))} · {STEPS.get(r['step'],r['step'])}  /  {WORDS.get(r['status'],r['status'])}")
        lines.append('       '+stats([r],True))
        lines.append('       '+cache_stats([r]))
    lines.extend(['','Codex 和 Claude 用的是订阅，从这里看不出一单占了额度的百分之几。',
                  'Gemini 和 Muse 按量收费，这里按 1 美元 = £0.80 估算。Gemini 有免费额度，实际可能不收钱。',
                  '预留是对方没给用量，先按最多的算，不等于已经扣了。费用不清楚是连最多多少也没法算。',
                  '最后以平台账单为准。只有 Muse 算进所设月预算。'])
    return '\n'.join(lines)
