"""伙伴关系与空闲决策。只在聚会结束和原定活动时间点执行。"""
from itertools import combinations
from pathlib import Path
from src.residents.banter import NAMES
from src.usage.records import load_save,save_json
from src.ui.wharf import london
from src.residents.promises import label

PAIRS=tuple(combinations(NAMES,2))
# 每次见面都积累熟悉度，合作增加默契，守约和为同伴准备东西增加信任。
GAINS={'visit':(4,0,1),'chat':(4,1,0),'photo':(2,2,0),'movie':(3,1,0),
       'game':(1,5,0),'coffee':(3,0,3),'card':(2,3,1),'puzzle':(1,4,1)}
# 地点、准备时间、步骤、出发原因
ROUTES={
    'coffee':(('lounge',139,65),4,('走到咖啡机','磨豆冲泡','把咖啡送到沙发','一起喝咖啡')),
    'puzzle':(('lounge',275,92),3,('去唱片柜','取出拼图盒','把拼图带到桌边','拼出码头')),
    'movie':(('lounge',275,92),3,('走到唱片柜','挑选影片','带回放映碟','看电影')),
}
def key(pair):
    return '-'.join(sorted(pair))


class Bonds:
    """每对只留最近 40 场的证据。启动时按事件 ID 补齐中途退出前的漏记。"""
    def __init__(self,home,history,diary=None):
        self.path=Path(home)/'bonds.json'
        data=load_save(self.path)
        self.rows={}
        self.failed=False
        for pair in PAIRS:
            k=key(pair)
            raw=data.get(k) if isinstance(data,dict) else None
            self.rows[k]=[e for e in raw[:40] if self.valid(e)] if isinstance(raw,list) else []
        changed=False
        if not data and diary and history:
            # 首次升级从最近七本日志导入。回看与日志有重叠，按同一事件编号去重。
            for date in reversed(diary.dates(history[0]['at'])[:7]):
                for row in reversed(diary.get(date)):
                    if row.get('event') not in ('chat','invite','done') or row.get('cut'):continue
                    changed=self.record(dict(row,event_id=row['id']),flush=False) or changed
        for entry in reversed(history):
            changed=self.record(entry,flush=False) or changed
        if changed:self.save()

    @staticmethod
    def valid(e):
        return (isinstance(e,dict) and isinstance(e.get('id'),str)
                and isinstance(e.get('kind'),str) and e['kind'] in GAINS
                and isinstance(e.get('at'),int) and 0<e['at']<10**10)

    def save(self):
        try:
            save_json(str(self.path),self.rows)
            self.failed=False
        except OSError:self.failed=True

    def record(self,e,flush=True):
        if e.get('cut') or e['kind'] not in GAINS:return False
        row=dict(id=e.get('event_id') or str(e['at'])+'-'+e['kind']+'-'+'-'.join(e['cast']),
                 at=e.get('finished') or e['at'],kind=e['kind'],kept=bool(e.get('plan')),
                 prepared=bool(e.get('prepared')),count=len(e['cast']))
        if not self.valid(row):return False
        changed=False
        for duo in combinations(dict.fromkeys(e['cast']),2):
            rows=self.rows[key(duo)]
            if any(r['id']==row['id'] for r in rows):continue
            rows.insert(0,row)
            del rows[40:]
            changed=True
        if flush and (changed or self.failed):self.save()
        return changed

    def scores(self,pair):
        f=t=c=0
        for r in self.rows[key(pair)]:
            a,b,d=GAINS[r['kind']]
            f+=a
            c+=b
            t+=d+6*bool(r.get('kept'))+2*bool(r.get('prepared'))
        return tuple(min(100,v) for v in (f,c,t))

    def stage(self,pair):
        f,c,t=self.scores(pair)
        if t>=18 and f>=25:return '知心好友'
        if c>=15:return '默契搭档'
        if f>=10:return '老朋友'
        return '刚认识' if f else '初见'

    def weight(self,pair,kind):
        f,c,t=self.scores(pair)
        affinity=c if kind in ('game','puzzle') else t if kind in ROUTES else f
        return 1+min(.65,(affinity+.15*(c+t+f))/100)

    @staticmethod
    def activity(row):
        n=row.get('count',2)
        return label(row['kind'],range(n if n in (3,4) else 2))

    def hint(self,cast):
        if len(cast)!=2:return ''
        rows=self.rows[key(cast)]
        if not rows:return ''
        last=rows[0]
        return '两人是'+self.stage(cast)+'，上次'+('如约' if last.get('kept') else '')+'参加了'+self.activity(last)+'。'


def evening(now):
    """傍晚五点到凌晨五点，适合看电影。"""
    hour=london(now).hour
    return hour>=17 or hour<5


def intention(history,h,now,film=None):
    """只替换部分普通聚会。给多人聊天和邀约留出机会，也不重复上一项活动。film 是现在能不能放电影，不给就自己看。"""
    theatre=getattr(h,'theatre',None)
    if film is None:film=theatre.free(now) if theatre else evening(now)
    recent=[r for r in history if not r.get('cut')]
    if h.cue in ('class','soon') or any(e.get('prepared') for e in recent[:3]):return None
    hour=london(now).hour
    choices=[]
    if any(m.done>now for m in h.people.values()):
        choices.append(('coffee','有人刚忙完，送杯咖啡'))
    if film and (hour>=19 or hour<5):
        choices.append(('movie','天黑了，放一场电影'))
    if h.cue=='cold' or hour<11:
        choices.append(('coffee','天凉或刚起床，喝点热的'))
    ago=[r['kind'] for r in recent]  # 拼图和咖啡轮着来，很久没做的先做
    choices.extend(sorted([('puzzle','一起动手拼出窗外的河岸'),('coffee','给伙伴留一杯咖啡')],
                          key=lambda c:-(ago.index(c[0]) if c[0] in ago else len(ago))))
    if film:choices.append(('movie','在沙发上看一场电影'))
    last={r['kind'] for r in recent[:2]}
    if theatre and film:last.discard('movie')  # 每晚都有新一集，昨晚看过今晚也接着看
    return next((c for c in choices if c[0] not in last),None)
