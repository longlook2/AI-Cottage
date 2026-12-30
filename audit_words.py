"""成果验收报告的外文说法。只在显示、复制和导出时翻，存档和返工仍用中文原句。

一行一句，依次是 中文 | English | 日本語 | 한국어 | Español | Français | Deutsch。格子：
{S} 资料编号，{p} 页码，{n} {m} 数字，{w} 至少/最多，{k} 总结/汇报，{u} 字/词，{b} 块/条目，{x} 照抄的字，{d} 辩论里的几项。
个数写成「：3」这样，各语言都不用管单复数。"""
from functools import lru_cache
import re

CODES = "en", "ja", "ko", "es", "fr", "de"
ROWS = """
需修改|Needs edits|要修正|수정 필요|Requiere cambios|À retoucher|Änderung nötig
待核实|To verify|要確認|확인 필요|Por verificar|À vérifier|Zu prüfen
规则通过|Rules passed|規則に合格|규칙 통과|Cumple las reglas|Règles respectées|Regeln erfüllt
通过|Passed|合格|통과|Correcto|Validé|Erfüllt
原稿|Draft|原稿|초안|Borrador|Brouillon|Entwurf
资料编号|Source numbers|資料番号|자료 번호|Números de fuente|Numéros de source|Quellennummern
页码|Page numbers|ページ番号|쪽 번호|Páginas|Pages|Seitenzahlen
出处|References|出典|출처|Referencias|Références|Belege
选页|Chosen pages|選んだページ|선택한 쪽|Páginas elegidas|Pages choisies|Gewählte Seiten
资料出处|Sources|資料の出典|자료 출처|Fuentes|Sources|Quellen
链接|Links|リンク|링크|Enlaces|Liens|Links
表格|Table|表|표|Tabla|Tableau|Tabelle
必含词|Required words|必須の言葉|필수 단어|Palabras obligatorias|Mots exigés|Pflichtwörter
抽问|Quiz|クイズ|퀴즈|Preguntas|Quiz|Quiz
数量|Number of items|項目数|항목 수|Número de puntos|Nombre d'éléments|Anzahl
辩论结构|Debate structure|討論の構成|토론 구성|Estructura del debate|Structure du débat|Aufbau der Debatte
示例|Examples|例|예시|Ejemplos|Exemples|Beispiele
篇幅|Length|長さ|분량|Extensión|Longueur|Länge
成品|Final text|完成稿|완성본|Texto final|Texte final|Endfassung
复核|Review|確認|검토|Revisión|Relecture|Gegenprüfung
秘书记录|Muse's record|Museの記録|Muse의 기록|Registro de Muse|Notes de Muse|Muses Protokoll
任务要求|Request|依頼の条件|요청 사항|Petición|Demande|Auftrag
尚未收到成品，暂不验收。|There is no finished text yet, so nothing has been checked.|完成稿がまだないので、確認していません。|아직 완성본이 없어서 확인하지 않았어요.|Aún no hay texto final, así que no se ha comprobado nada.|Il n'y a pas encore de texte final, donc rien n'a été vérifié.|Es gibt noch keinen fertigen Text, also wurde nichts geprüft.
只核对本单可见文字与出处标记。论据是否可靠、是否完整回答了问题，仍需人工判断。|Only the visible text and source marks of this task were checked. You still need to judge whether the arguments hold up and the question is fully answered.|確認したのは、この依頼の本文と出典の印だけです。論拠が確かか、質問に答えきれているかは、自分で判断してください。|이 작업에 보이는 글과 출처 표시만 확인했어요. 근거가 믿을 만한지, 질문에 충분히 답했는지는 직접 판단해야 해요.|Solo se han comprobado el texto visible y las marcas de fuente de esta tarea. Queda en tus manos juzgar si los argumentos son sólidos y si la pregunta está bien respondida.|Seuls le texte visible et les repères de source de cette tâche ont été vérifiés. À toi de juger si les arguments tiennent et si la question est bien traitée.|Geprüft wurden nur der sichtbare Text und die Quellenangaben dieser Aufgabe. Ob die Argumente tragen und die Frage ganz beantwortet ist, musst du selbst beurteilen.
请按以下清单核对并修订成品，保留有依据的出处，不能确认的地方请明确标注。|Please check and revise the final text using this list. Keep the references that are supported, and clearly mark anything you cannot confirm.|次の一覧に沿って完成稿を確認し、直してください。根拠のある出典は残し、確認できないところははっきり印を付けてください。|아래 목록에 따라 완성본을 확인하고 고쳐 주세요. 근거가 있는 출처는 남기고, 확인할 수 없는 부분은 분명히 표시해 주세요.|Revisa y corrige el texto final con esta lista. Conserva las referencias con respaldo y marca con claridad lo que no puedas confirmar.|Vérifie et corrige le texte final à l'aide de cette liste. Garde les références justifiées et signale clairement ce que tu ne peux pas confirmer.|Bitte prüfe und überarbeite den Text anhand dieser Liste. Behalte belegte Quellen und markiere deutlich, was sich nicht bestätigen lässt.
旧版未保存逐项验收结果。|The older version did not save a detailed check.|旧版では項目ごとの確認結果を保存していません。|이전 버전은 항목별 확인 결과를 저장하지 않았어요.|La versión anterior no guardaba el detalle de la comprobación.|L'ancienne version n'enregistrait pas le détail de la vérification.|Die ältere Version hat keine Einzelergebnisse gespeichert.
没有旧提醒，请对照任务自行核对。|There are no old reminders. Please check it against the task yourself.|以前の注意はありません。依頼と照らして確認してください。|이전 알림이 없어요. 작업 내용과 직접 비교해 주세요.|No hay avisos antiguos. Compáralo tú con la tarea.|Aucun ancien rappel. Compare toi-même avec la demande.|Es gibt keine alten Hinweise. Bitte vergleiche selbst mit der Aufgabe.
原稿的 {S} 未在资料中找到，请先核实。|The draft cites {S}, which is not in the sources. Please verify it first.|原稿の {S} は資料に見つかりません。先に確認してください。|초안의 {S}은(는) 자료에 없어요. 먼저 확인해 주세요.|El borrador cita {S}, que no está en las fuentes. Verifícalo primero.|Le brouillon cite {S}, absent des sources. À vérifier d'abord.|Der Entwurf nennt {S}, das nicht in den Quellen steht. Bitte zuerst prüfen.
缺 {S}|Missing: {S}|不足：{S}|빠짐: {S}|Falta: {S}|Manque : {S}|Fehlt: {S}
正文没有 S 编号，请核对所用资料。|The text has no S numbers. Please check which sources it used.|本文に S 番号がありません。使った資料を確認してください。|본문에 S 번호가 없어요. 어떤 자료를 썼는지 확인해 주세요.|El texto no lleva números S. Comprueba qué fuentes ha usado.|Le texte n'a pas de numéro S. Vérifie quelles sources ont servi.|Im Text fehlen S-Nummern. Bitte prüfe, welche Quellen benutzt wurden.
{S} 查无出处|{S}: no such source|{S}：該当する資料なし|{S}: 해당 자료 없음|{S}: esa fuente no existe|{S} : source introuvable|{S}: Quelle nicht vorhanden
{S} 第 {p} 页查无出处|{S}, p. {p}: not found in that source|{S}、{p} ページ：資料に見つからない|{S}, {p}쪽: 자료에 없음|{S}, pág. {p}: no aparece en esa fuente|{S}, p. {p} : introuvable dans cette source|{S}, S. {p}: in dieser Quelle nicht gefunden
{S} 缺少可核对的原始标记。|{S} has no original marks to check against.|{S} には照合できる元の印がありません。|{S}에는 대조할 원본 표시가 없어요.|{S} no tiene marcas originales con las que comparar.|{S} n'a pas de repère d'origine à comparer.|{S} hat keine Originalmarken zum Abgleichen.
{S} {b} {n} 查无出处|{S}, {b} {n}: not found in that source|{S}、{b} {n}：資料に見つからない|{S}, {b} {n}: 자료에 없음|{S}, {b} {n}: no aparece en esa fuente|{S}, {b} {n} : introuvable dans cette source|{S}, {b} {n}: in dieser Quelle nicht gefunden
请核对第 {p} 页是否仍对应 {S}。|Please check that p. {p} still belongs to {S}.|{p} ページが今も {S} のものか確認してください。|{p}쪽이 아직 {S}에 해당하는지 확인해 주세요.|Comprueba que la pág. {p} sigue siendo de {S}.|Vérifie que la p. {p} correspond toujours à {S}.|Bitte prüfe, ob S. {p} noch zu {S} gehört.
{S} 缺少原稿的块或条目编号|{S} lost the block or entry numbers from the draft|{S} で原稿のブロック番号か項目番号が抜けている|{S}에서 초안의 블록 또는 항목 번호가 빠짐|{S} ha perdido los números de bloque o entrada del borrador|{S} a perdu les numéros de bloc ou d'entrée du brouillon|Bei {S} fehlen die Block- oder Eintragsnummern aus dem Entwurf
摘录里未找到第 {p} 页，请核对附件范围。|P. {p} is not in the excerpts. Please check the attachment's page range.|抜粋に {p} ページがありません。添付の範囲を確認してください。|발췌에 {p}쪽이 없어요. 첨부 범위를 확인해 주세요.|La pág. {p} no está en los extractos. Comprueba el intervalo del adjunto.|La p. {p} n'est pas dans les extraits. Vérifie les pages jointes.|S. {p} fehlt in den Auszügen. Bitte prüfe den Seitenbereich des Anhangs.
缺页码 {p}|Missing page numbers: {p}|抜けているページ番号：{p}|빠진 쪽 번호: {p}|Faltan páginas: {p}|Pages manquantes : {p}|Fehlende Seitenzahlen: {p}
任务要求保留页码，正文未见页码。|The task asks for page numbers, but the text has none.|依頼ではページ番号が必要ですが、本文にありません。|작업에서 쪽 번호를 요구했지만 본문에 없어요.|La tarea pide números de página, pero el texto no tiene.|La tâche demande les numéros de page, mais le texte n'en a pas.|Die Aufgabe verlangt Seitenzahlen, im Text stehen keine.
未明确对应资料的页码 {p}|Page numbers with no clear source: {p}|どの資料か分からないページ番号：{p}|어느 자료인지 불분명한 쪽 번호: {p}|Páginas sin fuente clara: {p}|Pages sans source précise : {p}|Seitenzahlen ohne klare Quelle: {p}
第 {p} 页查无出处|P. {p}: not found in any source|{p} ページ：どの資料にも見つからない|{p}쪽: 어떤 자료에도 없음|Pág. {p}: no aparece en ninguna fuente|P. {p} : introuvable dans les sources|S. {p}: in keiner Quelle gefunden
编号与本单摘录相符|The numbers match this task's excerpts|番号はこの依頼の抜粋と一致|번호가 이 작업의 발췌와 일치|Los números coinciden con los extractos de esta tarea|Les numéros correspondent aux extraits de cette tâche|Die Nummern passen zu den Auszügen dieser Aufgabe
编号与本单摘录相符，第 {p} 页|The numbers match this task's excerpts, p. {p}|番号はこの依頼の抜粋と一致、{p} ページ|번호가 이 작업의 발췌와 일치, {p}쪽|Los números coinciden con los extractos de esta tarea, pág. {p}|Les numéros correspondent aux extraits de cette tâche, p. {p}|Die Nummern passen zu den Auszügen dieser Aufgabe, S. {p}
正文缺少要求保留的链接。|The text is missing links it was asked to keep.|残すはずのリンクが本文にありません。|남겨야 할 링크가 본문에 없어요.|Al texto le faltan enlaces que debía conservar.|Il manque au texte des liens à conserver.|Im Text fehlen Links, die bleiben sollten.
{n} 个链接未在原始材料中找到，请检查来源。|Links not found in the original material: {n}. Please check where they come from.|元の資料にないリンク：{n}。出どころを確認してください。|원본 자료에 없는 링크: {n}. 어디서 왔는지 확인해 주세요.|Enlaces que no están en el material original: {n}. Comprueba de dónde salen.|Liens absents des documents d'origine : {n}. Vérifie d'où ils viennent.|Links, die nicht im Ausgangsmaterial stehen: {n}. Bitte prüfe ihre Herkunft.
{n} 个链接与原始材料一致，未访问网页。|Links that match the original material: {n}. The pages were not opened.|元の資料と一致したリンク：{n}。ページは開いていません。|원본 자료와 일치하는 링크: {n}. 페이지는 열지 않았어요.|Enlaces que coinciden con el material original: {n}. No se han abierto las páginas.|Liens conformes aux documents d'origine : {n}. Les pages n'ont pas été ouvertes.|Links, die zum Ausgangsmaterial passen: {n}. Die Seiten wurden nicht geöffnet.
识别到 {n} 行数据。|Data rows found: {n}.|見つかったデータ行：{n}。|찾은 데이터 행: {n}.|Filas de datos encontradas: {n}.|Lignes de données trouvées : {n}.|Gefundene Datenzeilen: {n}.
存在分隔符，请核对表格排版。|There are separators, but please check the table layout.|区切り記号はあります。表の形を確認してください。|구분 기호는 있어요. 표 모양을 확인해 주세요.|Hay separadores, pero comprueba el formato de la tabla.|Il y a des séparateurs, mais vérifie la mise en forme du tableau.|Trennzeichen sind da, aber bitte prüfe das Tabellenlayout.
任务要求表格，成品未见表格。|The task asks for a table, but the final text has none.|依頼では表が必要ですが、完成稿にありません。|작업에서 표를 요구했지만 완성본에 없어요.|La tarea pide una tabla, pero el texto final no tiene.|La tâche demande un tableau, mais le texte final n'en a pas.|Die Aufgabe verlangt eine Tabelle, im Endtext ist keine.
未找到 {x}|Not found: {x}|見つからない：{x}|찾지 못함: {x}|No aparece: {x}|Introuvable : {x}|Nicht gefunden: {x}
已找到 {n} 个指定词。|Required words found: {n}.|見つかった指定の言葉：{n}。|찾은 지정 단어: {n}.|Palabras pedidas encontradas: {n}.|Mots demandés trouvés : {n}.|Gefundene Pflichtwörter: {n}.
有 {n} 题不完整，已略过|Incomplete questions skipped: {n}|不完全なので飛ばした問題：{n}|불완전해서 건너뛴 문제: {n}|Preguntas incompletas omitidas: {n}|Questions incomplètes ignorées : {n}|Unvollständige Fragen übersprungen: {n}
有 {n} 道完整问答。|Complete questions with answers: {n}.|答えまでそろった問題：{n}。|답까지 갖춘 문제: {n}.|Preguntas completas con respuesta: {n}.|Questions complètes avec réponse : {n}.|Vollständige Fragen mit Antwort: {n}.
{n} 题缺少出处。|Questions with no reference: {n}.|出典のない問題：{n}。|출처가 없는 문제: {n}.|Preguntas sin referencia: {n}.|Questions sans référence : {n}.|Fragen ohne Beleg: {n}.
{n} 题缺少追问。|Questions with no follow-up: {n}.|追加の問いがない問題：{n}。|추가 질문이 없는 문제: {n}.|Preguntas sin repregunta: {n}.|Questions sans relance : {n}.|Fragen ohne Nachfrage: {n}.
复核对 {n} 题有疑问，请查看追问。|Questions the review doubts: {n}. Please see the follow-ups.|確認で疑問が出た問題：{n}。追加の問いを見てください。|검토에서 의문이 나온 문제: {n}. 추가 질문을 봐 주세요.|Preguntas con dudas en la revisión: {n}. Mira las repreguntas.|Questions mises en doute à la relecture : {n}. Regarde les relances.|Fragen, an denen die Gegenprüfung zweifelt: {n}. Bitte sieh dir die Nachfragen an.
要求{w} {n} {i}，识别到 {m} 项。|Asked for: {w}{n}. Found: {m}.|指定：{w}{n}。見つかった数：{m}。|요청: {w}{n}. 찾은 수: {m}.|Pedido: {w}{n}. Encontrado: {m}.|Demandé : {w}{n}. Trouvé : {m}.|Verlangt: {w}{n}. Gefunden: {m}.
要求{w} {n} {i}，未识别出分条，请人工核对。|Asked for: {w}{n}. No list items were recognised, so please check by hand.|指定：{w}{n}。箇条書きを読み取れませんでした。自分で確認してください。|요청: {w}{n}. 목록 항목을 알아보지 못했어요. 직접 확인해 주세요.|Pedido: {w}{n}. No se ha reconocido ninguna lista. Compruébalo a mano.|Demandé : {w}{n}. Aucune liste reconnue, à vérifier à la main.|Verlangt: {w}{n}. Keine Liste erkannt, bitte selbst prüfen.
有多组数量要求，请逐项核对。|The task asks for several different numbers of items. Please check each one.|数の指定がいくつもあります。一つずつ確認してください。|개수 요청이 여러 가지예요. 하나씩 확인해 주세요.|La tarea pide varias cantidades. Compruébalas una a una.|La tâche demande plusieurs quantités. Vérifie-les une par une.|Die Aufgabe nennt mehrere Anzahlen. Bitte prüfe jede einzeln.
请检查是否包含{d}|Please check that it covers: {d}|次が入っているか確認してください：{d}|다음이 들어 있는지 확인해 주세요: {d}|Comprueba que incluye: {d}|Vérifie qu'on y trouve : {d}|Bitte prüfe, ob es enthält: {d}
涵盖双方、证据和分歧。|Covers both sides, the evidence and the disagreements.|両側の主張、証拠、食い違いがそろっています。|양쪽 주장, 근거, 이견이 모두 있어요.|Incluye las dos posturas, las pruebas y los desacuerdos.|Les deux camps, les preuves et les désaccords y sont.|Beide Seiten, Belege und Streitpunkte sind enthalten.
发现举例标记，仍需确认相关性。|It seems to give an example. Please check that it is relevant.|例を示す言葉があります。関係のある例か確認してください。|예를 드는 표현이 있어요. 관련 있는지 확인해 주세요.|Parece que da un ejemplo. Comprueba que viene al caso.|Un exemple semble présent. Vérifie qu'il est pertinent.|Ein Beispiel scheint vorhanden. Bitte prüfe, ob es passt.
要求举例，未发现常见举例标记。|The task asks for an example, but no usual sign of one was found.|例が必要ですが、例を示す言葉が見つかりません。|예시를 요구했지만 예를 드는 표현이 없어요.|La tarea pide un ejemplo, pero no se ve ninguna señal de uno.|La tâche demande un exemple, mais rien ne l'indique dans le texte.|Die Aufgabe verlangt ein Beispiel, aber es ist keines zu erkennen.
{k} {n} {u}，超过 {m}|{k}: {n} {u}, over the limit of {m}|{k}：{n} {u}、上限 {m} を超過|{k}: {n}{u}, 한도 {m} 초과|{k}: {n} {u}, por encima del límite de {m}|{k} : {n} {u}, au-delà de la limite de {m}|{k}: {n} {u}, über der Grenze von {m}
{k} {n} {u}，不到 {m}|{k}: {n} {u}, under the minimum of {m}|{k}：{n} {u}、最低 {m} に不足|{k}: {n}{u}, 최소 {m} 미달|{k}: {n} {u}, por debajo del mínimo de {m}|{k} : {n} {u}, sous le minimum de {m}|{k}: {n} {u}, unter dem Minimum von {m}
{k} {n} {u}，符合要求。|{k}: {n} {u}, as asked.|{k}：{n} {u}、指定どおり。|{k}: {n}{u}, 요청대로예요.|{k}: {n} {u}, según lo pedido.|{k} : {n} {u}, conforme à la demande.|{k}: {n} {u}, wie verlangt.
出现“{x}”，请对照原文核实。|It says “{x}”. Please verify it against the source.|「{x}」とあります。元の文と照らして確認してください。|“{x}”라고 되어 있어요. 원문과 대조해 확인해 주세요.|Dice «{x}». Compruébalo con el original.|On y lit « {x} ». À vérifier avec l'original.|Dort steht „{x}“. Bitte mit dem Original abgleichen.
没有识别到可自动判断的要求，请对照任务检查内容。|Nothing in the task could be checked automatically. Please compare the text with the task.|自動で確認できる条件が見つかりません。依頼と照らして内容を確認してください。|자동으로 확인할 수 있는 조건이 없어요. 작업 내용과 비교해 확인해 주세요.|No hay requisitos que se puedan comprobar solos. Compara el texto con la tarea.|Aucune exigence vérifiable automatiquement. Compare le texte avec la demande.|Nichts davon ließ sich automatisch prüfen. Bitte vergleiche den Text mit der Aufgabe.
"""
TERMS = """
块|block|ブロック|블록|bloque|bloc|Block
条目|entry|項目|항목|entrada|entrée|Eintrag
至少|at least |最低 |최소 |al menos |au moins |mindestens 
最多|at most |最大 |최대 |como máximo |au plus |höchstens 
恰好|exactly |ちょうど |정확히 |exactamente |exactement |genau 
总结|Summary|まとめ|요약|Resumen|Synthèse|Zusammenfassung
汇报|Report|報告|보고|Informe|Rapport|Bericht
个英文词|words|語|단어|palabras|mots|Wörter
字符|characters|文字|자|caracteres|caractères|Zeichen
字|characters|文字|자|caracteres|caractères|Zeichen
正方|the case for|賛成側|찬성|postura a favor|le camp pour|Pro
反方|the case against|反対側|반대|postura en contra|le camp contre|Kontra
证据|evidence|証拠|근거|pruebas|preuves|Belege
分歧|disagreements|食い違い|이견|desacuerdos|désaccords|Streitpunkte
"""
SHAPE = dict(S=r"S\d+(?:、S\d+)*", p=r"[\d–、]+", n=r"\d+", m=r"\d+", w="至少|最多|恰好|", k="总结|汇报", u="个英文词|字符|字",
             b="块|条目", i="条|点|题|个例子|个建议", x=r".+", d="(?:正方|反方|证据|分歧|、)+")
SLOT = re.compile(r"\{(\w)\}")
SPLIT = re.compile("(需修改|待核实|通过) · ([^　]+)　(.+)", re.S)


def pattern(zh):
    bits = SLOT.split(zh)
    return re.compile("".join(re.escape(s) if i % 2 == 0 else f"(?P<{s}>{SHAPE[s]})" for i, s in enumerate(bits)), re.S)


@lru_cache
def words(code):
    at = CODES.index(code) + 1
    rows = [r.split("|") for r in ROWS.strip("\n").split("\n")]
    terms = {r[0]: r[at] for r in (s.split("|") for s in TERMS.strip("\n").split("\n"))}
    return {r[0]: r[at] for r in rows if "{" not in r[0]}, [(pattern(r[0]), r[at]) for r in rows if "{" in r[0]], terms


def sentence(code, text):
    """一句。认不出的原样留下。"""
    if code not in CODES:
        return text
    fixed, shapes, terms = words(code)
    if text in fixed:
        return fixed[text]
    comma = "、" if code == "ja" else ", "
    for shape, said in shapes:
        if m := shape.fullmatch(text):
            got = m.groupdict()
            def fill(slot):
                k = slot[1]
                s = got[k]
                if k == "d":
                    return comma.join(terms[t] for t in s.split("、"))
                return s.replace("、", comma) if k in "Spx" else terms.get(s, s)
            return SLOT.sub(fill, said)
    return text


def tell(code, text):
    """整份报告、修订清单或其中一句。中文界面原样返回。"""
    if code not in CODES:
        return text
    colon = "：" if code == "ja" else " : " if code == "fr" else ": "
    out = []
    for line in text.split("\n"):
        if m := re.fullmatch("【成果验收 · (.+)】", line):
            title = dict(zip(CODES, ("Result check", "結果の確認", "결과 확인", "Comprobación del resultado", "Vérification du résultat", "Ergebnisprüfung")))[code]
            line = f"【{title} · {sentence(code, m[1])}】"
        elif m := SPLIT.fullmatch(line):
            line = f"{sentence(code, m[1])} · {sentence(code, m[2])}{colon}{sentence(code, m[3])}"
        elif m := re.fullmatch("- ([^：]+)：(.+)", line):
            line = f"- {sentence(code, m[1])}{colon}{sentence(code, m[2])}"
        else:
            line = sentence(code, line)
        out.append(line)
    return "\n".join(out)
