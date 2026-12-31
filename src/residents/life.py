"""按伦敦日期分册。仅记录小屋活动与角色对白，不接触真实工作日志。"""
from pathlib import Path
import re
from src.usage.records import load_save,save_json
from src.ui.wharf import london
from src.residents.banter import NAMES
from src.residents.promises import LABELS,dialogue

def day(at):
    return london(at).date().isoformat()

def valid(e):
    try:
        return (isinstance(e,dict) and isinstance(e['id'],str) and 0<e['at']<10**10
                and e['kind'] in LABELS and isinstance(e['title'],str)
                and isinstance(e['cast'],list) and 2<=len(e['cast'])<=4
                and all(k in NAMES for k in e['cast']) and e['who'] in e['cast']
                and isinstance(e['said'],list) and len(e['said'])<=10
                and all(k in e['cast'] and isinstance(v,str) for k,v in e['said']))
    except (KeyError,ValueError,TypeError):return False

class Diary:
    def __init__(self,home,history,plans):
        self.path=Path(home)/'life_logs'
        self.failed=False
        self.buffer={}
        self.key=None
        self.rows=[]
        self.version=0
        # 重放用于兼容旧版，也能补回回看落盘后、记日志前意外退出的一段。
        for e in reversed(history):
            if e.get('cut') and not e.get('origin'):continue
            self.record(e,plans)
        for p in plans.items:
            if p.get('missed'):self.change(p,'missed',p['missed'])
            if p.get('cancelled'):self.change(p,'cancelled',p['cancelled'])

    def dates(self,now):
        keys={day(now),*self.buffer}
        try:
            keys.update(f.stem for f in self.path.glob('????-??-??.json')
                        if re.fullmatch(r'\d{4}-\d{2}-\d{2}',f.stem))
        except OSError:self.failed=True
        return sorted(keys,reverse=True)

    def get(self,key):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',key):return []
        if key!=self.key:
            raw=load_save(str(self.path/(key+'.json')))
            self.rows=[e for e in raw if valid(e)] if isinstance(raw,list) else []
            self.key=key
        return sorted([*self.rows,*self.buffer.get(key,[])],key=lambda e:(e['at'],e.get('event')!='missed'),reverse=True)

    def add(self,row):
        if not valid(row):return
        key=day(row['at'])
        current=self.get(key)
        if not any(x['id']==row['id'] for x in current):
            self.buffer.setdefault(key,[]).append(row)
            self.version+=1
        for k in sorted(self.buffer):self.flush(k)  # 前几天没存上的也一起补

    def flush(self,key):
        self.get(key)
        try:
            self.path.mkdir(exist_ok=True)
            merged=[*self.rows,*self.buffer[key]]
            save_json(str(self.path/(key+'.json')),merged)
            self.rows=merged
            self.buffer.pop(key)
            self.failed=bool(self.buffer)
        except OSError:self.failed=True

    def change(self,p,event,at):
        self.add(dict(id=event+'-'+p['id'],at=at,kind=p['kind'],title='原定 '+london(p['due']).strftime('%m/%d %H:%M') if event=='missed' else '取消约定',
                      cast=p['cast'],who=p['cast'][0],said=dialogue(p),event=event,origin='system',
                      due=p['due'],plan=p['id']))

    def record(self,e,plans):
        if not e['said']:return
        linked=next((p for p in plans.items if p['id']==e.get('plan') or
                     (not e.get('plan') and p['at']==e['at'] and set(e['cast'])==set(p['cast']))),None)
        row={k:e[k] for k in ('at','kind','cast','title','said','cut','model','reason','finished','plan',
                               'background','origin','due','missed','intent','prepared','show') if k in e}
        row['id']=e.get('event_id') or str(e['at'])+'-'+e['kind']+'-'+'-'.join(e['cast'])
        if isinstance(e.get('finished'),int) and e['at']<=e['finished']<10**10:
            row.update(started=e['at'],at=e['finished'])
        row['who']=e.get('host',e['said'][0][0])
        row['event']='cut' if e.get('cut') else 'done' if e.get('plan') else 'chat'
        if linked:
            row['due']=linked['due']
            if not e.get('cut') and not e.get('plan'):
                row.update(event='invite',invite=linked['kind'],who=linked['cast'][0])
        self.add(row)
