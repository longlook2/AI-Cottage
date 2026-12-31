"""一次性资料选择。外部链接只解析 ID，不向用户指定的主机发认证信息。"""
import http.client
import json
from pathlib import Path
import re
import subprocess
from src.core.child_env import child_environment
import sys
import time
from urllib.parse import urlsplit, urlencode
from src.team.team_bridge import NO_WINDOW, Stopped, cancelled


def read_pdf(path, pages, lang, stop):
    if Path(path).stat().st_size>64*1024**2:raise Stopped('PDF 超过 64 MB，请先拆分。')
    match=re.fullmatch(r'(\d{1,5})(?:\s*[-–]\s*(\d{1,5}))?',pages.strip() or '1-0')
    if not match:raise Stopped('页码请填 3 或 3-12，留空表示全部。')
    first,last=map(int,(match[1],match[2] or match[1]))
    if first<1 or (pages.strip() and last<first):raise Stopped('请检查页码范围。')
    args=[sys.executable,'-I','-B','-X','utf8',str(Path(__file__).with_name('team_pdf.py'))]
    with subprocess.Popen(args,env=child_environment("pdf"),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          creationflags=NO_WINDOW) as proc:
        try:
            data=json.dumps([str(path),first,last,lang]).encode()
            end=time.monotonic()+75
            while True:
                cancelled(stop)
                if time.monotonic()>end:raise Stopped('PDF 处理超时，请减少页数。')
                try:
                    result,_=proc.communicate(data,timeout=.4)
                    break
                except subprocess.TimeoutExpired:data=None
        finally:
            if proc.poll() is None:proc.kill()
    if proc.returncode or not result:raise Stopped('PDF 读取失败，请检查文件或减少页数。')
    rows,note=json.loads(result)
    if not rows:raise Stopped((note or '没有可用文字')+' 请检查 OCR 设置。')
    return Path(path).name, [('第 '+n+' 页',s) for n,s in rows],note


def fetch(host,path,headers,body=None):
    conn=http.client.HTTPSConnection(host,timeout=15)
    try:
        conn.request('GET' if body is None else 'POST',path,
                     body=None if body is None else json.dumps(body).encode(),headers=headers)
        resp=conn.getresponse()
        if resp.status!=200:
            hint={401:'请重新配置凭据',403:'没有读取权限',404:'检查页面链接和授权范围',
                  429:'请求受限，请稍后手动重试'}.get(resp.status,'请检查请求')
            raise Stopped(f'{host} 返回 {resp.status}，{hint}。')
        raw=resp.read(4000001)
        if len(raw)>4000000:raise Stopped('资料过大，请缩小范围。')
        return json.loads(raw)
    finally:conn.close()


def notion_id(link):
    path=urlsplit(link.strip()).path.rstrip('/').split('/')[-1]
    m=re.search(r'([0-9a-f]{8}-?(?:[0-9a-f]{4}-?){3}[0-9a-f]{12})$',path,re.I)
    if not m:raise Stopped('请粘贴 Notion 页面或数据库的链接或 ID。')
    return m[1].replace('-','')


def rich(parts):
    return ''.join(p.get('plain_text','') for p in parts or [])


def properties(page):
    out=[]
    for name,prop in page.get('properties',{}).items():
        kind=prop.get('type')
        val=prop.get(kind)
        if val is None:continue
        if kind in ('title','rich_text'):value=rich(val)
        elif kind in ('select','status'):value=val.get('name')
        elif kind=='multi_select':value=', '.join(p['name'] for p in val)
        elif kind=='date':value=' – '.join(x for x in (val.get('start'),val.get('end')) if x)
        elif kind in ('number','checkbox'):value=str(val)
        else:continue
        if value:out.append(name+' = '+value)
    return ' | '.join(out)


def notion(vault,link,kind,stop):
    ident=notion_id(link)
    key=vault.get('notion')
    if not key:raise Stopped('请在接口设置中保存 Notion 只读连接密钥。')
    headers={'Authorization':'Bearer '+key,'Notion-Version':'2026-12-01','Content-Type':'application/json'}
    rows=[]
    warnings=set()
    calls=0
    def get(path,body=None):
        nonlocal calls
        if calls:stop.wait(.36)
        cancelled(stop)
        calls+=1
        if calls>18:raise Stopped('Notion 内容层级过多，请选择更小的页面。')
        return fetch('api.notion.com','/v1/'+path,headers,body)

    def listing(path,post=False):
        cursor=None
        for _ in range(3):
            params={'page_size':100}
            if cursor:params['start_cursor']=cursor
            obj=get(path,params) if post else get(path+'?'+urlencode(params))
            yield from obj['results']
            if not obj.get('has_more'):return
            cursor=obj['next_cursor']
        warnings.add('列表只读前 300 项')

    def blocks(parent,depth):
        for b in listing('blocks/'+parent+'/children'):
            typ=b['type']
            value=b.get(typ,{})
            text=rich(value.get('rich_text'))
            if typ=='table_row':text=' | '.join(map(rich,value['cells']))
            if typ=='to_do':text=('已完成 ' if value.get('checked') else '待办 ')+text
            if typ in ('child_page','child_database','link_to_page','synced_block'):
                warnings.add('子页面、关联及同步块未展开')
                continue
            if text:rows.append(('块 '+str(len(rows)+1),text))
            if b.get('has_children'):
                if depth<4:blocks(notion_id(b['id']),depth+1)
                else:warnings.add('超过 4 层的嵌套未展开')

    if kind=='页面':
        page=get('pages/'+ident)
        title=properties(page)
        if title:rows.append(('属性',title))
        blocks(ident,0)
    else:
        ids=[ident]
        if kind=='数据库':
            ids=[notion_id(x['id']) for x in get('databases/'+ident).get('data_sources',[])]
            if len(ids)!=1:raise Stopped('数据库含多个数据源或没有可读源，请选「数据源」并填指定源 ID。')
        for page in listing('data_sources/'+ids[0]+'/query',True):
            text=properties(page)
            if text:rows.append(('条目 '+str(len(rows)+1),text))
    if not rows:raise Stopped('未找到可读文字，请检查类型和授权。')
    if sum(len(text) for _,text in rows)>500000:raise Stopped('内容超过 50 万字，请缩小资料范围。')
    return 'Notion '+kind+' · '+ident[-6:],rows,'，'.join(sorted(warnings))


def select(items,task,limit=12000):
    """按来源公平分配摘录，优先命中任务关键词、截止日期与评分要求。"""
    if not items:return ''
    terms=set(re.findall(r'(?=([\u4e00-\u9fff]{2}))',task[:2400]))
    terms.update(re.findall('[a-z0-9]{3,}',task[:2400].lower()))
    terms.update(('截止','评分','要求','deadline','rubric','assessment','criteria'))
    def score(pair):
        s=pair[1].lower()
        if len(terms)<100:return -sum(term in s for term in terms)
        words=set(re.findall(r'[a-z0-9]{3,}',s))
        words.update(re.findall(r'(?=([\u4e00-\u9fff]{2}))',s))
        return -len(words & terms)
    groups=[]
    for i,(_,rows,_) in enumerate(items,1):
        chunks=[]
        for label,text in rows:
            clean=' '.join(text.split())
            for j in range(0,len(clean),550):
                chunks.append((f'[S{i} {label}] ',clean[j:j+550]))
        if limit:chunks.sort(key=score)
        group='\n'.join(label+s for label,s in chunks)
        if limit:
            cap=limit//len(items)-1
            if len(group)>cap:group=group[:cap-5]+' …'
        groups.append(group)
    return '\n'.join(groups)
