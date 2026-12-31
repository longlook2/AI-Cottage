"""一次请求只去一个官方入口。小屋的进程观察器不参与身份认证。"""
import ctypes
import json
import os
import re
from pathlib import Path
from src.core.child_env import child_environment
import time
from contextlib import suppress
from src.core.cottage import Later

subprocess,tempfile = Later('subprocess'),Later('tempfile')  # 派单时才用

LABEL = {'gpt':'Codex', 'claude':'Claude', 'muse':'Muse', 'gemini':'Gemini'}
MODELS = {'muse':'muse-ember-1.1','gemini':'gemini-3.1-flash-lite'}
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW


class Stopped(Exception):
    """只在这里放允许显示的固定文案，不把服务错误原文传到 UI。"""


class Blob(ctypes.Structure):
    _fields_ = [('size',ctypes.c_uint32),('data',ctypes.c_void_p)]


def protect(raw, decrypt=False):
    """Windows DPAPI 当前用户范围。禁止弹出系统对话框。"""
    buf=ctypes.create_string_buffer(raw)
    src=Blob(len(raw),ctypes.addressof(buf))
    dst=Blob()
    lib=ctypes.windll.crypt32
    fn=lib.CryptUnprotectData if decrypt else lib.CryptProtectData
    try:
        if not fn(ctypes.byref(src),None,None,None,None,1,ctypes.byref(dst)):
            raise Stopped('Windows 无法保护或解锁记录，请检查当前账户。')
        return ctypes.string_at(dst.data,dst.size)
    finally:
        if dst.data:
            ctypes.memset(dst.data,0,dst.size)
            ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dst.data))
        ctypes.memset(buf,0,len(raw))


def seal(path,value):
    """加密存一份。先写到旁边再替换，断电也不会留下半个文件。"""
    raw=protect(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode())
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp')
    temp.write_bytes(raw)
    for delay in (.02,.08,None):
        try:return os.replace(temp,path)
        except PermissionError:  # 杀毒软件偶尔会占住一下
            if delay is None:raise
            time.sleep(delay)


def unseal(path,limit=6000000):
    path=Path(path)
    if path.stat().st_size>limit:raise Stopped('本地记录异常，请检查。')
    for delay in (.02,.1,None):
        try:return json.loads(protect(path.read_bytes(),True))
        except PermissionError:
            if delay is None:raise
            time.sleep(delay)


class Vault:
    def __init__(self,home):
        self.root=Path(home)/'team_private'

    def file(self,name):
        if name not in ('muse','gemini','notion','last'):raise ValueError()
        return self.root/(name+'.bin')

    def save(self,name,value):
        path=self.file(name)
        if value is None:
            path.unlink(missing_ok=True)
            return
        raw=protect(json.dumps(value,ensure_ascii=False).encode())
        self.root.mkdir(exist_ok=True)
        temp=path.with_suffix('.tmp')
        temp.write_bytes(raw)
        os.replace(temp,path)

    def get(self,name):
        path=self.file(name)
        if not path.exists():return None
        if path.stat().st_size>500000:raise Stopped('本地记录异常，请检查。')
        return json.loads(protect(path.read_bytes(),True))

    def set_key(self,who,value):
        if who not in MODELS and who!='notion':raise ValueError()
        if value is not None and (not 16<=len(value)<=1024 or not value.isascii()
                                  or any(not 32<ord(c)<127 for c in value)):
            raise Stopped('请填写完整的 API 密钥，不含空格或换行。')
        self.save(who,value)


def environment():
    # 不继承调用方指定的计费方式、会话 ID、第三方转发地址和其他服务的密钥。
    env=child_environment("cli")
    env.update(NO_COLOR='1',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',DISABLE_AUTOUPDATER='1')
    return env


def find_cli(who):
    """只在安装目录定位程序，避免从任务目录启动同名程序。"""
    local=Path(os.environ['LOCALAPPDATA'])
    if who=='claude':
        standalone=Path.home()/'.local/bin/claude.exe'
        if standalone.is_file():return standalone
        paths=(local/'Claude-Data').glob('claude_*/claude-code/*/*/claude.exe')
        return max(paths,key=lambda f:f.stat().st_mtime,default=None)
    if who!='gpt':raise ValueError()
    # 桌面快捷方式启动的小屋通常没有继承 Codex 应用的 PATH。
    ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    result=subprocess.run([str(ps),'-NoProfile','-NonInteractive','-Command',
        '(Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1).InstallLocation'],
        stdin=subprocess.DEVNULL,capture_output=True,creationflags=NO_WINDOW,timeout=10,
        env=child_environment('system'))
    folder=result.stdout.decode('utf8','ignore').strip()
    if folder and Path(folder).is_absolute():
        exe=Path(folder)/'app/resources/codex.exe'
        if exe.is_file():return exe
    return None


def login(who):
    exe=find_cli(who)
    if not exe:raise Stopped('找不到 '+LABEL[who]+' 的命令行程序。')
    args=['auth','login','--claudeai'] if who=='claude' else ['login']
    subprocess.Popen([str(exe),*args],env=environment(),cwd=Path.home(),
                     creationflags=subprocess.CREATE_NEW_CONSOLE)


def status(who,exe):
    if not exe:return '未找到命令行程序'
    args=['auth','status','--json'] if who=='claude' else ['login','status']
    with tempfile.TemporaryDirectory() as tmp:
        p=subprocess.run([str(exe),*args],cwd=tmp,env=environment(),timeout=15,
                         stdin=subprocess.DEVNULL,capture_output=True,creationflags=NO_WINDOW)
    if who=='claude':
        obj=json.loads(p.stdout or b'{}')
        if not obj.get('loggedIn'):return '需要登录 Claude Code'
        if obj.get('authMethod')!='claude.ai' or obj.get('apiProvider','firstParty')!='firstParty':
            return '请使用 Claude 订阅登录'
    elif b'logged in using chatgpt' not in (p.stdout+p.stderr).lower():
        return '需要使用 ChatGPT 登录'
    return '已登录' if p.returncode==0 else '登录检查失败'


def inspect(vault,roles):
    states,paths={},{}
    for who in roles:
        try:
            if who in MODELS:
                states[who]='已保存 · 未联网验证' if vault.get(who) else '未配置 API 密钥'
            else:
                paths[who]=find_cli(who)
                states[who]=status(who,paths[who])
        except (OSError,ValueError,AttributeError,subprocess.SubprocessError,Stopped):
            states[who]='检查失败，请重新配置'
    return states,paths


def ready(states):
    return all(v in ('已登录','已保存 · 未联网验证') for v in states.values())


def command(who,exe,search=False):
    if search:
        if who!='claude':raise ValueError()
        return [str(exe),'-p','--safe-mode','--tools','WebSearch','--allowedTools','WebSearch',
                '--permission-mode','dontAsk','--strict-mcp-config','--disable-slash-commands',
                '--max-turns','2','--no-session-persistence','--effort','low',
                '--output-format','stream-json','--verbose']
    if who=='claude':
        return [str(exe),'-p','--safe-mode','--tools','','--permission-mode','dontAsk',
                '--strict-mcp-config','--disable-slash-commands','--max-turns','1',
                '--no-session-persistence','--effort','low','--output-format','json']
    if who!='gpt':raise ValueError()
    return [str(exe),'exec','--ephemeral','--ignore-user-config','--no-subagents',
            '--no-read-memories','--web-search','disabled','--sandbox','read-only',
            '--effort','low','--skip-git-repo-check','--disable','shell_tool',
            '--disable','plugins','--disable','apps','--disable','hooks',
            '--disable','computer_use','--json','-']


def parse_cli(who,raw,meter=None):
    if who=='claude':
        obj=json.loads(raw)
        if meter is not None:meter['usage']=obj.get('usage')
        if not obj.get('is_error') and obj.get('subtype')=='success':
            return obj.get('result')
    else:
        answer=None
        for line in raw.splitlines():
            if not line.strip():continue
            obj=json.loads(line)
            event=obj.get('type')
            if event in ('turn.failed','error'):break
            if event=='item.completed':
                item=obj.get('item') or {}
                if item.get('type')=='agent_message':answer=item.get('text')
            if event=='turn.completed':
                if meter is not None:meter['usage']=obj.get('usage')
                if answer:return answer
    raise Stopped(LABEL[who]+' 未返回完整结果，已暂停。')


def cancelled(stop):
    if stop.is_set():raise Stopped('已停止，未继续派单。')


def parse_search(raw,meter):
    """仅信任命令行事件，不把模型声称的搜索当成工具调用。"""
    calls=set()
    sources=set()
    result=None
    for line in raw.splitlines():
        if not line.strip():continue
        obj=json.loads(line)
        kind=obj.get('type')
        if kind=='result':
            result=line
            continue
        if kind not in ('assistant','user'):continue
        for part in obj['message']['content']:
            if not isinstance(part,dict):continue
            if kind=='assistant' and part.get('type')=='tool_use' and part.get('name')=='WebSearch':
                calls.add(part['id'])
            if kind=='user' and part.get('type')=='tool_result' and not part.get('is_error') and part.get('tool_use_id') in calls:
                content=json.dumps([part.get('content'),obj.get('tool_use_result')],ensure_ascii=False)
                sources.update(links(content.replace('\\"','"')))
    if not result:raise Stopped('Claude 检索未返回完整结果，已暂停。')
    answer=parse_cli('claude',result,meter)
    cited=links(answer or '')
    if not cited or not cited.issubset(sources):
        raise Stopped('未核对到 Claude 搜索返回的引用链接，已暂停。请检查搜索权限或关键词。')
    return answer


def links(text):
    return {s.rstrip(').,;，。；）') for s in re.findall(r'https?://[^\s"<>\\\]，。；）]+',text)}


def run_cli(who,exe,prompt,stop,meter=None,search=False):
    with tempfile.TemporaryDirectory() as tmp:
        cancelled(stop)
        with subprocess.Popen(command(who,exe,search),cwd=tmp,env=environment(),creationflags=NO_WINDOW,
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
            data=prompt.encode()
            end=time.monotonic()+150
            try:
                while True:
                    cancelled(stop)
                    if time.monotonic()>end:raise Stopped(LABEL[who]+' 响应超时，已暂停。')
                    try:
                        out,err=p.communicate(data,timeout=.5)
                        break
                    except subprocess.TimeoutExpired:data=None
            finally:
                if p.poll() is None:
                    with suppress(OSError):p.kill()
                    p.wait()
        cancelled(stop)
        if p.returncode:
            detail=(out+err).lower()
            if any(x in detail for x in (b'rate_limit',b'rate limit',b'usage limit',b'quota',b'429')):
                raise Stopped(LABEL[who]+' 触发用量限制，请核对额度。')
            raise Stopped(f'{LABEL[who]} 执行失败（退出码 {p.returncode}），请检查登录、版本和额度。')
        return parse_search(out,meter) if search else parse_cli(who,out,meter)


def run_api(who,key,prompt,stop,bill=None,meter=None):
    import http.client
    if not key:raise Stopped('缺少官方 API 密钥。')
    if who=='muse':
        host,path='api.meta.ai','/v1/chat/completions'
        headers={'Authorization':'Bearer '+key}
        from src.usage.muse_budget import MODELS as meta,OUTPUT
        model=bill['model'] if bill else 'Ember'
        limit=bill.get('limit',OUTPUT) if bill else OUTPUT
        body=dict(model=meta[model],messages=[dict(role='user',content=prompt)],
                  reasoning_effort='minimal' if model=='Ember' else 'low',max_completion_tokens=limit)
    elif who=='gemini':
        host='generativelanguage.googleapis.com'
        path='/v1beta/models/'+MODELS[who]+':generateContent'
        headers={'x-goog-api-key':key}
        body=dict(contents=[dict(parts=[dict(text=prompt)])],
                  generationConfig=dict(maxOutputTokens=1400))
    else:raise ValueError()
    headers['Content-Type']='application/json'
    con=http.client.HTTPSConnection(host,timeout=65)
    try:
        cancelled(stop)
        if bill:bill['sent']=True
        con.request('POST',path,body=json.dumps(body,ensure_ascii=False).encode(),headers=headers)
        response=con.getresponse()
        if response.status!=200:
            if bill and response.status in (400,401,402,403,404,429):bill['sent']=False
            hint={400:'请检查模型及参数',401:'请检查密钥',402:'请到官方平台的账单页设置付款方式',403:'请检查密钥和访问权限',
                  404:'模型不可用',429:'请检查额度或限流'}.get(response.status,'已停止')
            raise Stopped(f'{LABEL[who]} 接口返回 {response.status}，{hint}。')
        raw=response.read(512001)
        if len(raw)>512000:raise Stopped('回复超出容量，已停止。')
    finally:con.close()
    obj=json.loads(raw)
    if bill:bill["usage"]=obj.get("usage")
    if meter is not None and who=='gemini':meter['usage']=obj.get('usageMetadata')
    cancelled(stop)
    if who=='muse':
        item=obj['choices'][0]
        if item.get('finish_reason')=='length':
            if bill:bill['truncated']=True
            raise Stopped(f'Muse 达到 {limit} 个输出 Token 上限，已暂停。续接会重新计费。')
        if item.get('finish_reason')=='stop':return item['message']['content']
    else:
        item=obj['candidates'][0]
        if item.get('finishReason')=='STOP':
            return ''.join(p.get('text','') for p in item['content']['parts'] if not p.get('thought'))
    raise Stopped(LABEL[who]+' 回复不完整，已停止。')


def send(who,prompt,stop,vault,paths,bill=None,meter=None,*,search=False):
    cancelled(stop)
    try:
        if who in MODELS:
            if who=='muse' and not bill:raise Stopped('缺少费用预留。')
            result=run_api(who,vault.get(who),prompt,stop,bill,meter)
        else:
            result=run_cli(who,paths[who],prompt,stop,meter,search)
        cancelled(stop)
        if isinstance(result,str) and result.strip():
            if len(result.strip())>2400:raise Stopped('回复超过 2400 字，已停止转发。')
            return result.strip()
    except Stopped:raise
    except Exception:pass
    raise Stopped(LABEL[who]+' 请求失败或返回格式异常，请核对网络、登录与接口版本。')
