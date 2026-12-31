"""不登录、不联网、不发真实任务。测试使用临时目录和模拟的厂商回复。"""
import json
import tempfile
import time
import os
from pathlib import Path
import threading
import unittest
from unittest.mock import patch,Mock
from types import SimpleNamespace

from src.team import team
from src.team import team_check as check
from src.team import team_ui as ui
from src.team import team_bridge as bridge
from src.team import team_usage as usage


class Relay(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a=Mock(home=self.tmp.name,zero=False,data={'gpt':{'limits':None}})
        self.callbacks=[]
        self.a.root.after=lambda ms,fn:self.callbacks.append(fn)
        self.d=ui.Desk(self.a)
        self.d.top=Mock()
        self.d.draw=Mock()
        self.confirm=self.replace(ui.messagebox,'askyesno',return_value=True)
        self.probe=self.replace(bridge,'inspect',side_effect=lambda v,roles:({k:'已登录' for k in roles},{}))
        self.send=self.replace(bridge,'send',side_effect=['分工','初稿','答复\n回派：无','最终'])
        self.replace(bridge,'protect',side_effect=lambda data,decrypt=False:data)

    def replace(self,obj,name,**opts):
        p=patch.object(obj,name,**opts)
        self.addCleanup(p.stop)
        return p.start()

    def tick(self):
        self.d.worker.join(1)
        self.assertFalse(self.d.worker.is_alive())
        self.callbacks.pop(0)()

    def complete(self):
        for _ in range(10):
            if not self.callbacks:break
            self.tick()
        self.assertFalse(self.d.running)
        self.assertFalse(self.callbacks)

    def test_each_order_needs_consent(self):
        t=team.Ticket('请检查课程安排')
        self.confirm.return_value=False
        self.d.ask(t)
        self.send.assert_not_called()
        self.probe.assert_not_called()
        self.confirm.return_value=True
        self.d.ask(t)
        self.d.ask(t)
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','gpt','claude','muse'])
        self.assertIn('初稿',self.send.call_args_list[2].args[1])
        self.assertEqual(t.replies['report'],'最终')
        d=ui.Desk(self.a)
        self.assertFalse(d.running)
        self.assertEqual(d.ticket.replies,t.replies)
        self.assertEqual(self.send.call_count,4)
        self.assertFalse(d.gemini)

    def repair_order(self):
        t=self.d.ticket=team.Ticket('汇报 30 字内，保留链接',lead='claude',gemini=True,
            query='mint',return_ok=False,names=['讲义'],sources={'claude':'[S1 第 11 页] 私有原文'+ '甲'*9000})
        for k,s in dict(search='搜索记录 https://example.org/a',draft='内部初稿 S1 第 11 页',
                        summary='字'*50+'\n风险存在争议\nhttps://example.org/a',record='私有记录').items():
            t.accept(k,s)
        self.d.page=1
        self.d.receipt_index='audit'
        return t

    def test_repair_only_claude_once_and_recheck(self):
        t=self.repair_order()
        self.a.data['gpt']['limits']={'windows':[{'span':18000,'used':100}]}
        self.d.budget.guard=Mock(return_value='本月已用完')
        self.send.side_effect=['[[1,"结论 S1 第 11 页"]]']
        self.d.repair()
        self.d.repair()
        self.complete()
        self.assertEqual(self.confirm.call_count,1)
        self.assertEqual(self.confirm.call_args.kwargs['default'],'no')
        self.assertEqual(list(self.probe.call_args.args[1]),['claude'])
        self.send.assert_called_once()
        self.assertEqual(self.send.call_args.args[0],'claude')
        self.assertFalse(self.send.call_args.kwargs['search'])
        prompt=self.send.call_args.args[1]
        for word in ('超过 30','缺 S1','S1 第 11 页','风险存在争议'):
            self.assertIn(word,prompt)
        for word in ('私有原文','内部初稿','私有记录','搜索记录'):
            self.assertNotIn(word,prompt)
        saved=ui.Desk(self.a).ticket
        self.assertIn('字'*50,saved.replies['summary'])
        self.assertEqual(saved.product(),'结论 S1 第 11 页\n风险存在争议\nhttps://example.org/a')
        self.assertEqual(saved.audit().status,'待核实')
        self.assertIn('待核实',self.d.message)
        self.assertEqual(saved.usage[-1]['step'],'repair')
        self.assertIn('返工',usage.details(saved.usage))
        self.assertIsNone(saved.next)
        self.d.repair()
        self.assertEqual(self.confirm.call_count,1)

    def test_repair_login_failure_survives_reopen(self):
        self.repair_order()
        self.probe.side_effect=lambda v,roles:({'claude':'需要登录 Claude Code'}, {})
        self.d.repair()
        self.complete()
        d=ui.Desk(self.a)
        self.assertIsNotNone(d.ticket)
        self.assertIn('未派单',d.ticket.repair_status)
        self.assertIn('登录',d.ticket.repair_status)
        self.assertFalse(d.running)
        self.assertFalse(d.ticket.usage)
        self.send.assert_not_called()

    def test_repair_persists_before_request_and_never_replays(self):
        self.repair_order()
        self.send.side_effect=['[[1,"结论 S1 第 11 页"]]']
        self.d.repair()
        self.tick()
        d=ui.Desk(self.a)
        self.assertIn('结果未知',d.ticket.repair_status)
        self.assertFalse(d.running)
        self.complete()
        saved=ui.Desk(self.a).ticket
        self.assertIn('完成',saved.repair_status)
        self.assertIn('结论 S1',ui.team_repair.changes(saved))
        self.assertNotIn('结果未知',saved.repair_status)
        self.send.assert_called_once()

    def test_repair_disk_error_does_not_send(self):
        self.repair_order()
        self.d.save_ticket=Mock(side_effect=OSError())
        self.d.repair()
        self.complete()
        self.assertIn('未派单',self.d.message)
        self.send.assert_not_called()

    def test_repair_cancel_pause_and_stop(self):
        t=self.repair_order()
        self.confirm.return_value=False
        self.d.repair()
        self.confirm.return_value=True
        self.a.zero=True
        self.d.repair()
        self.probe.assert_not_called()
        self.a.zero=False
        self.d.repair()
        self.a.zero=True
        self.complete()
        self.send.assert_not_called()
        self.a.zero=False
        self.d.repair()
        self.tick()
        self.d.stop()
        self.complete()
        self.assertEqual(t.usage[-1]['status'],'停止')
        self.assertFalse(ui.Desk(self.a).ticket.repairs)
        self.send.assert_called_once()

    def test_rejected_repair_keeps_product_and_costs(self):
        t=self.repair_order()
        self.send.side_effect=['[[1,"结论 S1 第 11 页"],[3,""]]',bridge.Stopped('网络中断')]
        for i in range(2):
            self.d.repair()
            self.complete()
            saved=ui.Desk(self.a).ticket
            self.assertTrue(saved.repair_status)
            self.assertEqual(saved.product(),t.replies['summary'])
            self.assertEqual(saved.usage[-1]['status'],'失败')
            self.assertEqual(self.send.call_count,i+1)
            self.assertEqual(self.confirm.call_count,i+1)

    def test_reversed_roundtrip_and_consult(self):
        t=team.Ticket('给方案',lead='claude',gemini=True)
        self.send.side_effect=['分工\n咨询Gemini：核实细节','意见一','方案二\n派给Codex：审查','意见三\n回派：核对单位','修订四','完成']
        self.d.ask(t)
        self.complete()
        calls=self.send.call_args_list
        self.assertEqual([c.args[0] for c in calls],['muse','gemini','claude','gpt','claude','muse'])
        for i,s in enumerate(('核实细节','意见一','方案二','核对单位','修订四'),1):self.assertIn(s,calls[i].args[1])
        self.assertFalse(t.pending())

    def test_models_cannot_override_permissions(self):
        self.send.side_effect=['分工\n咨询Gemini：额外请求','回答','额外要求\n回派：再来一次','汇报\n回派：再来一次']
        self.d.ask(team.Ticket('测试',return_ok=False))
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','gpt','claude','muse'])

    def test_allowed_gemini_skipped_without_question(self):
        self.d.ask(team.Ticket('测试',gemini=True))
        self.complete()
        self.assertNotIn('gemini',[c.args[0] for c in self.send.call_args_list])

    def test_named_but_off_cannot_dispatch_without_decision(self):
        self.d.editor=None
        self.d.draft='请 GeMiNi 参与'
        with patch.object(ui.messagebox,'askyesnocancel',return_value=None):
            self.d.start()
        self.probe.assert_not_called()
        self.send.assert_not_called()
        self.assertFalse(self.d.gemini)

    def test_required_gemini_survives_missing_question_and_resume(self):
        t=team.Ticket('薄荷',gemini=True,required=True)
        self.send.side_effect=['分工\n咨询Gemini：无',bridge.Stopped('限流'),'补充','初稿','回派：无','汇报']
        self.d.ask(t)
        self.complete()
        self.assertEqual(t.next,'consult')
        saved=ui.Desk(self.a).ticket
        self.assertTrue(saved.required)
        self.d.ask(saved,True)
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','gemini','gemini','gpt','claude','muse'])
        self.assertIn('独立',self.send.call_args_list[1].args[1])
        self.assertIn('补充',self.send.call_args_list[3].args[1])
        self.assertNotIn('elapsed_ms',self.send.call_args_list[-1].args[1])
        self.assertEqual(len(saved.usage),6)
        self.assertEqual(saved.usage[1]['status'],'失败')
        self.assertEqual(ui.Desk(self.a).ticket.usage,saved.usage)

    def test_no_implicit_upgrade_for_old_tickets(self):
        t=team.Ticket(**dict(task='Gemini',lead='gpt',gemini=True,return_ok=False,replies={'plan':'分工'}))
        self.assertEqual(t.next,'draft')
        self.assertFalse(t.required)
        with self.assertRaises(bridge.Stopped):team.Ticket('无授权',required=True)

    def test_named_upgrade_requires_final_confirmation_and_resets(self):
        self.d.editor=None
        self.d.draft='让 Gemini 参与，请回派一次'
        self.confirm.return_value=False
        with patch.object(ui.messagebox,'askyesnocancel',return_value=True):
            self.d.start()
        self.probe.assert_not_called()
        self.assertIn('强制参与',self.confirm.call_args.args[1])
        self.confirm.return_value=True
        self.send.side_effect=['分工','意见','初稿','回派：修订','改稿','汇报']
        self.d.start()
        self.complete()
        self.assertEqual(self.send.call_count,6)
        self.assertFalse(self.d.required or self.d.gemini)
        self.send.side_effect=['分工','初稿','审核','汇报']
        self.d.ask(team.Ticket('下一单'))
        self.complete()
        t=ui.Desk(self.a).ticket
        self.assertEqual(len(t.history[0]),6)
        self.assertNotIn('改稿',repr(t.history))
        self.assertEqual(len(t.usage),4)
        self.assertNotIn('Gemini · 1 次',usage.details(t.usage))

    def test_saver_default_three_and_four_with_manual_choice(self):
        self.d.editor=None
        self.d.draft='窗边薄荷三条提示'
        self.send.side_effect=['分工','初稿','回派：再写一遍','定稿']
        self.d.start()
        self.complete()
        self.assertTrue(self.d.ticket.saver)
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','claude','gpt','muse'])
        self.d.draft='给薄荷写三条建议'
        self.d.gemini=self.d.required=True
        self.send.side_effect=['分工','补充','初稿','回派：修改','定稿']
        self.d.start()
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list[4:]],['muse','gemini','claude','gpt','muse'])
        self.assertEqual(ui.Desk(self.a).ticket.route(),['plan','consult','draft','review','report'])

    def test_cancel_document_drops_pending_result(self):
        d=self.d
        d.page=3
        d.fields={'link':Mock(),'kind':Mock()}
        with patch.object(ui.sources,'notion',return_value=('n',[('1','资料')],'')):
            d.add_material(False)
            d.stop()
            self.complete()
        self.assertFalse(d.items)
        self.assertIn('停止读取',d.message)
        self.send.assert_not_called()

    def test_research_order_and_explicit_resume(self):
        d=self.d
        d.editor=None
        d.draft='私有问题'
        d.query='public mint'
        self.send.side_effect=['原始链接',bridge.Stopped('中断'),'整合结论','秘书已记录']
        self.confirm.return_value=False
        d.start()
        self.probe.assert_not_called()
        self.confirm.return_value=True
        d.start()
        self.complete()
        self.assertIn('public mint',self.confirm.call_args.args[1])
        saved=ui.Desk(self.a).ticket
        self.assertEqual(saved.next,'summary')
        self.assertEqual(d.query,'')
        d.ask(saved,True)
        self.complete()
        calls=self.send.call_args_list
        self.assertEqual([c.args[0] for c in calls],['claude','gemini','gemini','muse'])
        self.assertEqual([c.kwargs['search'] for c in calls],[True,False,False,False])
        self.assertNotIn('私有问题',calls[0].args[1])
        self.assertIn('原始链接',calls[2].args[1])
        self.assertIn('整合结论',calls[3].args[1])
        self.assertNotIn('原始链接',calls[3].args[1])
        self.assertIn('秘书已记录',d.ticket.notes())
        self.assertIn('文献检索',usage.details(d.ticket.usage))

    def test_research_four_and_files_stay_out_of_search(self):
        d=self.d
        d.editor=None
        d.items=[('s.pdf',[('第 3 页','附件样本'+'X'*4000)],'')]
        d.draft='文献小结'
        d.query='mint'
        d.required=True
        self.send.side_effect=['检索记录','初稿','复核','汇报','记录']
        d.start()
        self.complete()
        calls=self.send.call_args_list
        self.assertEqual([c.args[0] for c in calls],['claude','claude','gpt','gemini','muse'])
        self.assertEqual([i for i,c in enumerate(calls) if '附件样本' in c.args[1]],[1,2])
        self.assertLess(len(calls[2].args[1]),3000)
        self.assertIn('[S1 第 3 页]',calls[1].args[1])
        self.assertEqual(d.items,[])
        self.assertIn('s.pdf',ui.Desk(self.a).ticket.notes())
        self.assertFalse(d.required)

    def test_low_gpt_and_explicit_lead(self):
        self.a.data['gpt']['limits']={'windows':[dict(used=95)]}
        d=self.d
        d.editor=None
        d.draft='薄荷'
        self.send.side_effect=['分工','稿件','汇报']
        d.start()
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','claude','muse'])
        d.lead='gpt'
        d.gemini=d.required=True
        d.full='gpt'
        d.items=[('记事',[('1','x'*3000)],'')]
        t=d.proposal('薄荷',True)
        self.assertGreater(len(t.sources['gpt']),3000)
        self.assertEqual(t.roles(),('muse','gemini','gpt','claude'))
        d.query='mint'
        self.assertEqual(d.proposal('薄荷',True).roles(),('claude','gpt','gemini','muse'))

    def test_saver_limits_never_expand_permissions(self):
        options=team.options
        self.assertEqual(options('简短提示',True,True,True,False),(False,False))
        self.assertEqual(options('简短提示',False,True,True,False),(True,True))
        self.assertEqual(options('请回派一次',True,False,True,False),(False,True))
        self.assertEqual(options('论文复核',True,True,True,False),(True,True))
        self.assertEqual(options('复杂项目',True,False,False,False),(False,False))
        self.assertEqual(options('不要回派',True,False,True,False),(False,False))
        self.assertEqual(options('四人协作',True,True,True,True),(True,False))

    def test_saver_keeps_task_and_feedback_and_omits_repeated_plan(self):
        t=team.Ticket('原目标',lead='claude',gemini=True,required=True,saver=True)
        for step,s in [('plan','重复分工'),('consult','独立意见'),('draft','完整初稿')]:
            t.accept(step,s)
        self.assertNotIn('重复分工',t.prompt())
        self.assertIn('独立意见',t.prompt())
        t.accept('review','关键问题\n回派：修正单位')
        saved=team.Ticket(**t.data())
        self.assertEqual(saved.next,'revise')
        for s in ('完整初稿','关键问题','修正单位','原目标'):self.assertIn(s,saved.prompt())
        self.assertNotIn('重复分工',saved.prompt())
        saved.accept('revise','修订稿')
        self.assertIn('修订稿',saved.prompt())
        self.assertNotIn('完整初稿',saved.prompt())

    def test_missing_login_blocks_muse_too(self):
        self.probe.side_effect=lambda v,r:({'gpt':'已登录','claude':'需要登录','muse':'已保存 · 未联网验证'}, {})
        self.d.ask(team.Ticket('ABC'))
        self.complete()
        self.send.assert_not_called()
        self.assertIsNone(self.d.ticket)
        self.assertIn('Claude',self.d.message)

    def test_paid_five_hours_opt_in_is_not_saved_or_reused(self):
        self.a.data['gpt']['limits']={'windows':[dict(used=100,span=18000,reset=10**10)]}
        t=team.Ticket('课程',lead='claude',gemini=True,required=True,query='mint',return_ok=False,
                      sources={'claude':'资料','gpt':'资料'})
        self.confirm.side_effect=[True,False,True,True,True,False]
        self.d.ask(t)
        self.probe.assert_not_called()
        self.assertIn('付费额度',self.confirm.call_args.args[1])
        self.send.side_effect=['检索','草稿','通过','汇报','记录']
        self.d.ask(t)
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['claude','claude','gpt','gemini','muse'])
        self.assertNotIn('paid',t.data())
        self.d.ask(team.Ticket('下一次'))
        self.assertEqual(self.confirm.call_count,6)
        self.assertEqual(self.probe.call_count,1)

    def test_week_always_blocks_even_with_short_credit_permission(self):
        windows=[dict(used=100,span=18000),dict(used=100,span=604800)]
        self.a.data['gpt']['limits']={'windows':windows}
        self.d.ask(team.Ticket('停'))
        self.confirm.assert_not_called()
        self.assertIn('周',self.d.message)
        windows.pop()
        self.d.ask(team.Ticket('途中暂停'))
        self.tick()
        windows.append(dict(used=100,span=604800))
        self.complete()
        self.assertIn('周',self.d.message)
        self.assertTrue(ui.Desk(self.a).ticket.next)
        self.assertFalse(self.d.paid)

    def test_five_hours_runs_out_during_task_resume_requires_credit_permission(self):
        self.d.ask(team.Ticket('任务'))
        self.tick()
        self.a.data['gpt']['limits']={'windows':[dict(used=100,span=18000)]}
        self.complete()
        self.assertEqual(self.d.ticket.next,'draft')
        self.assertEqual(self.send.call_count,1)
        self.d.ask(self.d.ticket,True)
        self.complete()
        self.assertEqual(self.confirm.call_count,3)
        self.assertFalse(self.d.ticket.next)

    def test_solo_never_requires_credit_permission(self):
        self.a.data['gpt']['limits']={'windows':[dict(used=100,span=18000)]}
        self.d.ask(team.Ticket('简单任务',lead='claude',solo=True,return_ok=False))
        self.complete()
        self.assertEqual(self.confirm.call_count,1)
        self.assertEqual(self.send.call_count,3)

    def test_quota_stops_running_and_blocks_new_tasks(self):
        self.a.zero=True
        self.d.ask(team.Ticket('ABC'))
        self.confirm.assert_not_called()
        self.a.zero=False
        self.d.ask(team.Ticket('ABC'))
        self.tick()
        self.tick()
        self.a.data['gpt']['limits']={'windows':[dict(used=100,span=604800,reset=10**10)]}
        self.complete()
        self.assertEqual(self.send.call_count,2)
        self.assertIn('额度',self.d.message)
        d=ui.Desk(self.a)
        self.assertEqual(d.ticket.next,'draft')
        self.assertFalse(d.running)
        self.a.data['gpt']['limits']=None
        self.assertFalse(self.callbacks)

    def test_stop_during_preflight_and_active_request(self):
        t=team.Ticket('检查')
        self.d.ask(t)
        self.d.stop()
        self.complete()
        self.send.assert_not_called()
        self.d.ask(t)
        self.tick()
        self.d.worker.join(1)
        self.d.close()
        self.complete()
        self.assertEqual(self.send.call_count,1)
        self.assertEqual(t.next,'plan')

    def test_partial_failure_and_explicit_resume(self):
        self.send.side_effect=['分工','初稿',bridge.Stopped('已限流'),'答复','汇报']
        self.d.ask(team.Ticket('ABC'))
        self.complete()
        self.assertEqual(self.send.call_count,3)
        self.assertEqual(self.d.ticket.next,'review')
        self.assertIn('已限流',self.d.message)
        self.d.ask(self.d.ticket,True)
        self.complete()
        self.assertEqual(self.confirm.call_count,2)
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['muse','gpt','claude','claude','muse'])

    def test_rejected_reply_keeps_its_cost_on_disk(self):
        t=team.Ticket('文献小结',lead='claude',gemini=True,query='mint',return_ok=False)
        self.send.side_effect=['见 https://example.org/a','汇报忘了写链接']
        self.d.ask(t)
        self.complete()
        self.assertIn('缺少来源',self.d.message)
        saved=ui.Desk(self.a).ticket  # 相当于关掉小屋再打开
        self.assertEqual(saved.next,'summary')
        self.assertEqual([(r['step'],r['status']) for r in saved.usage],[('search','完成'),('summary','失败')])

    def test_quota_gone_on_the_last_step_still_counts_as_done(self):
        for gone in ('zero','budget','inflight'):
            with self.subTest(gone):
                self.a.zero=False
                self.send.side_effect=['分工','初稿','答复\n回派：无','最终']
                self.d.budget.book.clear()
                self.d.ask(team.Ticket('任务'))
                for _ in range(4):self.tick()
                self.d.worker.join(1)
                if gone=='inflight':self.a.zero=True  # 最后一份回复已经到手，只是还没来得及收
                else:
                    accept=self.d.ticket.accept
                    def last(step,text):
                        accept(step,text)
                        if gone=='zero':self.a.zero=True
                        else:self.d.budget.row()['total']=ui.UNIT*3
                    self.d.ticket.accept=last
                self.complete()
                self.assertFalse(self.d.ticket.next)
                self.assertIn('Muse 已汇报',self.d.message)

    def test_owner_word_limit_reaches_only_the_final_step(self):
        t=team.Ticket('复习卡，Gemini 汇报控制在 300 字内',lead='claude',gemini=True,required=True,query='mint',return_ok=False,
                      sources={'claude':'[S1 第 11 页] 甲\n[S1 第 12 页] 乙','gpt':'[S1 第 11 页] 甲'},names=['讲义.pdf'])
        seen={}
        for step,s in dict(search='论文在 85–106 页\nhttps://example.org/a',draft='见 S1 第 11、12 页，另有论文 pp. 85-106。',review='通过',
                           summary='见 S1 第 11–12 页 https://example.org/a',record='好').items():
            seen[step]=t.prompt()
            t.accept(step,s)
        self.assertIn('成品限 300 字',seen['summary'])
        self.assertNotIn('450',seen['summary'])
        self.assertIn('必须原样保留的出处：S1 第 11–12 页。',seen['summary'])  # 期刊页码不逼着留
        for step in ('draft','review','record'):self.assertIn('只约束最终交付',seen[step])
        self.assertNotIn('300',seen['search'])
        self.assertEqual(t.check(),[])
        plain=team.Ticket('随便写写',lead='claude')
        for step in ('plan','draft','review'):
            self.assertNotIn('只约束最终交付',plain.prompt())
            plain.accept(step,'好\n回派：无')
        self.assertIn('限 600 字',plain.prompt())

    def test_check_reports_length_and_sources_without_new_calls(self):
        t=team.Ticket('复习卡，Gemini 汇报控制在 300 字内',lead='claude',gemini=True,query='mint',return_ok=False,
                      sources={'claude':'[S1 第 11 页] 甲\n[S1 第 12 页] 乙\n[S1 第 13 页] 丙'},names=['讲义.pdf'])
        self.send.side_effect=['论文 85–106 页 https://example.org/a','见 S1 第 11–13 页，论文 pp. 85-106',
                               '字'*401+'，第 11 至 12 页，另见 S3 第 40 页 https://example.org/a','记录']
        self.d.ask(t)
        self.complete()
        self.assertEqual(self.send.call_count,4)
        self.assertIn('超过 300',self.d.message)
        found='；'.join(t.check())
        for s in ('缺 S1','缺页码 13','S3 查无出处','第 40 页查无出处'):self.assertIn(s,found)
        self.assertNotIn('85',found)
        self.assertEqual(ui.Desk(self.a).ticket.check(),t.check())  # 重开后照样提醒

    def test_note_after_the_report_is_not_counted(self):
        t=team.Ticket('汇报 30 字以内',lead='claude',return_ok=False)
        for step,s in dict(plan='分',draft='稿',review='过',report='薄荷少浇水。\n**附注：**'+'分工说明'*20).items():t.accept(step,s)
        self.assertEqual(t.product(),'薄荷少浇水。')
        self.assertEqual(t.check(),[])

    def test_journal_pages_are_not_demanded_without_material(self):
        t=team.Ticket('综述',lead='gpt',gemini=True,query='mint',return_ok=False)
        t.accept('search','见 85–106 页 https://example.org/a')
        t.accept('draft','论文第 85–106 页 https://example.org/a')
        self.assertNotIn('必须原样保留',t.prompt())
        t.accept('summary','结论 https://example.org/a')
        self.assertEqual(t.check(),[])

    def test_impossible_length_is_said_out_loud(self):
        t=team.Ticket('写一篇 3000 字的论文')
        self.assertNotIn('3000 字（',t.size(600))
        self.confirm.return_value=False
        self.d.ask(t)
        self.assertIn('一次写不完',self.confirm.call_args.args[1])
        self.d.ask(team.Ticket('汇报 300 字内'))
        self.assertIn('最多 300 字',self.confirm.call_args.args[1])
        self.send.assert_not_called()

    def test_debate_order_and_blind_openings(self):
        for gemini,order in ((False,['claude','gpt','claude','gpt','muse']),(True,['claude','gpt','gemini','claude','gpt','muse'])):
            with self.subTest(gemini):
                self.send.reset_mock()
                d=self.d
                d.editor=None
                d.switch('debate')
                d.draft='论文该不该换成案例研究'
                d.gemini=d.required=gemini
                self.send.side_effect=['正方开场白','反方开场白',*(['证据甲'] if gemini else []),'正方反驳词','反方反驳词','总结']
                self.confirm.return_value=False
                d.start()
                self.send.assert_not_called()
                self.confirm.return_value=True
                d.start()
                self.assertIn(f'最多发起 {len(order)} 次',self.confirm.call_args.args[1])
                self.assertIn('Claude 正方开场 → Codex 反方开场',self.confirm.call_args.args[1])
                self.complete()
                calls=self.send.call_args_list
                self.assertEqual([c.args[0] for c in calls],order)
                self.assertNotIn('正方开场白',calls[1].args[1])
                self.assertIn('反方开场白',calls[-3].args[1])
                for s in ('正方开场白','反方开场白','正方反驳词','反方反驳词'):self.assertIn(s,calls[-1].args[1])
                self.assertIn('辩论结束',d.message)
                self.assertEqual(d.kind,'')
                saved=ui.Desk(self.a).ticket
                self.assertEqual((saved.kind,saved.next,saved.final),('debate',None,'judge'))
                self.assertIn('辩论总结',usage.details(saved.usage))

    def test_debate_side_and_equal_material(self):
        d=self.d
        d.editor=None
        d.switch('debate')
        d.lead='gpt'
        d.items=[('讲义.pdf',[(f'第 {i} 页','资料'*200) for i in range(1,40)],'')]
        t=d.proposal('甲还是乙',True)
        self.assertEqual([t.who(k) for k in t.route()],['gpt','claude','gpt','claude','muse'])
        self.assertEqual(t.sources['gpt'],t.sources['claude'])
        self.assertLessEqual(len(t.sources['gpt']),4000)

    def test_quiz_needs_no_muse_and_keeps_cards_when_probe_fails(self):
        self.d.budget.row()['total']=ui.UNIT*3
        part=Mock()
        self.a.nook={'quiz':part}
        t=team.Ticket('看《讲义》出题',lead='claude',return_ok=False,kind='quiz',names=['讲义'],sources={'claude':'S1 第 3 页 内容','gpt':'内容'})
        self.send.side_effect=['题1｜甲？\n答1｜乙\n据1｜S1 第 3 页\n题2｜没答案',bridge.Stopped('限流'),'追1｜丙？']
        self.d.ask(t)
        self.complete()
        self.assertEqual([c.args[0] for c in self.send.call_args_list],['claude','gpt'])
        self.assertEqual(part.receive.call_count,1)
        self.assertEqual(t.next,'probe')
        self.d.ask(ui.Desk(self.a).ticket,True)
        self.complete()
        self.assertEqual(part.receive.call_count,2)
        self.assertIn('题出好了',self.d.message)
        self.assertIn('有 1 题不完整',self.d.message)
        self.d.ask(team.Ticket('普通任务'))  # 有 Muse 的单照样拦住
        self.assertIn('预算',self.d.message)
        self.assertEqual(self.send.call_count,3)

    def test_unreadable_quiz_pauses_and_is_billed(self):
        self.send.side_effect=['抱歉，我来说说这本书。']
        self.d.ask(team.Ticket('出题',lead='claude',return_ok=False,kind='quiz'))
        self.complete()
        self.assertIn('没认出',self.d.message)
        self.assertEqual(ui.Desk(self.a).ticket.usage[0]['status'],'失败')

    def test_kinds_stay_within_the_rules_and_old_versions_can_read_plain_orders(self):
        for bad in (dict(kind='x'),dict(kind=1),dict(kind='debate'),dict(kind='debate',return_ok=False,gemini=True),
                    dict(kind='quiz',return_ok=False),dict(kind='quiz',lead='claude',return_ok=False,gemini=True,required=True),
                    dict(kind='debate',return_ok=False,query='mint',gemini=True,required=True)):
            with self.assertRaises(bridge.Stopped):team.Ticket('x',**bad)
        self.assertEqual(set(team.Ticket('x').data()),{'task','lead','gemini','return_ok','replies','required','usage','history','saver',
                                                      'solo','query','sources','names'})
        self.assertEqual(team.Ticket('x',return_ok=False,kind='debate').data()['kind'],'debate')
        self.assertEqual(team.NORMAL,('plan','consult','draft','review','revise','report'))
        self.assertTrue(all(' · ' not in s for s in team.STEPS.values()))  # 小人头上的字按它切分

    def test_shelf_trouble_never_breaks_the_order(self):
        part=Mock()
        part.receive.side_effect=OSError('磁盘满了')
        self.a.nook={'shelf':part}
        self.d.ask(team.Ticket('任务'))
        self.complete()
        self.assertFalse(self.d.ticket.next)
        self.assertIn('书架保存失败',self.d.message)
        self.assertEqual(part.receive.call_count,1)

    def test_storage_error_self_stops(self):
        with patch.object(self.d,'save_ticket',side_effect=OSError()):
            self.d.ask(team.Ticket('任务'))
            self.complete()
            self.send.assert_not_called()

    def test_invalid_history(self):
        for data in (dict(task=' '),dict(task='x',lead='muse'),dict(task='a',gemini=1),
                     dict(task='x',replies={'report':'跳过'}),dict(task='a'*2401)):
            with self.assertRaises(bridge.Stopped):team.Ticket(**data)


class Limits(unittest.TestCase):
    def test_owner_word_limits(self):
        table=[('整理复习卡，Gemini 汇报控制在 300 字内',(0,300,'字')),('把这篇 5000 字的论文压缩到 300 字',(0,300,'字')),
               ('写一篇约 800 字的论文',(680,920,'字')),('总结课件，300-500 字',(300,500,'字')),('汇报 300 到 500 字',(300,500,'字')),
               ('不少于 500 字',(500,None,'字')),('最终汇报三百字以内',(0,300,'字')),('控制在一千五百字以内',(0,1500,'字')),
               ('字数 1,000 字左右',(850,1150,'字')),('write a 500-word summary',(0,500,'词')),('no more than 1,500 words',(0,1500,'词')),
               ('分工和初稿各 200 字，最终汇报 300 字',(0,300,'字')),('最终汇报 300 字以内，Muse 记录 100 字以内',(0,300,'字')),
               ('写个总结（300 字以内）',(0,300,'字')),('不要超过 250 个字',(0,250,'字')),('先写 500 字初稿，再压到 300 字',(0,300,'字')),
               ('全文 800 字，其中摘要不超过 100 字',(0,800,'字')),('含标题不超过 300 字',(0,300,'字')),('300～500字',(300,500,'字')),
               ('分成 3 部分，300 字以内',(0,300,'字')),('300 字以上',(300,None,'字')),('2000 字符以内',(0,2000,'字符')),
               ('每张卡 80 字以内',None),('标题不超过 20 字',None),('这篇报告有 5000 字，帮我看看',None),('我有一篇 5000 字的论文，帮我总结',None),
               ('总结这篇 5000 字的论文',None),('文件 300 字节',None),('讲两个字的来历',None),('读第 300 页',None),('整理明天的课',None),
               ('300 字内容我已经写好',None),('写一篇千字文',None)]
        for task,want in table:
            with self.subTest(task):self.assertEqual(check.word_limit(task),want)

    def test_a_long_run_of_digits_does_not_freeze_typing(self):
        """预览每按一个键都算一次，粘进一长串数字也要马上有反应。"""
        for c in '1一千':
            start=time.perf_counter()
            check.word_limit(c*1000)
            self.assertLess(time.perf_counter()-start,1,c)

    def test_counting_and_page_spelling(self):
        self.assertEqual(check.count('薄荷 mint tea，2026 年 https://example.org/a/b'),6)
        self.assertEqual(check.count("It's a mint leaf, 薄荷",'词'),4)
        for s in ('第 11–13 页','第11、12、13页','pp. 11-13','第 11 页至第 13 页','第 11 · OCR 页，第 12-13 页'):
            self.assertEqual(check.pages(s),{11,12,13},s)
        self.assertEqual(check.pages('共 12 页'),set())
        self.assertEqual(check.marks('S1第3页、MS2、S12、（S3）'),{1,3})
        self.assertEqual(check.spans({1,2,3,7}),'1–3、7')


class Adapters(unittest.TestCase):
    def test_subscriptions_include_cache_once_and_no_fake_bill(self):
        meter=dict(at=1,elapsed_ms=250)
        events=[dict(type='item.completed',item=dict(type='agent_message',text='初稿')),
                dict(type='turn.completed',usage=dict(input_tokens=90,cached_input_tokens=70,output_tokens=10))]
        bridge.parse_cli('gpt',b'\n'.join(json.dumps(e).encode() for e in events),meter)
        a=usage.receipt('draft','gpt',meter,None,'完成')
        obj=dict(subtype='success',result='审核',total_cost_usd=1,
                 usage=dict(input_tokens=10,cache_read_input_tokens=20,cache_creation_input_tokens=5,output_tokens=7))
        bridge.parse_cli('claude',json.dumps(obj),meter)
        b=usage.receipt('review','claude',meter,None,'完成')
        self.assertEqual((a['input'],a['output'],b['input'],b['output']),(90,10,35,7))
        self.assertEqual((a['read'],b['read'],b['write']),(70,20,5))
        self.assertIn('72.0%',usage.cache_stats([a,b]))
        self.assertIn('新读 35',usage.cache_stats([a,b]))
        self.assertEqual(usage.fee([a,b]),usage.FREE)
        self.assertNotIn('审核',repr(b))

    def test_google_thoughts_and_meta_billing(self):
        meter=dict(at=10,elapsed_ms=500)
        with patch('http.client.HTTPSConnection') as cls:
            con=cls.return_value
            resp=con.getresponse.return_value
            resp.status=200
            resp.read.return_value=json.dumps(dict(usageMetadata=dict(promptTokenCount=120,
                cachedContentTokenCount=20,candidatesTokenCount=30,thoughtsTokenCount=10),
                candidates=[dict(finishReason='STOP',content=dict(parts=[dict(text='补充')]))])).encode()
            bridge.run_api('gemini','dummy','任务',threading.Event(),meter=meter)
            self.assertEqual(con.request.call_count,1)
        g=usage.receipt('consult','gemini',meter,None,'完成')
        self.assertEqual((g['input'],g['output'],g['cost']),(120,40,68400))
        self.assertEqual(g['read'],20)
        bill=dict(model='Ember',sent=True,hold=80000,usage=dict(prompt_tokens=100,completion_tokens=20))
        m=usage.receipt('plan','muse',meter,bill,'完成')
        self.assertEqual(m['cost'],11200)
        page=usage.details([g,m])
        self.assertIn('共调用 2 次    ·    不到 £0.0001\n',page)  # 总数好读就行
        self.assertEqual([usage.money(n) for n in (986_000,0,12_345_678)],['约 £0.0010','没花钱','约 £0.0123'])
        self.assertIn('约 £0.0000684',page)  # 每一步留着准数
        bill['usage']=None
        unknown=usage.receipt('report','muse',meter,bill,'停止')
        self.assertIn('预留',usage.fee([unknown]))
        self.assertIsNone(unknown['cost'])
        lost=usage.receipt('consult','gemini',dict(at=10,elapsed_ms=1),None,'失败')
        self.assertEqual(usage.fee([m,unknown,lost]),'不到 £0.0001，最多再加 £0.0001（预留），1 次费用不清楚')
        self.assertEqual(usage.fee([m,unknown,lost],True),'不到 £0.0001，2 次费用没算准')
        cut=usage.receipt('draft','claude',dict(at=10,elapsed_ms=1),None,'输出截断')
        page=usage.details([cut,m,unknown,lost])
        self.assertEqual(cut['status'],'输出截断')  # 存盘的词不变，退回旧版也认得
        for word in ('未核实','未命中','尝试','截断','CLI'):self.assertNotIn(word,page)

    def test_cache_old_unknown_and_impossible(self):
        meter=dict(at=10,elapsed_ms=500,usage=dict(input_tokens=50,output_tokens=20,cached_input_tokens=51))
        row=usage.receipt('draft','gpt',meter,None,'完成')
        self.assertIsNone(row['read'])
        row.pop('read')
        row.pop('write')
        self.assertIn('其中复用 —',usage.details([row]))
        bill=dict(model='Ember',sent=True,hold=80000,usage=dict(prompt_tokens=100,completion_tokens=20,
                  prompt_tokens_details={'cached_tokens':45}))
        m=usage.receipt('plan','muse',meter,bill,'完成')
        self.assertEqual(m['read'],45)
        self.assertIn('45.0%',usage.cache_stats([m]))
        self.assertNotIn('45.0%',usage.cache_stats([row,m]))

    def test_cli_response_integrity(self):
        rows=[dict(type='item.completed',item=dict(type='agent_message',text='答复')),dict(type='turn.completed')]
        data=[json.dumps(x).encode() for x in rows]
        self.assertEqual(bridge.parse_cli('gpt',b'\n'.join(data)),'答复')
        with self.assertRaises(bridge.Stopped):bridge.parse_cli('gpt',data[0])
        self.assertEqual(bridge.parse_cli('claude',b'{"subtype":"success","result":"ok"}'),'ok')
        with self.assertRaises(bridge.Stopped):bridge.parse_cli('claude',b'{"subtype":"success","is_error":true}')

    def test_api_endpoints_and_redirection(self):
        import http.client
        with patch.object(http.client,'HTTPSConnection') as cls:
            con=cls.return_value
            resp=con.getresponse.return_value
            resp.status=200
            resp.read.return_value=b'{"choices":[{"finish_reason":"stop","message":{"content":"ok"}}]}'
            self.assertEqual(bridge.run_api('muse','dummy','task',threading.Event()),'ok')
            self.assertEqual(cls.call_args.args[0],'api.meta.ai')
            self.assertEqual(con.request.call_args.kwargs['headers']['Authorization'],'Bearer dummy')
            resp.read.return_value=b'{"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"ok"}]}}]}'
            self.assertEqual(bridge.run_api('gemini','dummy','task',threading.Event()),'ok')
            self.assertEqual(cls.call_args.args[0],'generativelanguage.googleapis.com')
            self.assertEqual(con.request.call_args.kwargs['headers']['x-goog-api-key'],'dummy')
            for status in (302,401,403,429,503):
                resp.status=status
                with self.assertRaises(bridge.Stopped):bridge.run_api('muse','dummy','task',threading.Event())
            self.assertEqual(con.request.call_count,7)

    def test_cancel_before_network(self):
        stop=threading.Event()
        stop.set()
        with patch.object(bridge,'run_api') as http,patch.object(bridge,'run_cli') as cli:
            for k in bridge.LABEL:
                with self.assertRaises(bridge.Stopped):bridge.send(k,'未知',stop,Mock(),{})
            http.assert_not_called()
            cli.assert_not_called()

    def test_cli_isolation(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'dummy','ANTHROPIC_BASE_URL':'local','MODEL_API_KEY':'dummy'}):
            env=bridge.environment()
            for k in ('OPENAI_API_KEY','ANTHROPIC_BASE_URL','MODEL_API_KEY'):self.assertNotIn(k,env)
        c=bridge.command('claude','test')
        self.assertEqual(c[c.index('--tools')+1],'')
        self.assertIn('--safe-mode',c)
        g=bridge.command('gpt','test')
        self.assertIn('read-only',g)
        self.assertIn('--no-subagents',g)
        self.assertIn('--ephemeral',g)
        self.assertIn('shell_tool',g)

    @unittest.skipUnless(os.name=='nt','Windows only')
    def test_protected_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault=bridge.Vault(tmp)
            key='test-credential-for-local-roundtrip'
            vault.set_key('muse',key)
            self.assertNotIn(key.encode(),vault.file('muse').read_bytes())
            self.assertEqual(vault.get('muse'),key)
            vault.set_key('muse',None)
            self.assertIsNone(vault.get('muse'))
