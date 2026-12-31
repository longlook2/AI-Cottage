"""小屋的 Meta API 月预算。按 £0.80/USD 计算，账本单位为十亿分之一英镑。"""
import math
import re
import time
from pathlib import Path
from src.usage.records import load_json,save_json
from src.ui.wharf import uk_time as london
from src.team.team_bridge import Stopped

UNIT=10**9
CAP=3*UNIT
WARN=CAP*4//5
MODELS={'Ember':'muse-ember-1.1','Spark':'muse-spark-1.3'}
# 普通输入、缓存输入（向上取整）、输出
RATE={'Ember':(56,2,280),'Spark':(1000,120,3400)}
OUTPUT=1250
RESUME_OUTPUT=2048


def output_limit(ticket):
    """仅放宽同一单、同一步的手动续接。旧版只记录失败和输出数。"""
    if ticket.next not in ('plan','report','record','judge') or not ticket.usage:return OUTPUT
    last=ticket.usage[-1]
    if last.get('step')!=ticket.next or last.get('who')!='muse':return OUTPUT
    if last.get('status')=='输出截断' or (last.get('status')=='失败' and
            'limit' not in last and last.get('output')==OUTPUT):
        return RESUME_OUTPUT
    return OUTPUT


def important(task):
    return bool(re.search(r'重要|关键决策|高风险|论文|课程[^，。、；\s]{0,4}报告|毕业设计|正式提交|最终审核|复杂项目|架构评审|安全审计|'
                          r'\b(critical|important|thesis|dissertation|high.stakes)\b',task,re.I))


def choose(ticket):
    if important(ticket.task):return 'Spark'
    if re.search('存在分歧|意见冲突|无法达成一致|结论矛盾',ticket.replies.get('review','')):
        return 'Spark'
    return 'Ember'


def price(model,usage):
    try:
        n,m=usage['prompt_tokens'],usage['completion_tokens']
        cached=(usage.get('prompt_tokens_details') or {}).get('cached_tokens',0)
        if any(type(x)!=int or x<0 for x in (n,m,cached)) or cached>n or not n:return None
        a,b,c=RATE[model]
        return (n-cached)*a+cached*b+m*c
    except (KeyError,TypeError,AttributeError):return None


class Budget:
    def __init__(self,home,pounds=3):
        if type(pounds)!=int or not 1<=pounds<=99:raise ValueError("月预算须为 1–99 英镑")
        self.cap=pounds*UNIT
        self.path=Path(home)/'muse_budget.json'
        self.failed=False
        self.book={}
        if self.path.exists():
            raw=load_json(self.path)
            try:
                if not isinstance(raw,dict) or not raw:raise ValueError()
                for k,v in raw.items():
                    if not re.fullmatch(r'\d{4}-\d\d',k) or v['model'] not in MODELS:raise ValueError()
                    if any(type(v[f])!=int or v[f]<0 for f in ('total','day_cost','uncertain','alert')):raise ValueError()
                    if not isinstance(v['day'],str):raise ValueError()
                self.book=raw
            except (ValueError,TypeError,KeyError):self.failed=True

    def row(self):
        day=london(time.time()).date().isoformat()
        key=day[:7]
        row=self.book.setdefault(key,dict(model='Ember',day=day,total=0,day_cost=0,uncertain=0,alert=0))
        if row['day']!=day:row.update(day=day,day_cost=0)
        return row

    def save(self):
        try:save_json(str(self.path),self.book)
        except OSError:
            self.failed=True
            raise Stopped('Muse 账本写入失败，已暂停。')

    def guard(self):
        if self.failed:return 'Muse 账本异常，已暂停。'
        if self.row()['total']>=self.cap:return f'Muse 月预算 £{self.cap//UNIT} 已用完，暂停至伦敦下月。'
        return ''

    def reserve(self,ticket,prompt):
        if self.guard():raise Stopped(self.guard())
        model=choose(ticket)
        row=self.row()
        a,_,c=RATE[model]
        limit=output_limit(ticket)
        hold=(len(prompt.encode())+512)*a+limit*c
        if row['total']+hold>self.cap:
            raise Stopped('Muse 剩余预算不足以预留本次费用，已暂停。')
        row.update(model=model,total=row['total']+hold,day_cost=row['day_cost']+hold,
                   uncertain=row['uncertain']+hold)
        self.save()
        return dict(model=model,row=row,day=row['day'],hold=hold,limit=limit,sent=False,usage=None)

    def settle(self,bill):
        row=bill['row']
        hold=bill['hold']
        cost=price(bill['model'],bill['usage']) if bill['sent'] else 0
        if cost is not None:
            row['total']+=cost-hold
            if bill['day']==row['day']:row['day_cost']+=cost-hold
            row['uncertain']-=hold
        level=2 if row['total']>=self.cap else 1 if row['total']>=self.cap*4//5 else 0
        notify=level>row['alert']
        row['alert']=max(level,row['alert'])
        self.save()
        if notify:
            return ('Muse 月预算已用完，已暂停。' if level==2 else 'Muse 本月已达到 80% 预算。')+self.summary()

    def warning(self):
        return self.failed or self.row()["total"] >= self.cap * 4 // 5

    def left(self):
        """本月预算还剩百分之几。账本坏了就不说。"""
        return None if self.failed else max(0, 100 - -(-self.row()["total"] * 100 // self.cap))

    def today(self):
        return '账本异常' if self.failed else self.money(self.row()['day_cost'])

    @staticmethod
    def money(n):
        """几万分之一镑没有看头，不到一便士就直说。"""
        return '没花钱' if not n else '不到 £0.01' if n*100<UNIT else f'≈£{n/UNIT:.2f}'

    def brief(self):
        """小窗里的一句话。"""
        if self.failed:return '账本异常 · 已暂停'
        r=self.row()
        if r['total']>=self.cap:return '本月预算用完 · 暂停'
        return f"{r['model']} · 本月{self.month()}"

    def month(self):
        if self.failed:return '账本异常'
        r=self.row()
        return self.money(r['total'])+(f'/£{self.cap//UNIT}' if r['total']*100>=UNIT else '')+(' 暂停' if r['total']>=self.cap else ' 预留' if r['uncertain'] else '')

    def summary(self,full=False):
        if self.failed:return '账本异常 · 已暂停'
        r=self.row()
        suffix=' 暂停' if r['total']>=self.cap else ' 预留' if r['uncertain'] else ''
        text=f"{r['model']}  ≈£{r['total']/UNIT:.5f}/£{self.cap//UNIT}{suffix}"
        if full:text+=f"  余 {max(0,self.cap-r['total'])*100//self.cap}%"
        return text
