"""独立的本地文档进程。解析结束释放 PDFium 和 Windows OCR。"""
from pathlib import Path
import asyncio
import json
import sys


async def recognize(page,language):
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.graphics.imaging import BitmapPixelFormat,SoftwareBitmap
    from winrt.windows.storage.streams import Buffer
    from winrt.windows.globalization import Language
    engine=(OcrEngine.try_create_from_language(Language(language)) if language
            else OcrEngine.try_create_from_user_profile_languages())
    if engine is None:raise ValueError('缺少 Windows OCR 语言包')
    bitmap=page.render(scale=min(2.5,2000/max(page.get_size())),grayscale=True)
    try:
        size=bitmap.width*bitmap.height
        data=Buffer(size)
        data.length=size
        memoryview(data)[:]=bytes(bitmap.buffer)[:size]
        image=SoftwareBitmap.create_copy_from_buffer(data,BitmapPixelFormat.GRAY8,bitmap.width,bitmap.height)
        try:
            result=await engine.recognize_async(image)
            return '\n'.join(line.text for line in result.lines)
        finally:image.close()
    finally:bitmap.close()


async def extract(path,first,last,lang):
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'.hut_pdf'))
    import pypdfium2 as pdf
    pages=[]
    missed=[]
    scans=0
    with pdf.PdfDocument(path) as doc:
        end=min(last or len(doc),len(doc))
        if first<1 or first>end or end-first>=80:
            return [],'请指定有效页码，一次最多 80 页。共 %s 页。'%len(doc)
        for i in range(first,end+1):
            page=doc[i-1]
            try:
                textpage=page.get_textpage()
                try:
                    if textpage.count_chars()>150000:raise ValueError()
                    text=textpage.get_text_bounded().strip()
                finally:textpage.close()
                label=str(i)
                if not text and lang!='off' and scans<10:
                    scans+=1
                    text=(await recognize(page,lang)).strip()
                    label+=' · OCR'
                if not text:missed.append(i)
                else:pages.append([label,text])
                if sum(len(s) for _,s in pages)>500000:return [],'内容超过 50 万字，请缩小页码范围。'
            except Exception:missed.append(i)
            finally:page.close()
    return pages,('未提取页 '+','.join(map(str,missed)) if missed else '')


if __name__=='__main__':
    try:
        path,start,end,lang=json.load(sys.stdin)
        result=asyncio.run(extract(path,start,end,lang))
    except ImportError:result=([],'缺少 PDF 组件，请按说明安装。')
    except Exception:result=([],'无法读取 PDF，请检查密码、文件格式和页码。')
    print(json.dumps(result,ensure_ascii=False))
