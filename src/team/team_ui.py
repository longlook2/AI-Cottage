"""团队窗口。授权仅保存在当前窗口内，界面线程是唯一能推进派单的地方。"""
import queue
from src.core import cottage
import re
import time
import threading
import tkinter as tk
from src.i18n.translations import tr, face, language, phrase, LANGUAGES, snug
from tkinter import messagebox,filedialog,ttk
import webbrowser

from src.i18n import audit_words
from src.team import team_bridge as bridge
from src.team import team_usage as usage
from src.team import team_sources as sources
from src.team import team_repair
from src.usage.muse_budget import Budget,choose,output_limit,OUTPUT,RATE,UNIT
from src.team.team_bridge import LABEL,Stopped
from src.team.team import Ticket,STEPS,NORMAL,KINDS,blocked,MAX_TASK,options,recommend,five_hour_limit
from src.ui.pocket import ACCENT
from src.team.team_check import LONG,too_long

BG='#151625'
CARD='#23263b'
BUTTON='#333650'
TEXT='#fff6e8'
SOFT='#bfc3da'
MINT='#89e5c8'
GOLD='#ffcf91'
PINK='#ffada6'
LINKS={'muse':'https://dev.meta.ai/docs/authentication','gemini':'https://aistudio.google.com/apikey',
       'notion':'https://www.notion.so/my-integrations'}


HINTS={'':'','debate':'写一个说法，正方支持，反方反对。写「A 还是 B」，正方主张 A，反方主张 B。',
       'quiz':'Claude 看书出题，Codex 逐题追问。最多 8 题，收到就进卡片盒。'}
FLOW=dict(plan='分工',consult='独立补充',draft='起草',review='复核',revise='修订',report='汇报',
          pro='正方',con='反方',fact='证据',pro2='正方反驳',con2='反方反驳',judge='总结')


class Desk:
    def __init__(self,app):
        self.a=app
        self.budget=app.budget if isinstance(app.budget,Budget) else Budget(app.home)
        self.vault=bridge.Vault(app.home)
        self.ticket=self.top=self.worker=self.token=None
        self.states={}
        self.message=''
        self.running=False
        self.repairing=False
        self.paid=False
        self.step=None
        self.paths={}
        self.page=0
        self.draft=''
        self.lead='auto'
        self.clear_material()
        self.kind=self.book=''
        self.gemini=False
        self.required=False
        self.receipt_index=None
        self.stored=''
        self.return_ok=True
        self.saver=True
        self.unread=False
        try:
            saved=self.vault.get('last')
            if saved:
                self.ticket=Ticket(**saved)
                if self.ticket.repair_status:self.receipt_index="audit"
                self.page=1
        except Exception:
            self.message='无法读取上次交接。请检查 Windows 账户，或在记录页清除。'

    @property
    def actor(self):
        if self.running and self.step:return self.ticket.who(self.step)

    @property
    def badge(self):
        if self.actor:return LABEL[self.actor]+' · '+STEPS[self.step]
        if self.running:return '检查协作接口'
        if self.unread:return '团队汇报已到' if self.ticket and not self.ticket.next else '团队暂停 · 待交接'
        return ''

    def reason(self):
        if getattr(self.a,"monitor",True) is False:return f"为保护额度，派单前请在{cottage.settings_entry()}启用本机用量读取。"
        return blocked(self.a.data,self.a.zero)

    def refresh(self):
        self.a.facts=None
        if self.a.data:
            self.a.direct()
            self.a.show()
        if self.top:self.draw()

    def save_ticket(self):
        self.vault.save('last',self.ticket.data() if self.ticket else None)

    @property
    def chinese(self):
        return language(self.a)=='zh'

    def say(self,text,**slots):
        """确认框里的长句。代码里写英文，界面是别的语言时换过去。"""
        return phrase(language(self.a),text,**slots)

    def terms(self,ticket,jobs,roles,continuing):
        """确认框的外文版。发给谁、几次、花不花钱，要和中文版说得一样全。"""
        t,say=lambda s:tr(self.a,s),self.say
        rows=[say('The task and the earlier replies it needs will go to these services, {n} requests at most.',n=len(jobs)),'',
              '  ·  '.join(f'{LABEL[r]} × {sum(ticket.who(k)==r for k in jobs)}' for r in roles),
              t(recommend(self.a.data,ticket.lead,ticket.task)[2])]
        if ticket.query:
            rows.append(say('Literature search · Gemini reports, Muse records.'))
            if 'search' in jobs:rows+=[say('Claude may use WebSearch, possibly several requests, with only these public keywords:'),ticket.query]
        if ticket.sources:
            rows.append(say('{n} source(s) attached, sent by step: {steps}',n=len(ticket.names),steps=', '.join(
                say('{who} {n} chars',who=LABEL[ticket.who(k)],n=len(ticket.sources[ticket.who(k)])) for k in jobs if ticket.material(k))))
            rows.append(say('Earlier replies may quote them, so others can see parts. Sources are kept encrypted on this PC with the latest handover.'))
        if continuing and output_limit(ticket)>OUTPUT:
            limit=output_limit(ticket)
            rows.append(say('The last reply hit its length limit. This step allows {limit} tokens, up to about £{cost} of output, plus input.',
                            limit=limit,cost=f'{limit*RATE[choose(ticket)][2]/UNIT:.6f}'))
        if ticket.limit:
            low,high,unit=ticket.limit
            size=', '.join(x for x in (say('at least {n}',n=low) if low else '',say('at most {n}',n=high) if high else '') if x)
            size+=' '+(say('characters') if unit=='字' else say('words'))
            rows.append(say('You asked for {size}. One step writes about {n}, so only the key parts fit. Split long texts.',size=size,n=LONG[unit]) if too_long(ticket.limit)
                        else say('Length of the final summary · {size}' if ticket.kind else 'Length of the final report · {size}',size=size))
        if ticket.kind:rows.append(say('Order · {steps}',steps=' → '.join(LABEL[ticket.who(k)]+' '+t(STEPS[k]) for k in jobs)))
        rows.append((t(KINDS[ticket.kind]) if ticket.kind else t('省额度') if ticket.saver else t('标准模式'))
                    +' · '+(say('one revision if needed') if 'revise' in jobs and 'review' in jobs else say('no extra revision')))
        if ticket.kind!='quiz':
            rows.append(f'Gemini · {t(ticket.mode)}   /   '+(say('Muse expects to use {model}.',model=choose(ticket)) if ticket.kind else
                        say('Muse expects to use {model}, or Spark if reviewers disagree.',model=choose(ticket))))
            rows.append(say('This month · {sum}',sum=t(self.budget.summary(True))))
        rows.append(say('Results are written in {language}.',language=LANGUAGES[ticket.speech]))
        rows+=['',say('Codex and Claude Code use your plan quota. Meta and Google APIs may charge separately. A request limit is not a cost limit.'),'',
               say('Continues from "{step}". Steps sent without a reply may be charged again.',step=t(STEPS[ticket.next])) if continuing else
               say('Results go to Books. Only the latest unfinished handover is kept, plus usage for the last 30 tasks.'),
               say('Closing the Team window stops further steps. Turn on team mode for this task only?')]
        return '\n'.join(rows)

    def ask(self,ticket,continuing=False):
        if self.worker or self.running or not self.top or not ticket.next:return
        if not continuing and self.ticket and self.ticket.next:
            if not messagebox.askyesno(tr(self.a,'已有待交接任务'),tr(self.a,'新任务将替换未完成的交接。仍要新建吗？'),parent=self.top,default='no'):return
        # 抽问单没有 Muse，她的预算用完不该拦住它。
        deny=self.reason() or 'muse' in ticket.roles() and self.budget.guard()
        if deny:
            self.message=deny
            return self.draw()
        jobs=ticket.pending()
        roles=list(dict.fromkeys(ticket.who(k) for k in jobs))
        counts='  ·  '.join(f'{LABEL[r]} × {sum(ticket.who(k)==r for k in jobs)}' for r in roles)
        counts+='\n'+recommend(self.a.data,ticket.lead,ticket.task)[2]
        if ticket.query:
            counts+='\n文献流程 · Gemini 汇报，Muse 记录。'
            if 'search' in jobs:
                counts+='\nClaude 可使用 WebSearch（内部可能多次请求），仅提供下列公开主题：\n'+ticket.query
        if ticket.sources:
            counts+='\n本单附带 '+str(len(ticket.names))+' 份资料，按步骤发送：'+ '、'.join(
                f'{LABEL[ticket.who(k)]} {len(ticket.sources[ticket.who(k)])} 字' for k in jobs if ticket.material(k))
            counts+='\n前序回复可能包含引文，其他参与方也能看到。资料会随最近交接在本机加密保存。'
        if continuing and output_limit(ticket)>OUTPUT:
            limit=output_limit(ticket)
            cap=limit*RATE[choose(ticket)][2]/UNIT
            counts+=f'\n上次触及输出上限。本步续接上限 {limit} Token，输出最多约 £{cap:.6f}，输入另计。'
        if ticket.limit:
            low,high,unit=ticket.limit
            n='、'.join(x for x in (f'至少 {low}' if low else '',f'最多 {high}' if high else '') if x)
            counts+=(f'\n要求的篇幅（{n} {unit}）一次写不完，单步约 {LONG[unit]} {unit}。这次只写最要紧的部分，长文请分段。' if too_long(ticket.limit)
                     else f'\n字数要求 · 最终{"总结" if ticket.kind else "汇报"}{n} {unit}。')
        if ticket.kind:
            counts+='\n顺序 · '+' → '.join(LABEL[ticket.who(k)]+' '+STEPS[k] for k in jobs)
        body=('将把任务与所需的前序答复发给以下服务，本次最多发起 '+str(len(jobs))+' 次协作请求。\n\n'
              +counts+'\n'+(KINDS[ticket.kind] if ticket.kind else '智能省额度' if ticket.saver else '标准模式')
              +(' · 可按需回派一次' if 'revise' in jobs and 'review' in jobs else ' · 不追加回派')
              +('' if ticket.kind=='quiz' else '\nGemini · '+ticket.mode+'   /   Muse 预计使用 '+choose(ticket)
                +('。' if ticket.kind else '，复核出现分歧时可升级 Spark。')+'\n本月 '+self.budget.summary(True))+'\n\nCodex 和 Claude Code 会消耗账户额度。Meta 和 Google 的 API 可能另行收费。'
              '次数上限不等于费用上限。\n\n'+('将从「'+STEPS[ticket.next]+'」继续，已发出但未收到回复的步骤可能重复计费。' if continuing else
              '做完自动收进成果书架。未完成的交接只保留最近一份，另留最近 30 单用量。')+
              '\n关闭团队窗口会停止后续派单。确认仅开启这一次？')
        if not self.chinese:body=self.terms(ticket,jobs,roles,continuing)
        if not messagebox.askyesno(tr(self.a,'确认本次协作'),body,parent=self.top,default='no'):return
        if self.running or self.worker or not self.top:return
        paid=False
        if not self.reason() and 'gpt' in roles and five_hour_limit(self.a.data):
            n=sum(ticket.who(k)=='gpt' for k in jobs)
            note=('Codex 5 小时套餐额度已用完。\n\n'
                  f'仅允许本次协作剩余的 Codex 请求使用付费额度吗？最多 {n} 次。\n'
                  '小屋无法核实余额和扣费金额，实际能否使用及扣费由 OpenAI 决定。不会购买额度。\n\n'
                  '选「否」不派单。续接需重新确认，每周额度用完仍会暂停。')
            if not self.chinese:
                note=self.say('The Codex 5-hour plan quota is used up.\n\n'
                              'Allow only the remaining Codex requests in this task to use paid credits? {n} at most.\n'
                              'The cottage cannot check your balance or the charge. OpenAI decides whether credits apply and what they cost. Nothing is purchased.\n\n'
                              'Choose No to send nothing. Resuming asks again, and a used-up weekly quota still pauses the task.',n=n)
            paid=messagebox.askyesno(tr(self.a,'确认使用付费额度'),note,parent=self.top,default='no')
            if self.running or self.worker or not self.top:return
            if not paid:
                self.message='未授权使用付费额度，未派单。可以等 5 小时额度重置后再开启。'
                return self.draw()
        if self.reason():
            self.message=self.reason()
            return self.draw()
        self.paid=paid
        self.running=True
        self.unread=False
        self.message='正在检查登录与密钥，尚未发送任务…'
        self.background(lambda:bridge.inspect(self.vault,roles),
                        lambda value:self.checked(value,ticket))
        self.refresh()

    def checked(self,value,ticket):
        states,self.paths=value
        self.states.update(states)
        if set(states)!=set(ticket.roles()) or not bridge.ready(states):
            self.page=2
            missing='、'.join(LABEL[k] for k in ticket.roles() if not bridge.ready({k:states.get(k)}))
            return self.finish(missing+' 尚未就绪。没有发送任务，配置后请手动开启。',False)
        old=self.ticket
        if old and old is not ticket:
            ticket.history=([old.usage] if old.usage else [])+old.history
            ticket.history=ticket.history[:29]
        self.ticket=ticket
        try:self.save_ticket()
        except Exception:
            self.ticket=old
            return self.finish('无法保存加密交接，未发送任务。',False)
        self.editor=None
        self.draft=''
        self.clear_material()
        self.lead='auto'
        self.gemini=self.required=False
        self.kind=self.book=''
        self.receipt_index=None
        self.page=1
        self.dispatch()

    def repair_checkpoint(self, note):
        # 先落盘再发起请求。存档无授权标志，重开只展示状态。
        self.ticket.repair_status=time.strftime('%Y-%m-%d %H:%M:%S 本机 · ')+note[:300]
        try:self.save_ticket()
        except Exception:return False
        return True

    def repair(self):
        """独立的一次授权。不进入原单路由，停止、失败和重开都不能自动派单。"""
        t=self.ticket
        if (self.worker or self.running or not self.top or self.page!=1 or self.receipt_index!='audit'
                or not t or t.next or not t.check()):return
        if deny:=self.reason():
            self.message=deny
            return self.draw()
        msg=team_repair.prompt(t)
        code=language(self.a)
        say=lambda zh,en,**n:zh.format(**n) if code=='zh' else phrase(code,en,**n)
        lines=[say('只请 Claude 返工 1 次，处理 {n} 项「需修改」。','Ask Claude for 1 revision to fix {n} issue(s).',n=len(t.check())),
               say('发送原要求、当前正文、错误清单和必要的出处标记或链接，含指令共 {n} 字符。不重发附件，不联网检索，不调用其他成员。',
                   'Sends the task, current text, issue list and any source labels or links needed, {n} characters in all. No attachments, no web search, no other members.',n=len(msg)),
               say('会消耗 Claude 额度，即使修改未被采用也可能计费。本机自动复验，保留原稿，不自动重试。',
                   'This uses your Claude quota, even if the revision is not adopted. It is checked on this PC, the original is kept, and nothing is retried.'),
               say('确认这一次返工吗？','Go ahead with this one revision?')]
        if '结果未知' in t.repair_status:
            lines.insert(0,say('上次请求结果未知，重复返工可能再次扣费。','The result of the last request is unknown. Asking again may be charged twice.'))
        text='\n\n'.join(lines)
        if not messagebox.askyesno(tr(self.a,'确认 Claude 返工'),text,parent=self.top,default='no'):return
        if self.worker or self.running or not self.top or self.ticket is not t:return
        if not self.repair_checkpoint('已确认，登录检查未完成，未派单。'):
            self.message='无法保存返工状态，未派单。'
            return self.draw()
        self.repairing=True
        if deny:=self.reason():return self.finish(deny+' 未派单。',False)
        self.running=True
        self.paid=self.unread=False
        self.message='正在检查 Claude 登录，尚未发送返工请求…'
        def ready(value):
            states,self.paths=value
            self.states.update(states)
            if states.get('claude')!='已登录':
                return self.finish('Claude 尚未就绪，请在接口设置检查登录。未派单。',False)
            if deny:=self.reason():return self.finish(deny,False)
            if not self.running or not self.top or self.ticket is not t:
                return self.finish('任务已变化，取消返工。',False)
            if not self.repair_checkpoint('已进入发送阶段，结果未知，请核对用量后再决定是否重试。'):
                return self.finish('无法保存返工状态，未派单。',False)
            self.send_step(t,'repair',msg)
        self.background(lambda:bridge.inspect(self.vault,['claude']),ready)
        self.refresh()

    def dispatch(self):
        if not self.running:return
        t=self.ticket
        if not t.next:return self.finish(self.closing(t))  # 先看做完没有，额度见底不影响已经到手的成品
        if self.reason():return self.finish(self.reason())
        if 'muse' in t.roles() and self.budget.guard():return self.finish(self.budget.guard())
        self.step=t.next
        k=self.step
        who=t.who(k)
        if who=='gpt' and not self.paid and five_hour_limit(self.a.data):
            return self.finish('Codex 5 小时额度已用完，已暂停。点「确认续接」选择付费额度，或等重置。')
        self.send_step(t,k,t.prompt())

    def send_step(self,t,k,msg):
        self.step=k
        who=t.who(k)
        self.message='正在等待 '+LABEL[who]+' · '+STEPS[k]+'，可随时停止。'
        bill=self.budget.reserve(t,msg) if who=="muse" else None
        meter=dict(at=time.time(),step=k,who=who)
        self.background(lambda token:bridge.send(who,msg,token,self.vault,self.paths,bill,meter,search=k=='search'),
                        lambda text:self.received(k,text),inference=True,bill=bill,meter=meter)
        self.refresh()

    def received(self,k,text):
        if k=='repair':
            self.receipt_index='audit'
            notice=team_repair.apply(self.ticket,text)
            self.ticket.repair_status=time.strftime("%Y-%m-%d %H:%M:%S 本机 · ")+notice
        else:self.ticket.accept(k,text)
        try:self.save_ticket()
        except Exception:return self.finish('加密保存失败，已停止。请在关闭前复制当前结果。')
        self.stored=''
        if self.ticket.kind=='quiz':self.hand('quiz','抽问卡保存失败，题目仍在协作记录里。')
        if not self.ticket.next:self.hand('shelf','书架保存失败，这一单仍在协作记录里。')
        if k=='repair':return self.finish(notice+self.stored+self.remind(self.ticket))
        self.dispatch()

    def part(self,key):
        """小屋里的书架和卡片盒。没装好或坏了都不影响派单。"""
        nook=getattr(self.a,'nook',None)
        return nook.get(key) if nook else None

    def hand(self,key,fail):
        try:
            part=self.part(key)
            if part:part.receive(self.ticket)
        except Exception:self.stored+=fail

    def closing(self,t):
        done={'debate':'辩论结束，Muse 已总结。','quiz':'题出好了，点「去抽问」就能练。'}.get(t.kind) or (
            'Gemini 已汇报，Muse 已记录。' if t.query else 'Muse 已汇报。本次协作已关闭。')
        return done+self.stored+self.remind(t)

    @staticmethod
    def remind(t):
        a=t.audit()
        note=(' · '+a.issues[0][:40]) if a.issues else ''
        return f'  成果验收 · {a.status}{note}。'

    def finish(self,notice,mark=True):
        if self.repairing:
            self.repairing=False
            self.receipt_index='audit'
            if not self.repair_checkpoint(notice):
                notice+=' 无法保存本次返工记录，请先复制结果。'

        self.paid=False
        self.running=False
        self.step=None
        self.paths={}
        self.message=notice
        self.unread=mark
        self.refresh()

    def stop(self,why='已停止。已发送的请求可能仍会计费。',closing=False):
        self.paid=False
        if self.token:self.token.set()
        if self.worker and self.page==3:self.message='已停止读取，未添加本次资料。'
        if not self.running:return
        if closing:
            if self.repairing:
                self.repair_checkpoint('退出时已中止。'+('结果未知，已发送请求可能计费。' if self.step else '未派单。'))
                self.repairing=False
            self.running=False
            self.step=None
            return
        self.finish(why,self.step is not None)

    def background(self,fn,callback,inference=False,bill=None,meter=None):
        token=self.token=threading.Event()
        results=queue.SimpleQueue()
        def work():
            start=time.monotonic()
            try:
                if not token.is_set():results.put((fn(token) if inference else fn(),None))
            except Stopped as exc:results.put((None,str(exc)))
            except Exception:results.put((None,'操作未完成，请检查接口和网络。'))
            finally:
                if meter is not None:meter['elapsed_ms']=round((time.monotonic()-start)*1000)
        def poll():
            # 最后一步的回复已经到手，或者只差 Muse 收尾，就让它收完。不会再派新的步骤。
            last=meter is not None and (meter['step']=='repair' or self.ticket.pending()==[meter['step']]) and (meter['who']=='muse' or not self.worker.is_alive())
            if self.running and not last and self.reason():self.stop(self.reason())
            if self.worker.is_alive():
                self.a.root.after(240,poll)
                return
            if bill:
                try:warning=self.budget.settle(bill)
                except Stopped as exc:
                    self.stop(str(exc))
                    warning=str(exc)
                if warning:
                    self.a.notify()
                    self.a.root.after_idle(lambda:messagebox.showwarning(tr(self.a,'Muse 费用提醒'),tr(self.a,warning),parent=self.top or self.a.root))
                self.a.facts=None
            self.worker=self.token=None
            result,err=results.get() if not results.empty() else (None,'已停止')
            if meter is not None:
                status='停止' if token.is_set() else '失败' if err else '完成'
                self.ticket.usage.append(usage.receipt(meter['step'],meter['who'],meter,bill,status))
                if status!='完成':
                    try:self.save_ticket()
                    except Exception:return self.finish('用量保存失败，已停止。')
            if token.is_set():
                if self.top:self.draw()
                return
            def failed(why):
                # 回复收到了却不合格，也花了钱。改记成失败并存盘，关窗后还查得到。
                if meter is not None and not err and meter['step'] not in self.ticket.replies:
                    self.ticket.usage[-1]['status']='失败'
                    try:self.save_ticket()
                    except Exception:why='用量保存失败，已停止。'
                self.finish(why,bool(self.step))
            try:
                if err:raise Stopped(err)
                callback(result)
            except Stopped as exc:failed(str(exc))
            except Exception:failed('这一步没做成，已停下，后面的步骤不会再派。')
        # CLI 工作线程退出前回收自己的子进程。HTTP 请求已经发出时不等待远端返回。
        wait_cli=inference and self.actor in ('gpt','claude')
        self.worker=threading.Thread(target=work,daemon=not wait_cli,name='HutTeam')
        self.worker.start()
        self.a.root.after(180,poll)

    def open(self):
        if self.top:
            self.top.deiconify()
            self.top.lift()
            return
        a=self.a
        a.dark_parts()
        self.top=t=tk.Toplevel(a.root,bg=BG)
        self.fields={k:tk.StringVar(t,v) for k,v in dict(pages='',lang='自动',link='',kind='页面',keywords='').items()}
        t.title(tr(a,'团队协作 · AI 小屋'))
        t.transient(a.root)
        t.resizable(False,False)
        self.scale=min(1.45,max(1,a.scale),(t.winfo_screenwidth()-40)/750,(t.winfo_screenheight()-100)/622)
        w,h=self.px(750),self.px(622)
        x=max(8,min(a.root.winfo_rootx()-w-12,t.winfo_screenwidth()-w-20))
        if x==8:x=max(8,(t.winfo_screenwidth()-w)//2)
        t.geometry(f'{w}x{h}+{x}+{max(8,(t.winfo_screenheight()-h-48)//2)}')
        t.protocol('WM_DELETE_WINDOW',self.close)
        t.bind('<Escape>',lambda e:self.close())
        self.body=None
        self.editor=None
        self.draw()
        t.update_idletasks()  # 窗口真的建好了，标题栏才变得了深色
        a.dark_title(t)

    def close(self):
        self.capture()
        self.stop()
        if self.top:self.top.destroy()
        self.top=self.body=self.editor=None
        self.unread=False
        self.gemini=self.required=False
        self.kind=self.book=''
        self.clear_material()
        self.fields={}
        self.refresh()

    def capture(self):
        if self.editor:self.draft=self.editor.get('1.0','end-1c')

    def px(self,n):
        return round(n*self.scale)

    def place(self,widget,x,y,w,h):
        widget.place(x=self.px(x),y=self.px(y),width=self.px(w),height=self.px(h))
        return widget

    def font(self,size,bold=False):
        return (face(self.a),-self.px(size),'bold' if bold else 'normal')

    def label(self,s,x,y,w,c=TEXT,size=14,bold=False,bg=BG,h=24):
        label=self.place(tk.Label(self.body,anchor='w',bg=bg,fg=c,borderwidth=0,padx=0),x,y,w,h)
        label.style=w*(1 if h<38 else 1.9),size,bold  # 高的那种能折成两行
        self.put(label,s)
        return label

    def put(self,label,s):
        w,size,bold=label.style
        s=tr(self.a,s)
        label.configure(text=s,font=snug(self.a,s,self.px(w),lambda n:self.font(n,bold),size))

    def button(self,s,fn,x,y,w,c=MINT,on=False,off=False,h=34):
        active=on and not off
        s=tr(self.a,s)
        return self.place(tk.Button(self.body,text=s,command=fn,cursor='arrow' if off else 'hand2',
                        relief='flat',bd=0,highlightthickness=0,bg=c if active else BUTTON,
                        fg=BG if active else c,font=snug(self.a,s,self.px(w-6),lambda n:self.font(n,True),13),padx=0,pady=0,
                        state='disabled' if off else 'normal',disabledforeground='#8589a4',
                        activeforeground=BG,activebackground=c),x,y,w,h)

    def panel(self,x,y,w,h):
        self.place(tk.Frame(self.body,bg=CARD),x,y,w,h)

    def change(self,**kwargs):
        self.capture()
        self.editor=None
        for k,v in kwargs.items():setattr(self,k,v)
        self.message=''
        self.draw()

    def draw(self):
        if not self.top:return
        self.capture()
        self.editor=None
        if self.body:self.body.destroy()
        self.body=tk.Frame(self.top,bg=BG)
        self.body.pack(fill='both',expand=True)
        busy=bool(self.worker or self.running)
        self.label('团队协作',24,18,108,TEXT,21,True,h=34)
        self.label('●  本次已开启' if self.running else '○  协作已关闭',146,24,180,GOLD if self.running else SOFT,13,True)
        for i,s in enumerate(('新任务','资料与检索','协作记录','接口设置')):
            page=(0,3,1,2)[i]
            go=lambda page=page:self.change(page=page)
            tab=self.button(s,go,301+108*i,18,100,
                        (MINT,'#87cfff',GOLD,'#cdb6ff')[i],self.page==page,busy)
            if not page:self.a.lesson(tab,s,go)
        view=self.ticket if self.page==1 and self.ticket else self.proposal(self.draft)
        self.role_labels={}
        for i,k in enumerate(('gpt','claude','muse','gemini')):
            if self.page==3:break
            x=24+i*178
            c=ACCENT[k]
            self.panel(x,73,168,67)
            self.place(tk.Frame(self.body,bg=c),x,73,168,3)
            self.place(tk.Label(self.body,image=self.a.avatar(k),bg=CARD),x+3,84,32,43)
            self.label(LABEL[k],x+38,82,125,c,15,True,CARD)
            self.role_labels[k]=self.label('',x+38,106,123,GOLD if self.actor==k else SOFT,12,False,CARD)
        self.roles(view)
        (self.new_page,self.log_page,self.setup_page,self.source_page)[self.page](busy)
        notice=self.message
        if not notice and self.page==1 and self.ticket and output_limit(self.ticket)>OUTPUT:
            notice='Muse 上次没写完就到了长度上限，已暂停。点「确认续接」会重做这一步，再花一次钱。'
        if not notice and self.page==1 and self.ticket and not self.ticket.next:notice=self.remind(self.ticket)
        warn=self.message or notice
        self.footer=self.label(notice or ('协作完成或遇到错误后自动关闭，不会自行重试。' if self.page!=2 else
                   '密钥只在本机加密保存，请勿粘贴到任务里。检查接口不会发起推理。'),
                   24,574,702,GOLD if warn else SOFT,12,h=38)
        self.footer.configure(wraplength=self.px(700),justify='left')

    def roles(self,t):
        for k,label in self.role_labels.items():
            if t.kind=='debate':
                role={t.lead:'正方',t.peer:'反方','muse':'总结','gemini':'补充证据' if t.gemini else '本单休息'}[k]
            elif t.kind:role={'claude':'出题','gpt':'追问'}.get(k,'本单休息')
            elif t.query:
                role={'claude':'文献检索兼主笔' if t.lead=='claude' else '文献检索','gemini':'汇总与汇报',
                      'muse':'记录成果','gpt':'主笔' if t.lead=='gpt' else '复核' if t.required else '本单休息'}[k]
            else:
                role={t.lead:'主笔',t.peer:'本单休息' if t.solo else '协作与复核','muse':'分工与汇报',
                      'gemini':'已咨询' if 'consult' in t.replies else t.mode if 'consult' in t.pending() else '本单休息'}[k]
            self.put(label,'正在'+STEPS[self.step] if self.actor==k else role)

    def proposal(self,text,final=False):
        text=text.strip()
        if not final:text=text[:MAX_TASK] or '…'
        if self.kind:return self.special(text,final)
        lead,solo,_=recommend(self.a.data,self.lead,text,self.required)
        consult,revise=options(text,self.saver,self.gemini,self.return_ok,self.required)
        if self.query:
            if self.lead=='auto':lead='claude'
            consult,revise,solo=True,False,False
        t=Ticket(text,lead,consult,revise and not solo,required=self.required,saver=self.saver,
                 query=self.query,solo=solo,speech=language(self.a),names=[name[:300] for name,_,_ in self.items])
        if self.items:
            if not final:t.sources={lead:'预览'}
            else:
                roles=[lead]
                if not solo and (not self.query or self.required and lead=='claude'):roles.append(t.peer)
                if self.full and self.full not in roles:raise Stopped('全文接收人未参与写作或复核，请重新选择资料范围。')
                for k in roles:
                    cap=0 if self.full==k else 2400 if k=='gpt' else 12000
                    t.sources[k]=sources.select(self.items,text,cap)
                t=Ticket(**t.data())
        return t

    def special(self,text,final):
        """辩论夜和考前抽问。步骤固定，不走省额度和回派那套选项。"""
        names=[name[:300] for name,_,_ in self.items]
        if self.kind=='debate':
            t=Ticket(text,self.side,self.gemini,False,required=self.gemini,kind='debate',names=names,speech=language(self.a))
            caps={k:4000 for k in ('claude','gpt')}  # 两边看同样多的资料才公平
        else:
            t=Ticket(text,'claude',return_ok=False,kind='quiz',names=names,speech=language(self.a))
            caps={'claude':12000,'gpt':2400}
        if not final:
            if self.items or self.kind=='quiz':t.sources={'claude':'预览'}
            return t
        if self.items:
            t.sources={k:sources.select(self.items,text,0 if self.full==k else n) for k,n in caps.items()}
        elif self.kind=='quiz':
            book=self.books().get(self.book)
            if not book:raise Stopped('先挑一本书，或者在「资料与检索」里选一份资料。')
            t.names,t.sources=self.part('shelf').handout(book,text)
        return Ticket(**t.data())

    @property
    def side(self):
        """正方是谁。没挑过就是 Claude。"""
        return self.lead if self.lead in ('gpt','claude') else 'claude'

    def books(self):
        """书架上能拿来出题的书。"""
        shelf=self.part('shelf')
        return {k:b for k,b in shelf.books().books.items() if b['kind']!='quiz'} if shelf else {}

    def order_text(self):
        if self.items:name=self.items[0][0].rsplit('.',1)[0][:60]
        else:name=self.books().get(self.book,{}).get('title')
        return f'看《{name}》出题，挑最可能考的点。' if name else ''

    def swap(self,items):
        """换资料。抽问单里自动填的那句跟着换，免得写着这本、发的是那本。"""
        auto=self.order_text() if self.kind=='quiz' else None
        self.items=items
        if auto is not None and self.draft.strip() in ('',auto):self.draft=self.order_text()

    def switch(self,kind,book=None):
        """换任务类型或换书。主人自己写的任务不动，只替换自动填的那句。"""
        self.capture()
        self.editor=None
        auto=self.order_text() if self.kind=='quiz' else ''
        if kind!=self.kind:
            self.query=''
            self.lead='auto'
            self.gemini=self.required=False
            if 'keywords' in getattr(self,'fields',{}):self.fields['keywords'].set('')
        self.kind=kind
        if kind=='quiz':
            have=self.books()
            self.book=book if book in have else self.book if self.book in have else next(iter(sorted(have,key=lambda k:-have[k]['at'])),'')
        if self.draft.strip() in ('',auto):self.draft=self.order_text() if kind=='quiz' else ''
        self.page=0
        self.message=''
        self.draw()

    def prepare(self,kind,book=None):
        """从抽问窗口过来，只选好类型和书。派不派仍由主人在确认框里定。"""
        if self.running or self.worker:return '团队正在忙，等这一单结束再来。'
        self.switch(kind,book)
        return ''

    def new_page(self,busy):
        for i,(k,s) in enumerate(KINDS.items()):
            self.button(s,lambda k=k:self.switch(k),24+100*i,150,92,(MINT,PINK,GOLD)[i],self.kind==k,busy,30)
        if self.kind:return self.special_page(busy)
        self.label(f'最多 2400 字   ·   {len(self.items)} 份资料   ·   '+('Claude 文献检索已开' if self.query else '未开启联网检索'),342,156,384,GOLD if self.query else SOFT,13)
        self.editor=self.box(24,187,702,108,self.draft)
        self.label('协作模式',24,313,106,TEXT,14,True)
        self.button('智能省额度',lambda:self.change(saver=True),138,307,136,MINT,self.saver,busy)
        plain=lambda:self.change(saver=False)
        self.a.lesson(self.button('标准',plain,282,307,83,TEXT,not self.saver,busy),'标准',plain)
        hint=self.label('',378,312,348,SOFT,13)
        self.label('选择主笔',24,360,106,TEXT,14,True)
        for i,k in enumerate(('auto','claude','gpt')):
            choose=lambda k=k:self.change(lead=k)
            b=self.button(LABEL.get(k,'自动'),choose,138+118*i,356,110,ACCENT.get(k,MINT),self.lead==k,busy)
            if k=='claude':self.a.lesson(b,'Claude',choose)
        self.button('文献流程不回派' if self.query else ('智能回派  ' if self.saver else '按需回派一次  ')+('开' if self.return_ok else '关'),
                    lambda:self.change(return_ok=not self.return_ok),506,356,220,GOLD,self.return_ok,busy or bool(self.query))
        if self.query:
            self.label('文献汇报',24,407,106,ACCENT['gemini'],14,True)
            self.button('Gemini 汇报',lambda:self.change(required=False),138,404,143,ACCENT['gemini'],not self.required,busy)
            self.button('四人协作',lambda:self.change(required=True),290,404,130,ACCENT['gemini'],self.required,busy)
            self.label('Claude 查文献，Gemini 汇报，Muse 记录',434,409,292,SOFT,13)
        else:self.gemini_options(busy)
        self.preview_panel(busy,hint)

    def special_page(self,busy):
        self.label(('写辩题' if self.kind=='debate' else '写重点，不改也行')+f'   ·   最多 2400 字   ·   {len(self.items)} 份资料   ·   不联网',342,156,384,SOFT,13)
        self.editor=self.box(24,187,702,108,self.draft)
        if self.kind=='debate':
            hint=self.label('',24,312,702,SOFT,13)
            self.label('正方',24,360,106,TEXT,14,True)
            for i,k in enumerate(('claude','gpt')):
                self.button(LABEL[k],lambda k=k:self.change(lead=k),138+118*i,356,110,ACCENT[k],self.side==k,busy)
            self.label(f'反方是 {LABEL["gpt" if self.side=="claude" else "claude"]}。两边先各自开场，互相看不到。',388,361,338,SOFT,13)
            self.label('Gemini',24,407,106,ACCENT['gemini'],14,True)
            for i,s in enumerate(('关闭','补证据')):
                self.button(s,lambda i=i:self.change(gemini=bool(i),required=bool(i)),138+118*i,404,110,ACCENT['gemini'],self.gemini==bool(i),busy)
            self.label('开场后补一次证据，可能产生 Google 费用。' if self.gemini else '不发送给 Google，最省额度。',388,409,338,SOFT,13)
        else:
            hint=self.label('',24,409,702,SOFT,13)
            have=self.books()
            rows=sorted(have,key=lambda k:-have[k]['at'])
            self.label('抽哪本书',24,312,106,TEXT,14,True)
            if self.items:self.label(f'这次用「资料与检索」里选好的 {len(self.items)} 份资料出题，不用书架上的书。',138,312,588,GOLD,13)
            elif rows:
                pick=ttk.Combobox(self.body,values=[f'{have[k]["title"]}' for k in rows],font=self.font(13),state='disabled' if busy else 'readonly',height=12)
                if self.book in have:pick.current(rows.index(self.book))
                pick.bind('<<ComboboxSelected>>',lambda e:self.switch('quiz',rows[pick.current()]))
                self.place(pick,138,307,420,34)
            else:self.label('书架还空着。',138,312,420,SOFT,13)
            self.button('打开书架',self.show_shelf,574,307,152,MINT,False,busy)
            self.label('也可以用资料',24,360,106,TEXT,14,True)
            self.button('去选 PDF 或 Notion',lambda:self.change(page=3),138,356,186,TEXT,False,busy)
            self.label('选了资料就优先用资料。',338,361,388,SOFT,13)
        self.preview_panel(busy,hint)

    def show_shelf(self):
        part=self.part('shelf')
        if not part:return
        from src.activities.shelf import ident
        key=ident(self.ticket) if self.page==1 and self.ticket else None
        self.a.nook_try('shelf open',lambda:part.open(book=key if key in part.books().books else None))

    def show_quiz(self):
        part=self.part('quiz')
        if part:
            from src.activities.shelf import ident
            self.a.nook_try('quiz open',lambda:part.open(book=ident(self.ticket)))

    def gemini_options(self,busy):
        self.label('Gemini',24,407,106,ACCENT['gemini'],14,True)
        mode=int(self.gemini)+int(self.required)
        for i,name in enumerate(('关闭','按需参与','强制参与')):
            self.button(name,lambda i=i:self.change(gemini=i>0,required=i==2),
                        138+i*109,404,100,ACCENT['gemini'],i==mode,busy)
        self.label(('不发送给 Google，最省额度。','仅复杂任务由 Muse 按需咨询。' if self.saver else '由 Muse 决定，最多咨询一次。','必问一次，失败暂停，不自动重试。')[mode],
                   476,410,250,SOFT,13)
    def preview_panel(self,busy,hint):
        self.panel(24,460,702,99)
        cap=self.label('',40,470,460,TEXT,16,True,CARD)
        route=self.label('',40,498,458,MINT,13,False,CARD)
        def preview(event=None):
            editor=self.editor
            if editor is None or (event and (event.widget is not editor or not editor.edit_modified())):return
            editor.edit_modified(False)
            text=editor.get('1.0','end-1c').strip()
            t=self.proposal(text)
            self.roles(t)
            jobs=t.route()
            msg='自动优先 Claude，按当前额度调整。' if self.lead=='auto' else '已手选主笔，本单不自动切换。'
            if t.solo:msg='Codex 低于 10%，本单跳过普通复核。'
            if self.gemini and not t.gemini:msg='普通任务跳过咨询，选四人请点强制参与。'
            if t.query:msg='只用公开关键词搜索，不带任务和附件。'
            if t.kind:msg=HINTS[t.kind]
            if too_long(t.limit):msg='一步最多写约 800 字，长文请分段来。'
            if len(text)>MAX_TASK:msg='任务超过 2400 字，请缩短。'
            self.put(hint,msg)
            n=sum(t.who(k)=='gpt' for k in jobs)
            size=t.limit and not too_long(t.limit) and (t.limit[1] or t.limit[0])
            self.put(cap,f'本次最多 {len(jobs)} 次请求    ·    Codex 最多 {n} 次'
                          +(f'    ·    {"总结" if t.kind else "汇报"}{"限" if t.limit[1] else "至少"} {size} {t.limit[2]}' if size else ''))
            self.put(route,' → '.join({'search':'查文献','draft':LABEL[t.lead]+' 主笔','review':'复核',
                'summary':'Gemini 汇报','record':'Muse 记录','consult':'Gemini','plan':'分工','revise':'按需回派','report':'汇报',
                'pro':LABEL[t.lead]+' 开场','con':LABEL[t.peer]+' 开场','fact':'Gemini 证据','pro2':'反驳','con2':'反驳','judge':'Muse 总结',
                'quiz':'Claude 出题','probe':'Codex 追问'}[k] for k in jobs))
        preview()
        self.editor.bind('<<Modified>>',preview)
        quota=recommend(self.a.data,self.lead,self.draft)[2]
        if five_hour_limit(self.a.data):quota+=' · 调用 Codex 需确认付费'
        self.label(quota,40,524,462,SOFT,12,False,CARD)
        if self.running:self.button('停止派单',self.stop,525,485,180,PINK,True,False,47)
        else:self.button('开启本次协作',self.start,525,485,180,MINT,True,busy,47)

    def start(self):
        self.capture()
        text=self.draft.strip()
        if self.kind!='quiz' and not self.proposal(text).gemini and re.search(r'gemini|双子座|杰米尼|四人协作|四人合作|四人一起',text,re.I):
            choice=messagebox.askyesnocancel(tr(self.a,'任务中提到了 Gemini'),
                self.say('With these settings the task skips Gemini. Ask it for evidence?' if self.kind else 'With these settings the task skips Gemini. Make it required?')
                +'\n\n'+self.say('Yes   ·   Consult once, Google API charges may apply\nNo   ·   Keep the current roles\nCancel   ·   Back to editing, nothing is sent') if not self.chinese else
                '按当前设置本单会跳过 Gemini。要'+('让它补证据' if self.kind else '改成强制参与')+'吗？\n\n是   ·   咨询一次，可能产生 Google API 费用\n否   ·   保持现在的分工\n取消   ·   返回编辑，不派单',
                parent=self.top,default='cancel')
            if choice is None:return
            if choice:
                self.change(gemini=True,required=True)
        try:t=self.proposal(text,True)
        except Stopped as e:
            self.message=str(e)
            return self.draw()
        self.ask(t)

    def box(self,x,y,w,h,content,readonly=False):
        frame=self.place(tk.Frame(self.body,bg=CARD),x,y,w,h)
        txt=tk.Text(frame,bg=CARD,fg=TEXT,insertbackground=TEXT,font=self.font(14),padx=self.px(13),
                    pady=self.px(10),wrap='char' if language(self.a) in ('zh','ja') else 'word',bd=0,highlightthickness=0,spacing3=self.px(4),
                    relief='flat',selectbackground='#556b86',undo=not readonly)
        self.a.scrollbar(frame,txt)
        txt.pack(fill='both',expand=True)
        txt.insert('1.0',content)
        if readonly:txt.configure(state='disabled')
        return txt

    def flow(self,t):
        # 固定槽位让跳过、暂停与完成可区分。只在步骤变化时重新绘制。
        slots=t.route() if t.query or t.kind else NORMAL
        width=714//len(slots)
        for i,step in enumerate(slots):
            title=FLOW.get(step,STEPS[step])
            x=24+i*width
            who=t.who(step)
            color=ACCENT[who]
            if step in t.replies:state='完成'
            elif step not in t.route():state,color='跳过','#9297b5'
            elif self.step==step:state,color='进行中',GOLD
            elif not self.running and step==t.next:state,color='待续接',PINK
            elif step in ('consult','revise') and not (step=='consult' and t.required):state,color='按需',SOFT
            else:state,color='等待',SOFT
            self.panel(x,191,width-12,61)
            self.place(tk.Frame(self.body,bg=color),x,191,width-12,3)
            self.label(LABEL[who],x+7,196,96,color,13,True,CARD)
            self.label(title+' · '+state,x+7,220,width-20,color,12,False,CARD)
            if i<len(slots)-1:self.label('›',x+width-10,208,10,SOFT,14)

    def show_receipt(self,index):
        self.receipt_index=index
        self.draw()

    def log_page(self,busy):
        t=self.ticket
        auditing=self.receipt_index=='audit'
        if t:
            index=self.receipt_index
            a=t.audit()
            color={'需修改':PINK,'待核实':GOLD,'规则通过':MINT}.get(a.status,SOFT)
            self.button('流程与回复',lambda:self.show_receipt(None),24,150,100,MINT,index is None)
            self.button('用量与费用',lambda:self.show_receipt(0),132,150,100,GOLD,isinstance(index,int))
            self.button('成果验收',lambda:self.show_receipt('audit'),240,150,100,color,auditing,not a.rows)
            if index is None:
                self.flow(t)
                mode=KINDS[t.kind] if t.kind else '省额度' if t.saver else '标准'
                line=f'{mode} · {len(t.replies)} 步已完成 · {a.status}'
                if t.repairs:line+=f' · 返工 {len(t.repairs)} 版'
                if t.usage:line+=' · '+usage.fee(t.usage,True)
                self.label(line,353,155,373,color,13)
                content=t.notes(lambda s:tr(self.a,s))
                txt=self.box(24,262,702,237,content,True)
            elif auditing:
                tip=f'Claude 返工第 {len(t.repairs)} 版' if t.repairs else '原稿'
                self.label(tip+' · 本机验收免费'+(' · 返工需确认' if a.issues else ''),354,155,372,SOFT,13)
                status=self.message if self.repairing else t.repair_status
                say=lambda s:tr(self.a,s)
                content=(say('返工')+' · '+say(status)+'\n\n' if status else '')+audit_words.tell(language(self.a),a.text())+team_repair.changes(t,say)
                txt=self.box(24,194,702,305,content,True)
                for title,c in [('需修改 · ',PINK),('待核实 · ',GOLD),('通过 · ',MINT),('【',color)]:
                    start=audit_words.sentence(language(self.a),title[:-3])+' · ' if title!='【' else title
                    txt.tag_configure(title,foreground=c,font=self.font(14,True))
                    for i,line in enumerate(content.splitlines(),1):
                        if line.startswith(start):txt.tag_add(title,f'{i}.0',f'{i}.end')
            else:
                rows=([t.usage]+t.history)[index]
                self.label('本单' if not index else f'前 {index} 单的用量',354,155,155,SOFT,13)
                self.button('更早一单',lambda:self.show_receipt(index+1),516,150,101,TEXT,False,index>=len(t.history))
                self.button('较新一单',lambda:self.show_receipt(index-1),625,150,101,TEXT,False,index==0)
                content='\n'.join(tr(self.a,s) for s in usage.details(rows).split('\n'))
                txt=self.box(24,194,702,305,content,True)
            for who,name in LABEL.items():
                txt.tag_configure(who,foreground=ACCENT[who],font=self.font(14,True))
                for i,s in enumerate(content.splitlines(),1):
                    if s.startswith(name+' · '):txt.tag_add(who,f'{i}.0',f'{i}.end')
            if index is None:
                # 窗口重绘后旧文本框会销毁，避免在已销毁的控件上排队滚动。
                def scroll_once(event):
                    txt.unbind('<Map>',binding)
                    if not t.next:
                        title='Claude · '+tr(self.a,'验收返工') if t.repairs else LABEL[t.who(t.final)]+' · '+tr(self.a,STEPS[t.final])
                        mark=txt.search(title,'end-1c',backwards=True)
                        if mark:txt.yview(mark)
                    else:txt.see('end')
                binding=txt.bind('<Map>',scroll_once)
        else:self.label('还没有团队记录。',24,206,605,SOFT,16)
        self.button('复制验收' if auditing else '复制全部' if self.receipt_index is None else '复制用量',lambda:self.copy(content),24,516,110,TEXT,False,not t)
        word={'judge':'总结','quiz':'题目'}.get(t.final,'汇报') if t else '汇报'
        if auditing and t and a.status in ('需修改','待核实'):
            self.button('复制修订要求',lambda:self.copy(audit_words.tell(language(self.a),a.suggestions())),145,516,110,MINT)
        else:
            self.button('复制返工稿' if t and t.repairs else '复制本单'+word,lambda:self.copy(t.product() if t.repairs else t.replies[t.final]),145,516,110,MINT,False,not t or bool(t.next) or (not auditing and bool(self.receipt_index)))
        self.button('删除本机记录',self.erase,266,516,128,PINK,False,busy)
        if t and t.kind=='quiz' and 'quiz' in t.replies:self.button('去抽问',self.show_quiz,405,516,118,GOLD,False,busy)
        else:self.button('打开书架',self.show_shelf,405,516,118,TEXT,False,busy)
        if self.running:self.button('停止派单',self.stop,535,510,191,PINK,True,False,44)
        elif t and t.next:self.button('确认续接',lambda:self.ask(t,True),535,510,191,GOLD,True,busy,44)
        elif auditing and t and a.issues:self.button('一键返工 · Claude',self.repair,535,510,191,GOLD,True,busy,44)
        else:self.button('新任务',lambda:self.change(page=0),535,510,191,MINT,True,busy,44)

    def copy(self,s):
        self.top.clipboard_clear()
        self.top.clipboard_append(s)
        self.message='已复制。'
        self.draw()

    def erase(self):
        if self.running or self.worker:return
        if messagebox.askyesno(tr(self.a,'删除记录'),tr(self.a,'删除本机这份任务、交接和全部用量明细？书架、服务端和月预算账本不变。旧备份可能留有加密副本，可在「存档备份」中另行清理旧交接。'),parent=self.top,default='no'):
            try:self.vault.save('last',None)
            except OSError:self.message='删除失败，请检查文件权限。'
            else:
                self.ticket=None
                self.receipt_index=None
                self.message='记录已删除。'
                self.unread=False
            self.refresh()

    def clear_material(self):
        self.items=[]
        self.query=''
        self.full=''
        for name in ('link','pages','keywords'):
            if name in getattr(self,'fields',{}):self.fields[name].set('')

    def add_material(self,is_pdf):
        if self.worker or self.running or len(self.items)>=4:return
        values={k:v.get().strip() for k,v in self.fields.items()}
        if is_pdf:
            path=filedialog.askopenfilename(parent=self.top,title=tr(self.a,'选择本单 PDF'),filetypes=[('PDF','*.pdf')])
            if not path:return
            lang={'自动':'','中文':'zh-Hans-CN','英文':'en-US','关闭':'off'}[values['lang']]
            work=lambda:sources.read_pdf(path,values['pages'],lang,self.token)
        else:
            work=lambda:sources.notion(self.vault,values['link'],values['kind'],self.token)
        def done(item):
            self.swap([*self.items,item])
            self.message=item[2] or '已读取，尚未发给模型。请检查下方预览。'
            self.draw()
        self.message='正在本机提取 PDF…' if is_pdf else '正在只读访问选定的 Notion 资料…'
        self.background(work,done)
        self.draw()

    def set_query(self):
        text=self.fields['keywords'].get().strip()
        if self.query:
            self.fields['keywords'].set('')
            self.change(query='',gemini=False,required=False)
        elif 0<len(text)<=240:self.change(query=text,gemini=True,required=self.required and not self.kind,kind='')  # 辩论和抽问不联网
        else:
            self.message='请填写 1 到 240 字的公开检索词。'
            self.draw()

    def source_page(self,busy):
        def entry(key,x,y,w,choices=(),locked=False):
            args=dict(textvariable=self.fields[key],font=self.font(13))
            if choices:  # 显示可以是英文，存的仍是中文选项
                widget=ttk.Combobox(self.body,values=[tr(self.a,c) for c in choices],state='disabled' if busy else 'readonly',font=self.font(13))
                widget.current(choices.index(self.fields[key].get()))
                widget.bind('<<ComboboxSelected>>',lambda e:self.fields[key].set(choices[widget.current()]))
            else:widget=tk.Entry(self.body,**args,relief='flat',bg=BUTTON,fg=TEXT,insertbackground=TEXT,
                                 disabledbackground=BUTTON,disabledforeground=SOFT,state='disabled' if busy or locked else 'normal')
            self.place(widget,x,y,w,32)
        limit=busy or len(self.items)>=4
        self.label('本机 PDF',24,75,100,MINT,15,True)
        self.label('页码（如 2-8）',135,75,109,SOFT,13)
        entry('pages',247,71,115)
        self.label('扫描页 OCR',383,75,90,SOFT,13)
        entry('lang',475,71,90,('自动','中文','英文','关闭'))
        self.button('选择 PDF',lambda:self.add_material(True),580,70,146,MINT,False,limit)
        self.label('Notion',24,122,100,MINT,15,True)
        entry('kind',135,118,99,('页面','数据库','数据源'))
        entry('link',247,118,318)
        self.button('读取链接或 ID',lambda:self.add_material(False),580,117,146,MINT,False,limit)
        self.label('只在本单读取。PDF 留空读全部，最多 80 页。Notion 请先在接口设置保存只读密钥。',24,157,702,SOFT,13)
        self.panel(24,193,702,91)
        self.label('公开检索词',38,211,102,GOLD,14,True,CARD)
        entry('keywords',148,207,409,locked=bool(self.query))
        self.button('关闭文献检索' if self.query else '加入文献检索',self.set_query,573,206,139,GOLD,bool(self.query),busy)
        self.label('仅确认派单后联网。Claude 搜索公开文献，Gemini 汇报，Muse 记录。请勿填私人信息。',38,249,671,SOFT,13,False,CARD)
        self.label(f'资料预览  ·  {len(self.items)} / 4',24,304,158,TEXT,15,True)
        for i,(k,label) in enumerate((('','智能摘录'),('claude','Claude 全文'),('gpt','Codex 全文'))):
            self.button(label,lambda k=k:self.change(full=k),181+111*i,298,104,MINT,self.full==k,busy)
        self.button('清空资料',lambda:(self.swap([]),self.change(full='')),519,298,96,PINK,False,busy or not self.items)
        self.button('停止读取' if busy else '回到任务',self.stop if busy else lambda:self.change(page=0),
                    623,298,103,PINK if busy else MINT,True)
        lines=[f'S{i} · {name}（{len(rows)} 项） {note}' for i,(name,rows,note) in enumerate(self.items,1)]
        if self.items:
            try:
                t=self.proposal(self.draft.strip() or '…',True)
                for k,text in t.sources.items():
                    lines.append(f'\n{LABEL[k]} · 预计每次收到 {len(text)} 字\n'+text)
            except Stopped as exc:lines.append(str(exc))
        self.box(24,345,702,189,'\n'.join(lines) or tr(self.a,'先填任务，再选资料。这里会展示按任务关键词筛选的原文和出处。'),True)
        self.label('全文仅给指定人，最多 5 万字。任务修改后会重新选段。关闭窗口清空未提交资料。',24,541,702,SOFT,13)

    def setup_page(self,busy):
        self.label('登录和密钥',24,159,161,TEXT,16,True)
        self.label('检查仅确认本地状态，API 权限以实际调用为准。',186,160,382,SOFT,12)
        self.button('检查接口',self.check,591,155,135,MINT,True,busy)
        for i,k in enumerate((*LABEL,'notion')):
            y=199+i*66
            self.panel(24,y,702,62)
            name={'gpt':'ChatGPT · Codex CLI','claude':'Claude Code · 订阅登录',
                  'muse':'Meta · Ember 1.1 / Spark 1.3','gemini':'Google · '+bridge.MODELS['gemini'],
                  'notion':'Notion · 仅勾选 Read content'}[k]
            self.label(name,38,y+6,258,ACCENT.get(k,MINT),14,True,CARD)
            info=self.states.get(k,'待检查' if k not in LINKS else
                                 '已保存 · 未联网验证' if self.vault.file(k).exists() else '未配置 API 密钥')
            state_label=self.label(info,38,y+36,254,SOFT,12,False,CARD)
            if k not in LINKS:
                self.label('授权过程在官方登录窗口完成',303,y+22,237,SOFT,12,False,CARD)
                self.button('打开登录',lambda k=k:self.sign_in(k),580,y+18,130,ACCENT[k],False,busy)
            else:
                self.button('申请密钥',lambda k=k:webbrowser.open(LINKS[k]),303,y+18,86,TEXT,False,busy)
                e=self.place(tk.Entry(self.body,font=self.font(14),show='●',bd=0,bg=BG,fg=TEXT,
                                      insertbackground=TEXT,exportselection=False),397,y+18,164,34)
                self.button('保存',lambda k=k,e=e,status=state_label:self.store(k,e,status),568,y+18,66,MINT,False,busy)
                self.button('移除',lambda k=k,e=e,status=state_label:self.store(k,e,status,True),642,y+18,68,PINK,False,busy)
        self.label('通过官方接口协作，独立于桌面聊天。Muse 必需，Gemini 可选。小屋不会自动绑定或购买套餐。',24,530,702,SOFT,13)

    def store(self,who,entry,status,remove=False):
        if self.running or self.worker:return
        if remove and not messagebox.askyesno(tr(self.a,'移除密钥'),tr(self.a,'从这台电脑移除 '+LABEL.get(who,'Notion')+' 密钥？'),
                                                     parent=self.top,default='no'):return
        try:
            self.vault.set_key(who,None if remove else entry.get().strip())
            self.states.pop(who,None)
            entry.delete(0,'end')
            self.put(status,'未配置 API 密钥' if remove else '已保存 · 未联网验证')
            self.message=LABEL.get(who,'Notion')+(' 密钥已移除。' if remove else ' 密钥已加密保存。')
        except Stopped as exc:self.message=str(exc)
        except OSError:self.message='写入失败，请检查本机目录权限。'
        self.put(self.footer,self.message);self.footer.configure(fg=GOLD)

    def check(self):
        if self.worker:return
        self.message='正在检查登录状态…'
        def done(value):
            self.states=value[0]
            self.message='检查结束，未向模型派单。'
            self.draw()
        self.background(lambda:bridge.inspect(self.vault,LABEL),done)
        self.draw()

    def sign_in(self,who):
        if self.worker:return
        self.message='正在打开登录入口…'
        def done(_):
            self.message='请自行在官方窗口完成登录，再点「检查接口」。'
            self.draw()
        self.background(lambda:bridge.login(who),done)
        self.draw()
