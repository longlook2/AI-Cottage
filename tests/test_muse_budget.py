from unittest import TestCase
from unittest.mock import patch
import tempfile
import threading
import json
from src.team.team import Ticket
from src.team.team_bridge import run_api,Stopped
from src.usage.muse_budget import Budget,choose,price,CAP,WARN
from src.ui.wharf import moment


class Meter(TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home=d.name
        self.b=Budget(d.name)

    def test_routes_and_pricing(self):
        t=Ticket('整理今日安排')
        self.assertEqual(choose(t),'Ember')
        t.replies['review']='存在分歧，需要裁决'
        self.assertEqual(choose(t),'Spark')
        self.assertEqual(choose(Ticket('重要论文')),'Spark')
        for task in ('帮我写课程报告','完成一份课程分析报告'):
            self.assertEqual(choose(Ticket(task)),'Spark',task)
        for task in ('整理课程安排','写一份日常工作报告','看看课程表，再写报告'):
            self.assertEqual(choose(Ticket(task)),'Ember',task)
        usage=dict(prompt_tokens=100,completion_tokens=20,prompt_tokens_details=dict(cached_tokens=10))
        self.assertEqual(price('Ember',usage),90*56+20+20*280)
        self.assertEqual(price('Spark',usage),90*1000+1200+20*3400)

    def test_small_window_line_is_readable(self):
        row=self.b.row()
        for total,expected in ((0,'没花钱'),(18704,'不到 £0.01'),(CAP//10,'≈£0.30/£3'),(CAP,'暂停')):
            row['total']=total
            self.assertIn(expected,self.b.brief())
            self.assertIn(expected,self.b.month())

    def test_real_adapter_mock_transport(self):
        with patch('http.client.HTTPSConnection') as cls:
            con=cls.return_value
            resp=con.getresponse.return_value
            resp.status=200
            resp.read.return_value=b'{"usage":{"prompt_tokens":120,"completion_tokens":80},"choices":[{"finish_reason":"stop","message":{"content":"result"}}]}'
            for task,model in [('日常','muse-ember-1.1'),('重要','muse-spark-1.3')]:
                b=self.b.reserve(Ticket(task),task)
                run_api('muse','dummy',task,threading.Event(),b)
                self.assertEqual(json.loads(con.request.call_args.kwargs['body'])['model'],model)
                self.b.settle(b)
            self.assertEqual(self.b.row()['total'],120*1056+80*3680)
            self.assertEqual(self.b.row()['uncertain'],0)

    def test_unpaid_account_is_explained_and_not_counted(self):
        with patch('http.client.HTTPSConnection') as cls:
            resp=cls.return_value.getresponse.return_value
            for status,counted in ((402,False),(500,True)):  # 服务器出错时说不准有没有计费，仍然预留
                resp.status=status
                before=self.b.row()['total']
                bill=self.b.reserve(Ticket('日常'),'日常')
                with self.assertRaises(Stopped) as e:
                    run_api('muse','dummy','日常',threading.Event(),bill)
                self.b.settle(bill)
                self.assertEqual(self.b.row()['total']>before,counted,status)
                self.assertEqual('付款方式' in str(e.exception),status==402)
            self.assertEqual(self.b.row()['uncertain'],bill['hold'])

    def test_warning_once_and_block(self):
        self.b.row()['total']=WARN-1
        for n in range(2):
            b=self.b.reserve(Ticket('一般'),'x')
            b.update(sent=True,usage=dict(prompt_tokens=100,completion_tokens=10))
            self.assertEqual(bool(self.b.settle(b)),n==0)
            self.b=Budget(self.home)
        self.b.row()['total']=CAP-1
        with self.assertRaises(Stopped):self.b.reserve(Ticket('重要'),'x')
        self.b.row()['total']=CAP
        self.assertTrue(self.b.guard())

    def test_truncated_plan_and_manual_resume(self):
        from src.team import team_usage
        t=Ticket('薄荷',gemini=True,required=True,saver=True)
        with patch('http.client.HTTPSConnection') as cls:
            con=cls.return_value
            resp=con.getresponse.return_value
            resp.status=200
            resp.read.return_value=b'{"usage":{"prompt_tokens":169,"completion_tokens":1250},"choices":[{"finish_reason":"length","message":{"content":"partial"}}]}'
            b=self.b.reserve(t,'x')
            with self.assertRaisesRegex(Stopped,'1250'):
                run_api('muse','dummy','x',threading.Event(),b)
            self.assertEqual(con.request.call_count,1)
            body=json.loads(con.request.call_args.kwargs['body'])
            self.assertEqual((body['reasoning_effort'],body['max_completion_tokens']),('minimal',1250))
            self.b.settle(b)
            self.assertEqual(self.b.row()['total'],359464)
            t.usage.append(team_usage.receipt('plan','muse',dict(at=1,elapsed_ms=1),b,'失败'))
            self.assertEqual(t.usage[0]['status'],'输出截断')
            self.assertEqual(t.next,'plan')
            retry=self.b.reserve(Ticket(**t.data()),'x')
            self.assertEqual(retry['hold'],513*56+2048*280)
            resp.read.return_value=b'{"usage":{"prompt_tokens":169,"completion_tokens":120},"choices":[{"finish_reason":"stop","message":{"content":"ok"}}]}'
            reply=run_api('muse','dummy','x',threading.Event(),retry)
            self.assertEqual(json.loads(con.request.call_args.kwargs['body'])['max_completion_tokens'],2048)
            self.b.settle(retry)
            self.assertEqual(self.b.row()['uncertain'],0)
            t.accept('plan',reply)
            self.assertEqual(t.next,'consult')

    def test_legacy_limit_only_applies_to_matching_step(self):
        t=Ticket('薄荷',usage=[dict(who='muse',model='Ember',step='plan',status='失败',output=1250)])
        self.b.row()['total']=CAP-500000
        with self.assertRaises(Stopped):self.b.reserve(t,'x')
        for step in ('plan','draft','review'):t.accept(step,'好')
        self.assertEqual(self.b.reserve(t,'x')['limit'],1250)

    def test_midnight_and_pending(self):
        with patch('src.usage.muse_budget.time.time',return_value=moment('2026-06-30T22:59:00Z')):
            b=self.b.reserve(Ticket('例会'),'x')
            b['sent']=True
            self.b.settle(b)
            self.assertEqual(Budget(self.home).row()['total'],b['hold'])
        with patch('src.usage.muse_budget.time.time',return_value=moment('2026-06-30T23:01:00Z')):
            self.assertEqual(self.b.row()['total'],0)

    def test_corrupt_blocks(self):
        self.b.path.write_text('bad',encoding='utf8')
        with self.assertRaises(Stopped):Budget(self.home).reserve(Ticket('一般'),'x')
