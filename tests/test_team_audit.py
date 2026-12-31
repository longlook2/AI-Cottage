"""成品验收只用构造的摘录和答复。"""
import unittest
from unittest.mock import patch

from src.activities import shelf
from src.team import team_repair
from src.team.team_bridge import Stopped
from src.team.team import Ticket


def report(body, task='整理材料', draft='草稿', **kw):
    t=Ticket(task,return_ok=False,**kw)
    for step in t.route():
        t.accept(step,{'draft':draft,'report':body,'review':'通过'}.get(step,'分工'))
    return t


class Acceptance(unittest.TestCase):
    def test_repair_only_needed_lines_and_keep_versions(self):
        t=report('原句\n风险\n附注：原注','必须包含：风险、收益。')
        team_repair.apply(t,'[[1,"无关改写"],[2,"风险和收益"]]')
        self.assertEqual(t.product(),'原句\n风险和收益')
        self.assertEqual(t.audit().status,'规则通过')
        self.assertIn('原注',t.notes())
        self.assertIn('Claude · 验收返工',t.notes())
        b=shelf.bind(Ticket(**t.data()))
        self.assertTrue(shelf.valid(b))
        self.assertIn('风险和收益',shelf.markdown(b))
        self.assertIn('原注',shelf.markdown(b,True))
        self.assertNotIn('原注',shelf.source(b))
        with self.assertRaises(Stopped):team_repair.prompt(t)

    def test_partial_repair_only_remaining_items_next_time(self):
        t=report('甲'*50,'30 字以内。必须包含：风险。')
        team_repair.apply(t,'[[1,"缩短原句"]]')
        self.assertEqual(len(t.check()),1)
        self.assertNotIn('超过 30',team_repair.prompt(t))
        team_repair.apply(t,'[[1,"缩短原句，留意风险"]]')
        self.assertEqual(t.audit().status,'规则通过')
        self.assertEqual(len(t.repairs),2)
        self.assertIn('返工 2',shelf.steps(shelf.bind(t)))

    def test_invalid_or_regressive_repairs_are_atomic(self):
        t=report('风险待核实\n\n字'*5,'汇报 20 字内。必须包含：风险。')
        for edit in ['[[1,"改"],[1,"改"]]', '[[0,"改"]]', '[[2,"改"]]', '[[true,"改"]]',
                     '[[55,"改"]]', '[]', '整篇重写', '[[1,"风险"]]', '[[1,"风险待核实，加长内容"]]']:
            with self.subTest(edit=edit),self.assertRaises(Stopped):
                team_repair.apply(t,edit)
            self.assertFalse(t.repairs)
        t=report('1. 甲\n2. 乙','列出三条建议')
        with self.assertRaises(Stopped):team_repair.apply(t,'[[1,"甲"],[2,"乙"]]')
        self.assertFalse(t.repairs)

    def test_quiz_repair_uses_same_questions_and_probes(self):
        t=Ticket('出题',lead='claude',kind='quiz',return_ok=False)
        t.accept('quiz','题1｜什么？\n答1｜内容\n据1｜依据\n题2｜为什么？')
        t.accept('probe','追1｜如果呢？\n追2｜再想想？')
        team_repair.apply(t,'[[4,"题2｜为什么？\\n答2｜理由\\n据2｜材料"]]')
        self.assertIn('理由',shelf.finished(shelf.bind(t)))
        self.assertIn('再想想',shelf.source(shelf.bind(t)))
        self.assertEqual(t.audit().status,'规则通过')

    def test_repair_cannot_drop_valid_citation_or_swap_url(self):
        t=report('甲'*55+'\nS1 第 3 页\nS2 第 4 页','汇报 30 字内',
                 names=['a','b'],sources={'claude':'[S1 第 3 页] 甲\n[S2 第 4 页] 乙'})
        with self.assertRaises(Stopped):team_repair.apply(t,'[[1,"甲"],[3,""]]')
        self.assertFalse(t.repairs)
        t=report('甲'*55+'\nhttps://example.org/a','汇报 30 字内，见 https://example.org/a')
        with self.assertRaises(Stopped):team_repair.apply(t,'[[1,"甲"],[2,"https://example.org/b"]]')
        self.assertFalse(t.repairs)

    def test_wrong_document_and_repeated_hallucination(self):
        sources={'claude':'[S1 第 11 页] 甲\n[S2 第 12 页] 乙','gpt':'[S1 第 13 · OCR 页] 丙'}
        bad='S1 第 12 页；S2 第 11 页；S1 第 40 页；S3 第 13 页。'
        t=report(bad,draft=bad,names=['a','b'],sources=sources)
        issues=' '.join(t.check())
        for s in ('S1 第 12','S2 第 11','40','S3 查无出处'):
            self.assertIn(s,issues)
        good=report('S1 第 11、13 页；S2 第 12 页。',names=['a','b'],sources=sources)
        self.assertEqual(good.check(),[])

    def test_missing_even_when_draft_omits_citations(self):
        t=report('结论',task='保留页码和原始链接',names=['课件'],sources={'gpt':'[S1 第 11 页] 内容'})
        self.assertIn('页码',t.audit().text())
        self.assertIn('链接',t.audit().text())
        self.assertEqual(t.audit().status,'需修改')

    def test_notion_numbers_and_embedded_source_text(self):
        t=report('见 S1 条目 9',names=['Notion'],sources={'claude':'[S1 条目 3] 文本中写着 [S1 条目 9]'})
        self.assertIn('条目 9',' '.join(t.check()))

    def test_research_length_and_open_questions(self):
        t=Ticket('复习卡，Gemini 汇报控制在 300 字内，保留页码和原始链接',lead='claude',gemini=True,
                 required=True,query='example',return_ok=False,names=['课件'],sources={'claude':'[S1 第 11 页] 材料'})
        with patch('src.team.team_bridge.send') as send:
            for k,v in dict(search='文献 https://example.org/a',draft='S1 第 11 页',review='卷号待核实',
                            summary='甲'*403+'\nhttps://example.org/a',record='已记录').items():
                t.accept(k,v)
            a=Ticket(**t.data()).audit()
            for s in ('403 字','超过 300','缺页码 11','链接','待核实','复核'):
                self.assertIn(s,a.text())
            self.assertEqual(a.status,'需修改')
            self.assertNotIn('甲'*10,a.text())
            send.assert_not_called()

    def test_task_requirements_and_ambiguity(self):
        t=report('一、利率\n二、期限',task='列出三条建议，必须包含：利率、期限、风险。')
        self.assertIn('风险',t.audit().text())
        self.assertIn('3 条',t.audit().text())
        self.assertEqual(t.audit().status,'需修改')
        good=report('1. 利率\n2. 期限\n3. 风险',task=t.task)
        self.assertEqual(good.audit().status,'规则通过')
        self.assertEqual(report('利率和期限、风险',task=t.task).audit().status,'待核实')
        self.assertEqual(report('好的').audit().status,'待核实')
        self.assertEqual(Ticket('还没开始').audit().status,'待交付')

    def test_archive_omits_source_and_markdown_includes_verdict(self):
        t=report('第 9 页',names=['a'],sources={'gpt':'[S1 第 1 页] 私有摘录'})
        book=shelf.bind(t)
        self.assertIn('需修改',book['audit'])
        self.assertIn('成果验收',shelf.markdown(book))
        self.assertNotIn('私有摘录',str(book))
        del book['audit']
        self.assertTrue(shelf.valid(book))

    def test_realistic_requests_and_tables(self):
        task='请给我三条建议，必须包含：利率、风险，汇报 300 字以内。用表格展示。'
        t=report('建议',task)
        self.assertIn('3 条',t.audit().text())
        self.assertIn('表格',t.audit().text())
        table='|建议|风险|\n|---|---|\n|利率|高|\n|回报|低|\n|期限|中|'
        self.assertEqual(report(table,task).audit().status,'规则通过')
        self.assertEqual(report('风险', '只写 30 字以内，不要用表格，也不需要保留链接。').audit().status,'规则通过')

    def test_unknown_and_malformed_references_do_not_get_green_status(self):
        kw={'names':['a'],'sources':{'gpt':'[S1 第 1 页] 内容'}}
        for body in ['S1 第 1 页；S10 第 1 页','S1 第 1 页；第 10 页','S1 第 1 页，卷号尚需核实']:
            self.assertNotEqual(report(body,**kw).audit().status,'规则通过',body)

    def test_ambiguous_or_long_inputs_are_safe(self):
        t=report('S1 第 1 页',task='a'*2399,names=['a'],sources={'gpt':'[S1 第 1 页] '+'0'*49000})
        self.assertEqual(t.audit().status,'规则通过')
        t=report('S1 第 1 页\n附注：记得加上风险',task='必须包含：风险。',names=['a'],sources={'gpt':'[S1 第 1 页] 内容'})
        self.assertEqual(t.audit().status,'需修改')

    def test_quiz_and_debate(self):
        t=Ticket('出题',lead='claude',kind='quiz',return_ok=False)
        t.accept('quiz','题1｜什么？\n答1｜内容')
        t.accept('probe','疑1｜材料没写')
        self.assertIn('1 题有疑问',t.audit().text())
        t=Ticket('辩论',kind='debate',return_ok=False)
        for step in t.route():t.accept(step,'正方胜')
        self.assertIn('反方',t.audit().text())
        self.assertEqual(t.audit().status,'待核实')

    def test_explicit_page_range_and_minimum_item_count(self):
        t=report('见 S1 第 11 页',task='需要逐页引用第 11–13 页，至少列出 3 点',
                 names=['a'],sources={'gpt':'[S1 第 11 页] a\n[S1 第 12 页] b\n[S1 第 13 页] c'})
        self.assertIn('缺页码 12–13',t.audit().text())
        self.assertEqual(report('- 甲\n- 乙\n- 丙\n- 丁',task='至少列出 3 点').audit().status,'规则通过')

    def test_draft_without_attachment_is_not_evidence(self):
        self.assertIn('查无出处',report('S4 第 77 页',draft='S4 第 77 页').audit().text())
        self.assertEqual(report('结论',task='不要用表格，也不需要保留链接').audit().status,'待核实')

    def test_typed_url_and_numbered_points(self):
        t=report('一、甲\n二、乙\n三、丙\nhttps://example.org/1',task='写三条建议，保留链接 https://example.org/1')
        self.assertEqual(t.audit().status,'规则通过')

    def test_bad_input_never_blocks_or_demands_an_invented_citation(self):
        self.assertEqual(report('一、建议',task='列出3三条建议').audit().status,'待核实')
        t=report('见 S1 第 1 页', draft='S4 第 9 页',
                 names=['a'], sources={'claude':'[S1 第 1 页] 正文'})
        self.assertNotIn('缺 S4',t.audit().text())
        self.assertEqual(t.audit().status,'待核实')

    def test_requirements_do_not_confuse_minutes_with_points(self):
        t=report('九点出发',task='写9点出发的通知，30 字以内')
        self.assertEqual(t.audit().status,'规则通过')
