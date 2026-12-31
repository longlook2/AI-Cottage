"""只使用合成资料、临时目录和模拟响应。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event
import unittest
from unittest.mock import Mock,patch

from src.team import team
from src.team import team_sources as src
from src.team import team_bridge as bridge


def sample_pdf(objects):
    data=b'%PDF-1.4\n'
    offsets=[]
    for i,body in enumerate(objects,1):
        offsets.append(len(data))
        data+=f'{i} 0 obj\n'.encode()+body+b'\nendobj\n'
    where=len(data)
    n=len(objects)+1
    data+=f'xref\n0 {n}\n0000000000 65535 f \n'.encode()
    for x in offsets:data+=f'{x:010d} 00000 n \n'.encode()
    return data+f'trailer\n<< /Root 1 0 R /Size {n} >>\nstartxref\n{where}\n%%EOF'.encode()


class Sources(unittest.TestCase):
    def test_local_pdf_text_and_ocr(self):
        libs=Path(src.__file__).resolve().parents[2]/'.hut_pdf'
        if not (libs/'pypdfium2').exists():self.skipTest('未安装可选 PDF 组件')
        def stream(raw,info=b''):
            return b'<< '+info+b' /Length %d >>\nstream\n'%len(raw)+raw+b'\nendstream'
        common=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>']
        page=b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 100] /Contents 4 0 R /Resources '
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'薄荷.pdf'
            p.write_bytes(sample_pdf(common+[page+b'<< /Font << /F1 5 0 R >> >> >>',
                stream(b'BT /F1 30 Tf 35 40 Td (Mint research) Tj ET'),
                b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']))
            self.assertIn(('第 1 页','Mint research'),src.read_pdf(p,'1','off',Event())[1])
            for pages in ('0','2','1-0','1;x'):
                with self.assertRaises(bridge.Stopped):src.read_pdf(p,pages,'off',Event())
            if not (libs/'winrt').exists():self.skipTest('未安装可选 OCR 组件')
            pixels=subprocess.check_output([sys.executable,'-I','-c',
                'import sys;sys.path.insert(0,sys.argv[1]);import pypdfium2 as pdf;'
                'd=pdf.PdfDocument(sys.argv[2]);b=d[0].render(scale=2,grayscale=True);'
                'sys.stdout.buffer.write(bytes(b.buffer))',str(libs),str(p)],creationflags=bridge.NO_WINDOW)
            p.write_bytes(sample_pdf(common+[page+b'<< /XObject << /Im 5 0 R >> >> >>',
                stream(b'q 400 0 0 100 0 0 cm /Im Do Q'),
                stream(pixels,b'/Type /XObject /Subtype /Image /Width 800 /Height 200 /BitsPerComponent 8 /ColorSpace /DeviceGray')]))
            with self.assertRaises(bridge.Stopped):src.read_pdf(p,'','off',Event())
            label,text=src.read_pdf(p,'','en-US',Event())[1][0]
            self.assertIn('OCR',label)
            self.assertIn('research',text.lower())

    def test_notion_limited_page_and_database(self):
        key='a'*32
        vault=Mock()
        vault.get.return_value='fake-only'
        event=Mock()
        event.is_set.return_value=False
        rich=[{'plain_text':'测试页'}]
        page=dict(properties={'任务':dict(type='title',title=rich)})
        block={'type':'paragraph','paragraph':dict(rich_text=rich)}
        nested=dict(type='child_page',has_children=True,child_page={})
        with patch.object(src,'fetch',side_effect=[page,dict(results=[nested,block],has_more=True,next_cursor='X'),
                dict(results=[block]),dict(data_sources=[dict(id=key)]),dict(results=[page])]) as f:
            _,rows,warn=src.notion(vault,'https://www.notion.so/a-'+key+'?v=bad','页面',event)
            self.assertIn('子页面',warn)
            self.assertEqual(len(rows),3)
            self.assertIn('start_cursor=X',f.call_args.args[1])
            _,rows,_=src.notion(vault,key,'数据库',event)
            self.assertEqual(rows,[('条目 1','任务 = 测试页')])
            self.assertTrue(all(c.args[0]=='api.notion.com' for c in f.call_args_list))
            self.assertTrue(all(c.args[3] is None for c in f.call_args_list[:-1]))
            self.assertEqual(f.call_args.args[1],'/v1/data_sources/'+key+'/query')
            self.assertEqual(f.call_args.args[3],{'page_size':100})
            event.is_set.return_value=True
            with self.assertRaises(bridge.Stopped):src.notion(vault,key,'页面',event)
            self.assertEqual(f.call_count,5)
        with self.assertRaises(bridge.Stopped):src.notion_id('https://example.com/')

    def test_fair_selection_and_limited_data(self):
        items=[('PDF',[('页 1','A'*5000),('页 2','mint deadline')],''),
               ('Notion',[('第 2 条','评分标准')],'')]
        text=src.select(items,'mint',360)
        self.assertLessEqual(len(text),360)
        self.assertIn('[S1 页 2] mint',text)
        self.assertIn('[S2 第 2 条] 评分标准',text)
        self.assertGreater(len(src.select(items,'',0)),5000)
        for s in ({'muse':'原文'},{'gpt':'X'*50001}):
            with self.assertRaises(bridge.Stopped):team.Ticket('x',sources=s)

    def test_search_needs_real_tool_evidence_and_link(self):
        url='https://example.org/paper'
        result=dict(type='result',subtype='success',result='[论文]('+url+')',usage=dict(input_tokens=43))
        call=dict(type='assistant',message=dict(content=[dict(type='tool_use',id='a',name='WebSearch')]))
        hit=dict(type='user',message=dict(content=[dict(type='tool_result',tool_use_id='a',
                        content='Links: '+json.dumps([{'url':url}]))]))
        raw=lambda *rows:'\n'.join(map(json.dumps,rows)).encode()
        meter={}
        self.assertIn(url,bridge.parse_search(raw(call,hit,result),meter))
        self.assertEqual(meter['usage']['input_tokens'],43)
        for rows in ([result],[hit,result],[call,result],[call,hit,dict(result,result='https://fake.org/x')]):
            with self.assertRaises(bridge.Stopped):bridge.parse_search(raw(*rows),{})
        with self.assertRaises(bridge.Stopped):
            bridge.parse_search(raw(call,hit,dict(result,result=url+' https://example.org/fake')),{})
        cmd=bridge.command('claude','fake',True)
        self.assertEqual(cmd[cmd.index('--tools')+1],'WebSearch')
        self.assertNotIn('WebSearch',bridge.command('claude','fake'))
        with self.assertRaises(ValueError):bridge.command('gpt','fake',True)

    def test_invalid_report_link_cannot_reach_secretary(self):
        t=team.Ticket('问题',lead='claude',query='mint',gemini=True,return_ok=False)
        t.accept('search','https://example.org/actual')
        with self.assertRaises(bridge.Stopped):t.accept('summary','https://example.org/invented')
        self.assertEqual(t.next,'summary')
        t.accept('summary','结果见 https://example.org/actual')
        self.assertEqual(t.next,'record')

    def test_quota_and_manual_choice(self):
        data={k:{'limits':{'windows':[{'used':n}]}} for k,n in [('claude',85),('gpt',40)]}
        def pick(task='x',choice='auto',four=False):return team.recommend(data,choice,task,four)[:2]
        self.assertEqual(pick(),('gpt',False))
        self.assertEqual(pick(choice='claude'),('claude',False))
        data['gpt']['limits']['windows'].append(dict(used=92))
        self.assertEqual(pick(),('claude',True))
        self.assertIn('双方偏低',team.recommend(data,'auto','x')[2])
        self.assertEqual(pick('论文'),('claude',False))
        self.assertEqual(pick(four=True),('claude',False))
        self.assertEqual(pick(choice='gpt'),('gpt',False))
        data['claude']['limits']['windows']=[dict(used=100,reset=200)]
        self.assertIn('Claude',team.blocked(data,False,now=100))
        self.assertFalse(team.blocked(data,False,now=201))
