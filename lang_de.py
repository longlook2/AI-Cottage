"""Deutsch. Corrections are welcome: no native speaker has reviewed this file yet.

words  中文|Deutsch      short labels, several per line
lines  中文|Deutsch      whole sentences, one per line
acts   中文|doing now|about to do
rules  English pattern -> Deutsch. Keep every {1} {t2} {n1:one|many} slot, in any order.
phrases  English -> Deutsch. Keep every {name} slot.
Anything missing falls back to English."""
from translations import Pack as Base, lines, table

WORDS = table("""
小窗|Mini;更多|Mehr;河湾生活|Leben;团队|Team;码头手账|Planer;小屋对话|Chat;今天|Heute;30 天|30 Tage;会话|Sitzungen;明细|Details
Claude 书房|Claude;Codex 书房|Codex;河湾客厅|Lounge;秘书室|Büro;辅助间|Anbau;观星手记|Sternbuch;当前状态|Status;最近动态|Neuestes;今日估费|Heute;本月|Monat;今日回复|Antworten;今日待确认|Anfragen
在休息|Ruht;在工作|Arbeitet;睡着了|Schläft;未打开|Offline;未运行|Offline;空闲|Frei;等你回复|Wartet;等你确认|Freigabe;工作中|Beschäftigt;桌面端未运行|App offline;任务记录暂不可用|Keine Aktivität;没花钱|£0;小屋里|Aktivität;上次聚会|Letztes;还没聚过|Noch nichts;共同记忆|Erinnerungen;待赴约|Pläne
今日用量|Heute;近 7 天|7 Tage;5 小时|5 Std.;每周|Woche;剩余|übrig;还没有额度数据|Noch keine Kontingentdaten;在 Codex 里跑一次任务后会出现|Erst eine Codex-Aufgabe starten;这台电脑上没有找到 Codex|Codex nicht gefunden;还没有用量|Keine Nutzung;今天还没有用过|Heute keine Nutzung;最近 30 天没有记录|Nichts in 30 Tagen;大窗置顶|Immer im Vordergrund;提示音|Ton
奇遇图鉴|Entdeckungen;来个随机事件|Zufallsereignis;小屋生活日志|Lebenslog;小屋里的东西|Erkunden;小屋导览|Rundgang;便条板 · 给小人留言|Notiz hinterlassen;便条板|Notizen;坐进客厅|Dazusetzen;陪读|Fokus;成果书架|Bücher;考前抽问|Quiz;共同作品|Projekte;连载剧场|Theater;小屋周报|Woche;存档备份|Sicherung
冲咖啡|Kaffee kochen;喝咖啡|Kaffee;陪猫玩|Mit Katze spielen;浇花|Gießen;喂鱼|Fische füttern;伸懒腰|Strecken;听唱片|Platte hören;翻书|Bücher sichten;看日程|Planer;看河景|Flussblick;观星|Sterne sehen;写便签|Notiz schreiben;歇一会儿|Ausruhen;看便条|Notizen lesen;陪你坐坐|Bei dir sitzen;看书|Lesen;Claude 和 Codex 碰杯|Kaffee mit Claude und Codex
预览|Vorschau;跟随实际状态|Echter Aktivität folgen;写文件|Dateien schreiben;翻资料|Dateien lesen;运行命令|Befehl ausführen;上网查资料|Websuche;思考|Nachdenken;去沙发休息|Entspannen;去睡觉|Schlafen;带两个帮手|Zwei Helfer;前台使用|In Gebrauch;去露台观星|Sterne sehen;处理任务|Arbeitet;撰写回复|Antwortet;整理便笺|Notizen ordnen
聊天|Chat;奇遇|Funde;手账|Plan;生活|Leben;大窗|Groß;展开小窗|Ausklappen;收成悬浮条|Zur Leiste;打开大窗|Große Ansicht;固定展开，不自动收回|Offen halten;悬浮条也显示聚会台词|Dialog in der Leiste zeigen;不透明|Deckend;悬浮条透明度|Deckkraft der Leiste;最小化|Minimieren;关闭小屋|Beenden
天气已关闭|Wetter aus;天气暂不可用|Wetter nicht verfügbar;天气更新中|Wetter lädt;尚未导入日程|Kein Plan importiert;快照内暂无后续安排|Nichts geplant;查看课表与任务   ›|Aufgaben und Termine   ›;更新天气|Neu laden;关闭天气|Aus;开启天气|An;学习任务|Aufgaben;课程日程|Kalender;待核对|Prüfen;隐藏标题|Verbergen;显示标题|Zeigen;本周总览 ↗|Woche ↗;打开日历 ↗|Kalender ↗;上一页|Zurück;下一页|Weiter;打开|Öffnen;快照内没有这类安排。|Keine Einträge in diesem Bereich.
团队协作|Team;○  协作已关闭|○  Aus;●  本次已开启|●  Aktiv;新任务|Neu;资料与检索|Quellen;协作记录|Verlauf;接口设置|Konten;普通任务|Aufgabe;辩论夜|Debatte;协作模式|Modus;智能省额度|Sparen;标准|Standard;选择主笔|Autor;自动|Auto;按需参与|Bei Bedarf;强制参与|Immer;关闭|Aus;开启本次协作|Aufgabe prüfen;流程与回复|Schritte;用量与费用|Nutzung;成果验收|Prüfung;分工与汇报|Koordiniert;协作与复核|Prüft;主笔|Schreibt;本单休息|Nicht dabei;自动优先 Claude，按当前额度调整。|Claude bevorzugt, je nach Kontingent.;已手选主笔，本单不自动切换。|Autor von Hand gewählt.;正方|Pro;反方|Kontra;总结|Fazit;四人协作|Alle vier
检查接口|Prüfen;打开登录|Anmelden;申请密钥|Holen;保存|Sichern;移除|Löschen;待检查|Ungeprüft;未配置 API 密钥|Kein Schlüssel;复制全部|Alles kopieren;复制本次汇报|Bericht kop.;打开书架|Bücher;上一步|Zurück;确认续接|Fortsetzen;停止派单|Stoppen;复制修订要求|Änderungen kop.;仅选资料|Auswahl
聚会设置|Optionen;等待故事开始|Wartet auf eine Geschichte;上一段|Zurück;下一段|Weiter;看现场|Live;生活日志|Log;角色记忆|Gedächtnis;返回对话|Zurück;自动聚会|Treffen;离线客串|Gäste;对白模型|Chatmodell;最小化后|Minimiert;改动立刻生效|Gilt sofort;热闹|Oft;日常|Normal;偶尔|Selten;开|An;关|Aus;智能|Auto;节能|Eco;轻量|Leicht;暂停|Pause;现场|Live;闲聊|Chat;串门|Besuch;打游戏|Spiel;看电影|Film;拍合照|Foto;都行|Egal;小屋约定|Pläne;现在去|Starten;取消|Abbrechen;清空本页|Leeren
贴上去|Anheften;大家|Alle;写给|An;撕掉|Abreißen;换装|Stil;好了|Fertig;起身|Gehen;发型|Frisur;发色|Farbe;上衣|Oberteil;配饰|Extra;短发|Kurz;长发|Lang;丸子头|Dutt;卷发|Locken;无|Nichts;眼镜|Brille;围巾|Schal;帽子|Mütze;发言|Senden;拼图|Puzzle;薄荷|Minze;相册|Fotos;放一本书|Neues Buch;搜全文|Suchen;复制|Kopieren;正文|Text;导出 .md|Export;改名|Umbenennen;删除|Löschen;拿去抽问|Quiz;存进书架|Sichern;提前结束|Beenden;选多久|Dauer;看什么|Fach;这次看|Lernen;本周|Woche;看答案（空格）|Zeigen (Leer);先到这里|Beenden;立即备份|Sichern;打开文件夹|Ordner;保存并应用|Anwenden;撤销|Rückgängig;恢复默认|Zurücksetzen;伙伴关系|Bande;布置小屋|Gestalten;活动|Ereignisse;返回|Zurück;关窗|Schließen
周|Wo.;秘书|Hilfe;辅助|Ecke;河湾小屋|AI Cottage;Codex 权限审批|Codex-Freigabe;自动审核已结束|Autoprüfung fertig;离线|Offline;前台|In Gebrauch;后台|Hintergrund;前台使用中|In Gebrauch;后台运行|Hintergrund;暂无额度|Keine Daten;暂无额度数据|Noch keine Kontingentdaten;暂无记录|Nichts;待处理|Wartet;待命|Bereit;在待命|Bereit;待核实|Ungeprüft;状态待核实|Ungeprüft;自动审核|Autoprüfung;自动审核中|Autoprüfung;时间未定|Ohne Uhrzeit;待更新|Lädt;手账 ›|Plan ›;日程手账|Planer;现在没有会话|Keine Sitzungen;刚刚|gerade eben;剩余额度|Rest;Codex 周额度用完|Codex-Woche verbraucht;本次启动暂无记录|Nichts seit dem Start;云端状态未知|Cloudstatus unbekannt;更新|aktualisiert;小屋|Cottage;本地聊天|Lokaler Chat;动态|Neues;约定|Plan;聚会|Treffen;交接|Pause;AI 小屋|AI Cottage;伦敦时间|Londoner Zeit
已连接|Verbunden;连接中|Verbindet;已断开|Getrennt;未登录|Abgemeldet;连接未知|Unbekannt;心跳过期|Kein Signal;正在处理|Arbeitet;正在回复|Antwortet;等你处理|Braucht dich;任务完成|Fertig;回复结束|Beantwortet;任务失败|Fehler;任务取消|Abgebrochen;确认已结束|Freigegeben;在等你确认|Braucht Freigabe;在等你回复|Wartet auf dich;等你回答|Braucht Antwort
晴|Klar;少云|Meist klar;多云|Teils bewölkt;阴|Bedeckt;有雾|Nebel;有雪|Schnee;雷雨|Gewitter;毛毛雨|Nieselregen;阵雨|Schauer;有雨|Regen;天气未知|Wetter unbekannt;缓存|gespeichert;更新中…|Lädt…;开课周|Semesterstart;截止周|Abgabewoche;假期|Ferien;平时|Semester
课程|Kurs;日程|Termin;学习|Lernen;截止|Abgabe;复习|Prüfen;明天|Morgen;后天|In 2 Tagen;昨天|Gestern;未定日期|Ohne Datum;已隐藏标题|Titel verborgen;尚未读取日程|Plan nicht gelesen;未导入|nicht importiert;快照|Stand;读取失败|Lesen fehlgeschlagen;进行中|Jetzt;马上开始|beginnt gleich;点开看看   ›|Ansehen   ›
剧场|Theater;周报|Woche;导览|Rundgang;备份|Sicherung;便条|Notiz;书架|Bücher;抽问|Quiz;慢船去火星|Das langsame Schiff zum Mars;灯塔守夜人|Die Leuchtturmwache;雪线上的列车|Der Zug an der Schneegrenze;海底邮局|Das Postamt am Meeresgrund;面包店与怪盗|Der Bäcker und der Dieb
已重置，等新数据|Zurückgesetzt, wartet auf Daten;用了才开始计时|Startet bei erster Nutzung;已经用完|Verbraucht;够用到重置|Reicht aus;最近 30 天明细|Letzte 30 Tage;日期|Datum;新输入|Neue Eingabe;输出|Ausgabe;合计|Summe;回复次数|Antworten
小屋对话与聚会|Chat und Treffen;按次开启|je Aufgabe;布置小屋与伙伴关系|Einrichtung und Bande;奇遇图鉴与频率|Entdeckungen und Häufigkeit;天气与日程|Wetter und Termine
沙发闲聊|Sofaplausch;双人游戏|Spiel zu zweit;沙发电影|Filmabend;一起喝咖啡|Kaffee zusammen;一起拼图|Puzzle zusammen;一起写卡片|Karten schreiben;三人游戏|Spiel zu dritt;三人闲聊|Chat zu dritt;三人电影夜|Film zu dritt;三人合照|Foto zu dritt;四人游戏|Spiel zu viert;四人闲聊|Chat zu viert;四人电影夜|Film zu viert;全家福|Gruppenfoto;赴约|Plan erfüllt
谁来|Wer;做什么|Was;随机|Zufall;四人一起|Alle vier;结束这段|Chat beenden;约看电影|Film planen;约打游戏|Spiel planen;回看|Nochmal;提前散场|früh beendet;正在构思|schreibt;原创台词|Fertige Dialoge;小屋原创台词|Fertige Dialoge;本机生成|auf diesem PC geschrieben;不喜欢这段|Gefällt nicht;首映|Premiere;模型|Modell;今天还没有|Heute nichts;前一天|Früher;后一天|Später;查看约定|Pläne;当天记录|Dieser Tag;三人及以上|Drei oder mehr;后台完成|Im Hintergrund;兑现约定|Erfüllte Pläne;展开|Öffnen;清空这本|Leeren;约好了|Geplant;已兑现|Erfüllt;中断|Abgebrochen;待补约|Neu planen;已取消|Abgesagt;已补约|Spät erfüllt;补约排队|Wartet;约定变更|Plan geändert;手动|Von Hand;旧记录|Alter Eintrag;后台自动|Auto, Hintergrund;后台手动|Von Hand, Hintergrund;补约中|Treffen läuft;与|mit;邀请|lädt ein;赴约中|Treffen läuft;等空闲|Wartet;看电影、喝咖啡、拼图、写卡片、打游戏或拍合照|Filme, Kaffee, Puzzles, Karten, Spiele oder Fotos;写卡片|Karten;游戏|Spiel;合照|Foto
证据|Belege;正方反驳|Replik Pro;反方反驳|Replik Kontra;分工|Plan;独立补充|Rat;起草|Entwurf;复核|Prüfen;修订|Ändern;汇报|Bericht;补充意见|Rat;主笔派单|Entwurf;协作答复|Prüfen;回派修订|Ändern;管理汇报|Bericht;文献检索|Suche;成果汇报|Bericht;秘书记录|Notiz;记录|Notiz;正方开场|Auftakt Pro;反方开场|Auftakt Kontra;补充证据|Belege;辩论总结|Fazit;出题|Fragen;追问|Nachfragen;开场|beginnt;反驳|erwidert;完成|Fertig;等待|Wartet;跳过|Entfällt;按需|Optional;待续接|Pause;停止|Gestoppt;失败|Fehler
已咨询|Befragt;文献检索兼主笔|Sucht und schreibt;记录成果|Notiert;汇总与汇报|Berichtet;查文献|Sucht;按需回派|Änderung bei Bedarf;文献汇报|Literatur;文献流程不回派|Keine Änderung;写辩题|These schreiben;写重点，不改也行|Schwerpunkt optional;不联网|offline;抽哪本书|Buch;也可以用资料|Oder eine Datei;去选 PDF 或 Notion|PDF oder Notion wählen;补证据|Belege;补证据一次|Einmal Belege;不参加|Nicht dabei;省额度|Sparmodus;标准模式|Standardmodus;检查协作接口|Dienste werden geprüft;团队汇报已到|Teambericht fertig;团队暂停|Team pausiert;待交接|zu übergeben;本单|Diese Aufgabe;走订阅，没用收费接口|nur Abos, keine bezahlte API;费用不清楚|Kosten unbekannt
待交付|Nicht fertig;需修改|Änderung nötig;规则通过|Regeln erfüllt;本机核对|Auf diesem PC geprüft;不追加调用|keine weiteren Aufrufe;不改原文|Text unverändert;更早一单|Älter;较新一单|Neuer;复制验收|Prüfung kop.;复制用量|Nutzung kop.;删除本机记录|Löschen;去抽问|Quiz;复制本单汇报|Bericht kop.;复制本单总结|Fazit kop.;复制本单题目|Fragen kop.
本机 PDF|Lokales PDF;页面|Seite;数据库|Datenbank;数据源|Datenquelle;中文|Chinesisch;英文|Englisch;页码（如 2-8）|Seiten, z. B. 2-8;扫描页 OCR|OCR;选择 PDF|PDF wählen;读取链接或 ID|Link oder ID lesen;公开检索词|Stichwörter;加入文献检索|Suche dazu;关闭文献检索|Suche aus;资料预览|Vorschau;智能摘录|Auszüge;全文|ganz;清空资料|Leeren;停止读取|Stoppen;回到任务|Aufgabe;登录和密钥|Zugang, Schlüssel;订阅登录|Anmeldung per Abo;仅勾选 Read content|Nur Read content;已登录|Angemeldet;已保存|Gespeichert;未联网验证|online nicht geprüft;密钥|Schlüssel;未知|unbekannt;账本异常|Kostenbuchfehler;已暂停|Pause;本月预算用完|Budget verbraucht;存档文件夹|Daten
语言 / Language · Setup|Sprache / Language · Setup;等显卡空一点，再接着聊…|Wartet auf die GPU…;正在想下一句…|Überlegt die nächste Antwort…;进门啦，找个位置坐坐。|Kommt herein und sucht Platz.;正在沙发边碰头…|Treffen sich am Sofa…;去客厅拿手柄…|Holen die Controller…;正在准备合照…|Machen sich fürs Foto bereit…;去沙发上找位置，电影要开场啦…|Suchen Plätze. Der Film beginnt gleich…
固定展开|Offen halten;故事正在上演…|Geschichte läuft…;已收藏|Gesammelt;走到咖啡机|Zur Kaffeemaschine;走到唱片柜|Zum Plattenregal
任务|Aufgabe;没有调用|kein Aufruf;每一步|Jeder Schritt;没写完，到了长度上限|an der Längengrenze abgeschnitten;Codex 和 Claude 合计|Codex und Claude zusammen;伦敦|London
""") | lines("""
一键返工|Korrektur
返工|Überarbeitung
验收返工|Nacharbeit
复制返工稿|Kopieren
确认 Claude 返工|Überarbeitung durch Claude bestätigen
本机验收免费|Lokale Prüfung gratis
返工需确认|Korrektur nur mit OK
原稿|Original
修改前|Vorher
采用稿|Übernommen
曼彻斯特|Manchester
北京|Peking
上海|Shanghai
香港|Hongkong
新加坡|Singapur
东京|Tokio
巴黎|Paris
柏林|Berlin
马德里|Madrid
广州|Guangzhou
台北|Taipeh
首尔|Seoul
悉尼|Sydney
纽约|New York
多伦多|Toronto
旧金山|San Francisco
我的城市|Meine Stadt
可以先试试|Zum Ausprobieren
未启用|Aus
用量读取未开启|Nutzung wird nicht gelesen
去设置打开 →|In Einstellungen aktivieren →
这里没有天气|Hier gibt es kein Wetter
点小沙发，坐进客厅聊天|Kleines Sofa anklicken: dazusetzen
我是 Muse，这里的秘书，带你走一圈。这两张卡片写着 Claude 和 Codex 的状态、剩余额度和重置时间。点一下卡片。|Ich bin Muse und führe hier das Sekretariat. Ich zeige dir alles. Auf diesen zwei Karten steht, was Claude und Codex tun, wie viel Kontingent übrig ist und wann es zurückgesetzt wird. Klicke auf eine Karte.
我是 Muse，这里的秘书，带你走一圈。在用 Claude 或 Codex 的话，点「去设置打开」，卡片上就会写状态和额度。不用就按「下一步」。|Ich bin Muse und führe hier das Sekretariat. Ich zeige dir alles. Nutzt du Claude oder Codex, klicke auf In Einstellungen aktivieren. Dann zeigen die Karten Status und Kontingent. Sonst wähle Weiter.
点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。|Klicke auf dieses kleine Sofa, um dich dazuzusetzen. Du kannst mit allen reden oder sie zu Kaffee oder Puzzle einladen.
点「河湾生活」，给小屋换配色和摆设，也能看他们四个的关系。|Klicke auf Leben, um Farben und Gegenstände zu ändern und zu sehen, wie die vier sich verstehen.
干活时点「小窗」，小屋会收成一条，放在屏幕角上。|Klicke beim Arbeiten auf Mini. Das Cottage wird zu einer Leiste in der Ecke des Bildschirms.
其他能玩的都在「更多」里。先看「小屋导览」，每样东西在哪、能干什么，都写在上面。|Alles andere steht unter Mehr. Beginne mit dem Rundgang: Er zeigt, wo jedes Ding ist und was es kann.
哪边在等你，状态会变红，小人头上冒感叹号，任务栏也会闪。额度剩不到两成，横条变红。|Wartet jemand auf dich, wird der Status rot, über der Figur erscheint ein Ausrufezeichen und die Taskleiste blinkt. Der Balken wird rot, wenn weniger als 20 % übrig sind.
以后想改，点「更多 → 语言 / Language · Setup」。|Später änderst du das unter Mehr → Sprache / Language · Setup.
你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。|Du sitzt. Schreib etwas in das Fenster, das sich geöffnet hat, und sie antworten. Schließe das Fenster, um aufzustehen.
点一种配色看效果，拖绿框能换摆设的位置。满意了点「保存并应用」。|Klicke auf Farben, um sie anzusehen, oder ziehe einen grünen Rahmen, um etwas umzustellen. Mit Anwenden behältst du es.
收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。|Eingeklappt. Klicke auf die Leiste, um sie zu öffnen. Geht die Maus weg, klappt sie wieder zu. Mit Groß kommst du zurück, dann geht es weiter.
图上的数字对着下面的清单，点一下就能打开。带路到这里，想再看就点「更多 → 重看引导」。|Die Zahlen im Bild gehören zur Liste darunter. Ein Klick öffnet das Ding. Das war die Führung. Du findest sie unter Mehr → Führung wiederholen.
跳过引导|Führung überspringen
回大窗|Zurück zu Groß
打开导览|Rundgang öffnen
重看引导|Führung wiederholen
填 Claude 额度|Claude-Kontingent eintragen
照官方用量页填一次就有|Von der Nutzungsseite abtippen
去填写 →|Eintragen →
小屋里能玩什么，点这里看看|Sieh dir an, was du hier tun kannst
下一步|Weiter
知道了|Verstanden
点猫，它会醒来|Katze anklicken und wecken
点拼图，看大家一起拼|Puzzle anklicken und zusehen
「河湾生活」里能布置小屋|Räume unter Leben einrichten
「小屋对话」里看聊天记录|Gespräche unter Chat lesen
点小人，看 TA 在做什么|Figur anklicken: Was macht sie?
小屋时间|Hüttenzeit
最近一次采用的修改（− 删除，+ 新增）|Zuletzt übernommene Änderungen (− entfernt, + neu)
为保护额度，派单前请在「更多 → 语言 / Language · Setup」启用本机用量读取。|Zum Schutz deines Kontingents zuerst unter Mehr → Language · Setup die Nutzungsdaten einschalten.
最后以平台账单为准。只有 Muse 算进所设月预算。|Maßgeblich ist die Rechnung des Anbieters. Nur Muse zählt zum Monatsbudget.
删除本机这份任务、交接和全部用量明细？书架、服务端和月预算账本不变。旧备份可能留有加密副本，可在「存档备份」中另行清理旧交接。|Diese Aufgabe, ihre Übergabe und alle Nutzungsdaten von diesem PC löschen? Bücher, Anbieterdaten und Budget bleiben. Ältere Sicherungen können eine verschlüsselte Kopie enthalten, die du im Sicherungsfenster löschen kannst.
无法保存返工状态，未派单。|Status konnte nicht gespeichert werden. Nichts wurde gesendet.
正在检查 Claude 登录，尚未发送返工请求…|Claude-Anmeldung wird geprüft. Noch nichts gesendet…
Claude 尚未就绪，请在接口设置检查登录。未派单。|Claude ist nicht bereit. Prüfe die Anmeldung unter Konten. Nichts wurde gesendet.
任务已变化，取消返工。|Die Aufgabe hat sich geändert, Überarbeitung abgebrochen.
已确认，登录检查未完成，未派单。|Bestätigt, aber die Anmeldeprüfung wurde nicht fertig. Nichts wurde gesendet.
已进入发送阶段，结果未知，请核对用量后再决定是否重试。|Das Senden hatte begonnen, das Ergebnis ist unbekannt. Prüfe deine Nutzung vor einem neuen Versuch.
退出时已中止。未派单。|Beim Beenden gestoppt. Nichts wurde gesendet.
退出时已中止。结果未知，已发送请求可能计费。|Beim Beenden gestoppt. Ergebnis unbekannt, die Anfrage kann berechnet werden.
仅已交付且有明确错误的成品可以返工。|Nur fertige Arbeiten mit klaren Fehlern können überarbeitet werden.
返工格式或行号有误，保留原稿，未重试。|Format oder Zeilennummer falsch. Original behalten, kein neuer Versuch.
当前成品无需返工。|Diese Arbeit braucht keine Überarbeitung.
没有可采用的修改，保留原稿，未重试。|Keine brauchbaren Änderungen. Original behalten, kein neuer Versuch.
返工稿丢失链接或引入检索以外的链接，保留原稿。|Links fehlen oder stammen nicht aus der Suche. Original behalten.
返工稿删去了待核实提示，保留原稿。|Ein Prüfhinweis wurde entfernt. Original behalten.
返工稿丢失可核对的出处，保留原稿。|Eine prüfbare Quelle fehlt. Original behalten.
返工稿改动了已有题面，保留原题和复习进度。|Bestehende Fragen wurden geändert. Originalfragen und Lernstand bleiben.
自动优先 Claude，按当前额度调整。|Claude bevorzugt, je nach Kontingent.
Codex 低于 10%，本单跳过普通复核。|Codex unter 10 %. Die Prüfung entfällt.
普通任务跳过咨询，选四人请点强制参与。|Einfache Aufgabe, keine Rückfrage. Immer wählen für alle vier.
只用公开关键词搜索，不带任务和附件。|Sucht nur öffentliche Stichwörter, nichts Eigenes.
一步最多写约 800 字，长文请分段来。|Ein Schritt schreibt etwa 800 Zeichen. Lange Texte aufteilen.
任务超过 2400 字，请缩短。|Über 2400 Zeichen. Bitte kürzen.
写一个说法，正方支持，反方反对。写「A 还是 B」，正方主张 A，反方主张 B。|Eine These zum Debattieren schreiben, oder „A oder B“, dann vertritt jede Seite eine Option.
Claude 看书出题，Codex 逐题追问。最多 8 题，收到就进卡片盒。|Claude schreibt bis zu 8 Fragen, Codex ergänzt Nachfragen. Sie landen in der Quizbox.
不发送给 Google，最省额度。|Nichts geht an Google. Spart am meisten.
仅复杂任务由 Muse 按需咨询。|Muse fragt nur bei Schwierigem nach.
由 Muse 决定，最多咨询一次。|Muse entscheidet. Höchstens eine Rückfrage.
必问一次，失败暂停，不自动重试。|Eine Rückfrage. Pause bei Fehler.
Claude 查文献，Gemini 汇报，Muse 记录|Claude sucht, Gemini berichtet, Muse notiert
开场后补一次证据，可能产生 Google 费用。|Holt einmal Belege. Google kann abrechnen.
书架还空着。|Noch keine Bücher.
选了资料就优先用资料。|Gewählte Quellen gehen vor.
协作完成或遇到错误后自动关闭，不会自行重试。|Das Team schaltet sich nach jeder Aufgabe oder jedem Fehler ab. Es versucht nichts von selbst erneut.
密钥只在本机加密保存，请勿粘贴到任务里。检查接口不会发起推理。|Schlüssel sind auf diesem PC verschlüsselt. Nie in eine Aufgabe einfügen. Prüfen ruft kein Modell auf.
Muse 上次没写完就到了长度上限，已暂停。点「确认续接」会重做这一步，再花一次钱。|Muse hat die Längengrenze erreicht und pausiert. Fortsetzen wiederholt den Schritt und kostet erneut.
正在检查登录与密钥，尚未发送任务…|Anmeldung und Schlüssel werden geprüft. Noch nichts gesendet…
正在检查登录状态…|Anmeldung wird geprüft…
检查结束，未向模型派单。|Prüfung fertig. Kein Modell aufgerufen.
正在打开登录入口…|Anmeldung wird geöffnet…
请自行在官方窗口完成登录，再点「检查接口」。|Im offiziellen Fenster anmelden, dann Prüfen wählen.
辩论结束，Muse 已总结。|Debatte beendet. Muse hat das Fazit gezogen.
题出好了，点「去抽问」就能练。|Fragen sind fertig. Zum Üben Quiz wählen.
Gemini 已汇报，Muse 已记录。|Gemini hat berichtet und Muse hat es notiert.
Muse 已汇报。本次协作已关闭。|Muse hat berichtet. Das Team ist wieder aus.
抽问卡保存失败，题目仍在协作记录里。|Quizkarten nicht gespeichert. Die Fragen stehen noch im Verlauf.
书架保存失败，这一单仍在协作记录里。|Nicht in Bücher gespeichert. Die Aufgabe steht noch im Verlauf.
未授权使用付费额度，未派单。可以等 5 小时额度重置后再开启。|Bezahltes Guthaben nicht erlaubt, nichts gesendet. Du kannst auf die 5-Stunden-Rücksetzung warten.
无法读取上次交接。请检查 Windows 账户，或在记录页清除。|Letzte Übergabe nicht lesbar. Windows-Konto prüfen oder im Verlauf löschen.
无法保存加密交接，未发送任务。|Verschlüsselte Übergabe nicht speicherbar. Nichts wurde gesendet.
加密保存失败，已停止。请在关闭前复制当前结果。|Verschlüsseltes Speichern fehlgeschlagen, gestoppt. Ergebnis vor dem Schließen kopieren.
Codex 5 小时额度已用完，已暂停。点「确认续接」选择付费额度，或等重置。|Das 5-Stunden-Kontingent von Codex ist verbraucht, Pause. Fortsetzen für bezahltes Guthaben oder abwarten.
已停止。已发送的请求可能仍会计费。|Gestoppt. Bereits Gesendetes kann berechnet werden.
已停止读取，未添加本次资料。|Lesen gestoppt. Diese Quelle wurde nicht hinzugefügt.
操作未完成，请检查接口和网络。|Nicht fertig. Dienst und Netzwerk prüfen.
用量保存失败，已停止。|Nutzung nicht speicherbar, gestoppt.
这一步没做成，已停下，后面的步骤不会再派。|Dieser Schritt ist fehlgeschlagen. Weitere werden nicht gesendet.
已停止|Gestoppt
已复制。|Kopiert.
记录已删除。|Eintrag gelöscht.
删除失败，请检查文件权限。|Nicht gelöscht. Dateirechte prüfen.
已读取，尚未发给模型。请检查下方预览。|Gelesen, an kein Modell gesendet. Bitte die Vorschau unten prüfen.
正在本机提取 PDF…|PDF wird auf diesem PC gelesen…
正在只读访问选定的 Notion 资料…|Gewählte Notion-Quelle wird gelesen…
请填写 1 到 240 字的公开检索词。|1 bis 240 Zeichen öffentliche Stichwörter eingeben.
写入失败，请检查本机目录权限。|Schreiben fehlgeschlagen. Ordnerrechte prüfen.
团队正在忙，等这一单结束再来。|Das Team ist beschäftigt. Danach erneut versuchen.
先挑一本书，或者在「资料与检索」里选一份资料。|Erst ein Buch wählen oder eine Datei unter Quellen.
全文接收人未参与写作或复核，请重新选择资料范围。|Wer den Volltext erhält, hat hier keinen Schritt. Umfang neu wählen.
正在读取额度，请稍后。|Kontingent wird gelesen. Bitte warten.
Codex 周额度已用完，请重置后交接。|Wochenkontingent von Codex verbraucht. Nach der Rücksetzung weiter.
Codex 额度已用完，请重置后交接。|Kontingent von Codex verbraucht. Nach der Rücksetzung weiter.
Claude 剩余额度估计为零，已暂停。请核对额度或等重置。|Claude-Kontingent wohl bei null, Pause. Prüfen oder auf die Rücksetzung warten.
双方偏低，请确认是否继续|beide knapp, bitte bestätigen
调用 Codex 需确认付费|Codex braucht bezahlte Freigabe
请输入 1 到 2400 字的任务。|Eine Aufgabe mit 1 bis 2400 Zeichen eingeben.
文献检索需要公开关键词和 Gemini 汇报授权。|Die Suche braucht öffentliche Stichwörter und die Erlaubnis für Geminis Bericht.
资料过长，请缩小范围或改用智能摘录。|Quellen zu lang. Eingrenzen oder Auszüge nutzen.
回复为空、过长或顺序异常，未继续派单。|Antwort leer, zu lang oder in falscher Reihenfolge. Hier gestoppt.
汇报缺少来源或出现检索以外的链接，已暂停。请对照 Claude 的检索记录。|Im Bericht fehlen Quellen oder es gibt fremde Links, Pause. Mit Claudes Suchnotizen vergleichen.
没认出一道完整的题，已暂停。续接会重新出题并计费。|Keine vollständige Frage gefunden, Pause. Fortsetzen schreibt neue und kostet erneut.
Windows 无法保护或解锁记录，请检查当前账户。|Windows kann den Eintrag nicht sperren oder öffnen. Aktuelles Konto prüfen.
本地记录异常，请检查。|Der lokale Eintrag ist beschädigt. Bitte prüfen.
请填写完整的 API 密钥，不含空格或换行。|Den ganzen API-Schlüssel ohne Leerzeichen oder Umbrüche eingeben.
已停止，未继续派单。|Gestoppt. Nichts weiter wurde gesendet.
Claude 检索未返回完整结果，已暂停。|Claudes Suche war unvollständig, Pause.
未核对到 Claude 搜索返回的引用链接，已暂停。请检查搜索权限或关键词。|Keine zitierten Links in Claudes Suche, Pause. Suchzugriff oder Stichwörter prüfen.
缺少官方 API 密钥。|Der offizielle API-Schlüssel fehlt.
回复超出容量，已停止。|Antwort zu groß, gestoppt.
缺少费用预留。|Kein Budget reserviert.
回复超过 2400 字，已停止转发。|Antwort über 2400 Zeichen. Sie wurde nicht weitergegeben.
Muse 账本写入失败，已暂停。|Muses Kostenbuch nicht beschreibbar, Pause.
Muse 账本异常，已暂停。|Muses Kostenbuch ist beschädigt, Pause.
Muse 剩余预算不足以预留本次费用，已暂停。|Muses Restbudget reicht nicht für diesen Schritt, Pause.
PDF 超过 64 MB，请先拆分。|Das PDF ist größer als 64 MB. Bitte erst teilen.
页码请填 3 或 3-12，留空表示全部。|Seiten als 3 oder 3-12 eingeben. Leer für alle.
请检查页码范围。|Seitenbereich prüfen.
PDF 处理超时，请减少页数。|Das PDF dauerte zu lange. Weniger Seiten nehmen.
PDF 读取失败，请检查文件或减少页数。|PDF nicht lesbar. Datei prüfen oder weniger Seiten nehmen.
没有可用文字 请检查 OCR 设置。|Kein Text gefunden. OCR-Einstellung prüfen.
资料过大，请缩小范围。|Quelle zu groß. Bitte eingrenzen.
请粘贴 Notion 页面或数据库的链接或 ID。|Link oder ID einer Notion-Seite oder -Datenbank einfügen.
请在接口设置中保存 Notion 只读连接密钥。|Erst einen Notion-Leseschlüssel unter Konten sichern.
Notion 内容层级过多，请选择更小的页面。|Diese Notion-Seite ist zu tief verschachtelt. Kleinere wählen.
数据库含多个数据源或没有可读源，请选「数据源」并填指定源 ID。|Mehrere oder keine lesbaren Quellen. Datenquelle wählen und ID eingeben.
未找到可读文字，请检查类型和授权。|Kein lesbarer Text. Typ und Zugriff prüfen.
内容超过 50 万字，请缩小资料范围。|Über 500 000 Zeichen. Quelle eingrenzen.
只在本单读取。PDF 留空读全部，最多 80 页。Notion 请先在接口设置保存只读密钥。|Nur für diese Aufgabe. Leer liest alles, höchstens 80 Seiten. Notion braucht einen Leseschlüssel.
仅确认派单后联网。Claude 搜索公开文献，Gemini 汇报，Muse 记录。请勿填私人信息。|Geht erst nach deiner Bestätigung online. Claude sucht öffentliche Arbeiten. Nichts Privates eingeben.
先填任务，再选资料。这里会展示按任务关键词筛选的原文和出处。|Erst die Aufgabe schreiben, dann Quellen wählen. Hier erscheinen passende Auszüge mit Herkunft.
全文仅给指定人，最多 5 万字。任务修改后会重新选段。关闭窗口清空未提交资料。|Volltext geht an eine Person, höchstens 50 000 Zeichen. Schließen löscht nicht gesendete Quellen.
检查仅确认本地状态，API 权限以实际调用为准。|Prüft nur lokal. API-Zugriff zeigt sich bei Nutzung.
授权过程在官方登录窗口完成|Anmeldung im offiziellen Fenster
通过官方接口协作，独立于桌面聊天。Muse 必需，Gemini 可选。小屋不会自动绑定或购买套餐。|Nutzt offizielle APIs, getrennt von Desktop-Chats. Muse ist Pflicht, Gemini freiwillig. Es wird nichts gekauft.
还没有团队记录。|Noch kein Teamverlauf.
检查失败，请重新配置|Prüfung fehlgeschlagen. Neu einrichten
需要登录 Claude Code|Bei Claude Code anmelden
请使用 Claude 订阅登录|Mit einem Claude-Abo anmelden
需要使用 ChatGPT 登录|Mit ChatGPT anmelden
登录检查失败|Anmeldeprüfung fehlgeschlagen
请暂停并交接，重置后继续|Bis zur Rücksetzung pausieren und übergeben
每周额度已用完|Wochenkontingent verbraucht
请暂停并交接|pausieren und übergeben
Muse 写好了这周的小屋周报|Muse hat den Wochenbericht fertig
Muse 写好了上周的小屋周报|Muse hat den Bericht der letzten Woche fertig
今天的存档没备份成功，点开看原因|Heutige Sicherung fehlgeschlagen. Warum?
一幅拼图拼完了，点开看看|Ein Puzzle ist fertig. Schau mal
有新书上架，点开看看|Ein neues Buch steht im Regal
今晚有新一集|Heute Abend neue Folge
最后一分钟|letzte Minute
Muse 贴了今天的早报|Muse hat die Morgenpost angeheftet
查看小屋生活日志|Lebenslog öffnen
他们正在聚会，稍后再碰杯吧|Sie treffen sich gerade. Später nochmal
陪读中，到点了再碰杯|Fokuszeit läuft. Danach nochmal
两杯咖啡，沙发上见！|Zwei Kaffee, bis gleich auf dem Sofa!
咖啡机有人用，稍等一会儿|Die Kaffeemaschine ist belegt. Moment
等 Claude 和 Codex 都空闲时再碰杯|Nochmal, wenn Claude und Codex frei sind
陪读中，到点了再一起玩|Fokuszeit läuft. Danach spielen
这个位置有人了，换个活动吧|Der Platz ist belegt. Etwas anderes wählen
正在忙，空闲后再来吧|Gerade beschäftigt. Später nochmal
正在工作，空闲后再来吧|Arbeitet gerade. Später nochmal
请在原窗口确认或拒绝|Im ursprünglichen Fenster zustimmen oder ablehnen
这是预览，稍后回到实际状态|Vorschau. Gleich kommt der echte Status zurück
快上课了，先核对一下课表。|Gleich ist Unterricht. Stundenplan prüfen.
上课时间，小屋放轻动作，陪你看书。|Unterrichtszeit. Das Cottage bleibt leise.
今天有学习安排，看看书和便签。|Lerntag. Bücher und Notizen durchsehen.
窗外有些冷或在下雨，来杯热咖啡吧。|Draußen ist es kalt oder nass. Zeit für heißen Kaffee.
天气暖和，给绿植浇点水。|Heute ist es warm. Pflanzen gießen.
夜深了，去窗边看看河上的灯。|Es ist spät. Schau auf die Lichter am Fluss.
课间留点空，喝杯咖啡，陪猫玩一会儿。|Mach Pause, trink Kaffee, spiel mit der Katze.
天气每 15 分钟更新|Wetter alle 15 Minuten neu
获取失败，5 分钟后重试|Fehlgeschlagen, neuer Versuch in 5 Minuten
导入方法见《更新小屋日程》|zum Import siehe 更新小屋日程.md
房间里的家具和墙上的东西都能点，右键小人有更多。工作和待确认优先。|Möbel und Wände sind anklickbar. Rechtsklick auf Bewohner für mehr. Arbeit geht vor.
打开小屋对话   ›|Chat öffnen   ›
选好人，点活动就开始。三人及以上还可以预约。|Personen wählen, dann eine Aktivität. Ab drei geht auch ein Plan.
再点一位伙伴，或选「四人一起」。|Noch jemanden wählen, oder Alle vier.
也可以先约好，约十分钟后再聚。|Oder für in etwa zehn Minuten planen.
选好搭档和活动，就能看到他们的对话。|Wer und was wählen, dann erscheint der Chat hier.
空闲时也会随机开始。|Chats beginnen auch von selbst.
要不要叫上大家？|Alle einladen?
聚会进行中，真实工作和待确认随时优先。|Treffen läuft. Echte Arbeit und Freigaben gehen vor.
按需生成，聊完释放显存。只记小屋对白。|Entsteht bei Bedarf, danach wird GPU-Speicher frei.
原创台词模式，不运行模型。|Fertige Dialoge. Kein Modell läuft.
正在本机生成对白，稍等几秒…|Dialog entsteht auf diesem PC…
记忆、约定或日志保存失败，请检查磁盘。|Erinnerungen, Pläne oder Log nicht gespeichert. Datenträger prüfen.
本次未能保存，检查目录权限。|Nicht gespeichert. Ordnerrechte prüfen.
今天还没有聚会记录。|Heute noch keine Treffen.
聚会结束后，会在这里留下每个人的原话。|Jedes Treffen hinterlässt hier sein Gespräch.
新记录标明发起方式，旧记录只显示参与者。|Neue Einträge zeigen, wer begonnen hat.
日志保存失败，请检查磁盘。|Log nicht gespeichert. Datenträger prüfen.
记录来自小屋里的对话。|Aus einem Gespräch im Cottage.
这段对话提前结束，未写入角色记忆。|Dieser Chat endete früh und wurde nicht gemerkt.
上方保留当初的邀请和答复。|Einladung und Antwort stehen weiter oben.
离线的小人可以来客串，卡片仍显示真实状态。|Auch Offline-Bewohner dürfen kommen. Karten zeigen den echten Status.
只邀请在线且空闲的小人。|Lädt nur ein, wer online und frei ist.
优先用 4B，显存或内存不够时改用 1.7B。|Bevorzugt 4B, bei wenig Speicher 1.7B.
固定用小模型，更省资源，对白会差一些。|Immer das kleine Modell. Leichter, einfachere Dialoge.
用 4B，显存或内存不够时仍会改用 1.7B。|Nutzt 4B, bei wenig Speicher 1.7B.
只用原创台词，不运行模型。|Nur fertige Dialoge. Kein Modell läuft.
自动聚会已关，最小化后也不会自己开始。|Treffen sind aus, auch minimiert.
不会自己开始，约定也要手动赴约。|Nichts beginnt von selbst. Pläne von Hand starten.
本地模型已关，后台使用原创台词。|Lokales Modell ist aus. Nutzt fertige Dialoge.
条件够才用 4B，每十分钟最多一次，其余用原创台词。|4B höchstens alle zehn Minuten, sonst fertige Dialoge.
用 1.7B，每十分钟最多一次，其余用原创台词。|1.7B höchstens alle zehn Minuten, sonst fertige Dialoge.
聚会和赴约照常，只用原创台词，不加载模型。|Treffen laufen mit fertigen Dialogen. Kein Modell lädt.
最小化后暂停活动，恢复窗口时优先补约。|Pausiert minimiert. Verpasste Pläne kommen danach zuerst.
节能避让（电池、全屏、显卡忙）始终有效。|Weicht bei Akku, Vollbild oder belegter GPU immer aus.
到点自动相聚，忙完再赴约。点「现在去」可提前开场。|Sie treffen sich pünktlich oder nach der Arbeit. Starten geht früher.
自动聚会已关。点「现在去」仍可手动赴约。|Treffen sind aus. Starten geht trotzdem.
等他们说好一起做一件事。|Wartet, bis sie etwas planen.
只安排小屋里的活动，不会写入你的日历。|Nur Aktivitäten im Cottage. Dein Kalender bleibt gleich.
约定保存失败，请检查磁盘。|Pläne nicht gespeichert. Datenträger prüfen.
先等当前活动、提醒或课程结束，约定会保留。|Auf das Ende von Aktivität oder Unterricht warten. Der Plan bleibt.
等一次完整的 AI 聚会，留下第一则回忆。|Das erste ganze Treffen hinterlässt hier eine Erinnerung.
已固定，点一下恢复自动收回|Angeheftet. Klick klappt wieder automatisch ein
到点了，点开手动赴约|jetzt, zum Starten öffnen
到点了，等他们有空|jetzt, wartet bis alle frei sind
已有待交接任务|Offene Aufgabe
新任务将替换未完成的交接。仍要新建吗？|Eine neue Aufgabe ersetzt die offene Übergabe. Trotzdem starten?
确认本次协作|Diese Aufgabe bestätigen
确认使用付费额度|Bezahltes Guthaben bestätigen
任务中提到了 Gemini|Die Aufgabe nennt Gemini
Muse 费用提醒|Muses Budgethinweis
删除记录|Eintrag löschen
选择本单 PDF|PDF für diese Aufgabe wählen
移除密钥|Schlüssel löschen
取消这次约定？|Diesen Plan absagen?
保留原来的对话和记忆，取消这一次赴约。|Chat und Erinnerungen bleiben. Nur dieser Plan entfällt.
清空这本记忆？|Diese Erinnerungen löschen?
保存失败|Nicht gespeichert
未清空记忆。请检查磁盘。|Erinnerungen nicht gelöscht. Datenträger prüfen.
记下了，以后不聊这个 · 撤回|Gemerkt, Thema entfällt · Rückgängig
记下了，这几句不再说 · 撤回|Gemerkt, Sätze entfallen · Rückgängig
没存上，过一会儿再试 · 撤回|Nicht gespeichert, später nochmal · Rückgängig
缓存是反复读取的上下文，所以合计会很大。Claude 的数已经算上帮手。|Cache ist erneut gelesener Kontext, daher wirken die Summen hoch. Claude zählt Helfer mit.
这一单还没有用量。每做完一步记一次，以前的旧任务没有记。|Für diese Aufgabe gibt es noch keine Nutzung. Jeder fertige Schritt ergibt einen Eintrag.
数字都是 token，AI 按它计字。输入是读的，输出是写的。|Die Zahlen sind Token, so zählt KI Text. Eingabe ist Gelesenes, Ausgabe ist Geschriebenes.
复用是读过的内容再用一遍，便宜很多。新读是头一次读。|Wiederverwendet ist schon Gelesenes und viel günstiger. Neu ist zum ersten Mal Gelesenes.
写着 — 的，是对方没把数字给全。|Ein Strich (—) heißt, dass der Dienst diese Zahl nicht gemeldet hat.
Codex 和 Claude 用的是订阅，从这里看不出一单占了额度的百分之几。|Codex und Claude laufen über deine Abos. Der Anteil am Kontingent ist hier daher nicht zu sehen.
Gemini 和 Muse 按量收费，这里按 1 美元 = £0.80 估算。Gemini 有免费额度，实际可能不收钱。|Gemini und Muse rechnen nach Nutzung ab, hier geschätzt mit $1 = £0.80. Gemini hat ein Gratiskontingent, echte Kosten können null sein.
预留是对方没给用量，先按最多的算，不等于已经扣了。费用不清楚是连最多多少也没法算。|Reserviert heißt: Die Nutzung wurde nicht gemeldet, also zählt der Höchstwert. Berechnet ist er damit nicht unbedingt. Unklar heißt: Auch der Höchstwert ist unbekannt.
""") | lines("""
一|Mo
二|Di
三|Mi
四|Do
五|Fr
六|Sa
日|So
你|Du
在忙|beschäftigt
不在|nicht da
在等你处理请求|wartet auf dich
配色|Farben
枫糖|Ahorn
潮汐|Flut
莓果|Beere
松林|Kiefer
绿萝|Efeutute
书柜|Regal
暖灯|Lampe
鱼缸|Fische
花瓶|Vase
茶几|Tisch
留白|Leer
6 个安全摆位|6 Plätze
自主生活|Eigene Ideen
保存失败，原布置已保留|Nicht gespeichert. Die alte Einrichtung bleibt.
已保存，大小窗都已换装|Gespeichert. Beide Fenster sind aktuell.
拖动绿框交换摆件，或先选下方物件再点绿框。|Rahmen ziehen zum Tauschen, oder unten etwas wählen und einen Rahmen anklicken.
当前布置|Aktuell
预览中  /  未保存|Vorschau  /  nicht gespeichert
窗边放鱼缸会喂鱼，放花草会浇水。|Ein Aquarium am Fenster wird gefüttert, Pflanzen werden gegossen.
四位伙伴  /  六段关系|Vier Freunde  /  sechs Bande
每对取最近 40 场完整活动|Je Paar die letzten 40 ganzen Treffen
熟悉|Nähe
默契|Teamwork
信任|Vertrauen
最近一起做了什么|Zuletzt zusammen
等第一次碰面|Noch nie getroffen
知心好友|Enge Freunde
默契搭档|Gutes Team
老朋友|Alte Freunde
刚认识|Neue Freunde
初见|Frisch bekannt
保存失败，会在下次聚会重试。|Nicht gespeichert. Nächster Versuch nach dem nächsten Treffen.
聊天增进熟悉，游戏和拼图培养默契，守约和为伙伴做准备增加信任。|Chats bringen Nähe, Spiele und Puzzles Teamwork, gehaltene Pläne und kleine Gefallen Vertrauen.
奇遇正在上演，等它结束再试。|Eine Entdeckung läuft. Danach geht es wieder.
已有聚会，等这场结束再试。|Ein Treffen läuft. Danach geht es wieder.
你发起的活动|Von dir gestartet
空闲时主动准备|Eigene Ideen
各自活动中|Alle machen gerade ihr eigenes Ding
主动准备已暂停，仍然可以手动发起。|Eigene Ideen pausieren. Du kannst unten trotzdem etwas starten.
有提醒、预览或额度限制，暂缓发起活动。|Pausiert wegen Hinweis, Vorschau oder Kontingent.
空闲时的想法|Idee
先留些时间给日常聊天和约定。|Zeit für Chats und Pläne lassen.
两人以上有空才能开始。中途忙起来会停下，完成后才会记入关系。|Braucht zwei oder mehr, die frei sind. Arbeit bricht ab. Nur fertige Treffen zählen.
合拼河岸拼图|Flusspuzzle
筹备电影夜|Filmabend
给伙伴送咖啡|Kaffee für andere
沿用原来的聚会间隔和模型设置，不额外启动推理。|Nutzt deine Treffen- und Modelleinstellungen. Kein Modell läuft zusätzlich.
最近完成|Zuletzt fertig
生活日志  ›|Lebenslog  ›
完成一次主动准备后，记录会出现在这里。|Fertige Treffen erscheinen hier.
咖啡时间|Kaffeezeit
河岸拼图|Flusspuzzle
沙发影院|Sofakino
忙完来杯热的|Etwas Heißes nach der Arbeit
先从四个角拼起|Zuerst die Ecken
天黑后更想看电影|Am besten im Dunkeln
从咖啡机到沙发|Kaffeemaschine zum Sofa
从唱片柜到沙发|Plattenregal zum Sofa
磨豆冲泡|Bohnen mahlen
把咖啡送到沙发|Kaffee servieren
去唱片柜|Zum Regal gehen
取出拼图盒|Puzzle holen
把拼图带到桌边|Zum Tisch bringen
拼出码头|Den Kai legen
挑选影片|Film aussuchen
带回放映碟|Disc bringen
有人刚忙完，送杯咖啡|Jemand ist gerade fertig, also gibt es Kaffee
天黑了，放一场电影|Es ist dunkel, also läuft ein Film
天凉或刚起床，喝点热的|Kalt oder gerade wach, also etwas Heißes
一起动手拼出窗外的河岸|Das Ufer vor dem Fenster zusammensetzen
给伙伴留一杯咖啡|Einen Kaffee aufheben
在沙发上看一场电影|Einen Film auf dem Sofa sehen
奇遇图鉴  ›|Entdeckungen  ›
图鉴|Sammlung
额度已用完，暂停奇遇|Kontingent leer, Entdeckungen pausieren
等这段聊天结束后再来吧|Nach diesem Chat wieder versuchen
先退出动作预览，再来一次|Erst die Vorschau verlassen, dann nochmal
陪读中，到点了再来|Fokuszeit läuft. Danach geht es wieder
你正坐在客厅，起身后再来|Du sitzt in der Lounge. Steh erst auf
等处理完待确认事项再来吧|Zuerst die offene Anfrage erledigen
回到当前奇遇|Zurück zur laufenden Geschichte
随机选个结局|Zufälliges Ende
选个结局|Ende wählen
尚未遇见|Noch nicht erlebt
稀有|Selten
关上图鉴也会自动继续|Läuft weiter, auch wenn du das schließt
静静看一会儿，故事会自己继续。|Schau einfach zu. Die Geschichte läuft von selbst.
结局未解锁|Ende gesperrt
码头边的小故事|Kleine Geschichten am Kai
故事会在窗景旁出现。点下面的邮票看线索和已经遇见的结局。|Geschichten tauchen am Fenster auf. Klick eine Marke für Hinweise und Enden.
不会响铃、弹窗，也不会打断正在工作的角色。|Keine Töne, keine Pop-ups, und niemand wird bei der Arbeit gestört.
有工作提醒或正在预览，奇遇已暂停。|Pausiert wegen Arbeitshinweis oder Vorschau.
课堂期间不自动开启新故事。|Keine neuen Geschichten im Unterricht.
陪读中或你正坐在客厅，奇遇先等等。|Wartet, solange du lernst oder in der Lounge sitzt.
最近记录|Neueste
保存在这台电脑上|Auf diesem PC gespeichert
本次保存失败，请检查文件权限|Nicht gespeichert. Dateirechte prüfen
未遇见|Nicht erlebt
稀有奇遇|Seltener Fund
第一段故事结束后，会在这里留下纪念。|Deine erste fertige Geschichte bleibt hier.
剧情|Story
混合|Gemischt
安静|Ruhig
互动|Interaktiv
全部自动上演|Alle laufen von selbst
大多自动上演，偶尔请你挑结局|Meist von selbst, manchmal wählst du
每次都能选，不操作也会继续|Du kannst immer wählen oder nur zusehen
频率|Tempo
仅手动触发|Nur von Hand
约 15–25 分钟|Alle 15–25 Min.
约 5–10 分钟|Alle 5–10 Min.
约 1–3 分钟|Alle 1–3 Min.
仅在小屋可见时计时。点窗景仍可打开日程，按 Esc 收起图鉴。|Zählt nur, solange das Cottage sichtbar ist. Das Fensterbild öffnet weiter den Planer. Esc schließt.
看团队成品和验收清单，也能自己放书|Teamergebnisse, Prüflisten und eigene Bücher
把书拆成问答卡，到该复习那天提醒你|Macht Karten aus Büchern und erinnert ans Lernen
每晚一集短剧，看简介，也能重温|Jeden Abend eine kurze Folge, auch nochmal
你的小人进屋坐下，和他们说话|Setz dich dazu und rede mit ihnen
看拼到第几块了，也能叫他们来拼|Stand des Puzzles, oder bitte sie weiterzumachen
选 15 到 45 分钟，他们陪你看书|15 bis 45 Minuten wählen, sie lesen mit
每天浇一次水，长满了能采来泡茶|Täglich gießen, später für Tee pflücken
每次合照留一张，配一句当时的话|Jedes Gruppenfoto mit einem Satz von damals
贴张便条，小人看到会走过去回|Notiz anheften, jemand kommt und antwortet
周日晚上，Muse 写好这周的小结|Sonntagabend fasst Muse die Woche zusammen
存档每天自动打包，也能马上备份|Tägliche Sicherung, oder gleich jetzt
一起拼的拼图|Puzzle
窗台的薄荷|Minze
都看过了|Alles gesehen
没看过|Neu
‹ 上一页|‹ Zurück
下一页 ›|Weiter ›
每天第一次打开小屋时自动留一份|Eine Kopie pro Tag, beim ersten Öffnen
正在备份…|Sichert…
还没有备份。|Noch keine Sicherung.
关掉再打开小屋，或点下面的「立即备份」。|Cottage neu öffnen oder unten „Sichern“ wählen.
包含记忆、日程和书架。新备份排除密钥、用量历史和任务交接。|Erinnerungen, Kalender, Bücher. Ohne Schlüssel, Verlauf und Übergaben.
打开存档文件夹|Datenordner
清理旧交接|Übergaben löschen
退回旧版本…|Zurückgehen…
要恢复时：先关掉小屋，把某一份里的文件解压到存档文件夹，覆盖同名的就行。|Wiederherstellen: Cottage schließen, eine Kopie in den Datenordner entpacken und die Dateien dort ersetzen.
备份里大多是明文，请勿公开。书架加了密，只有这台电脑上你的账户能打开。旧版备份可能还留着加密的任务交接。|Fast alles in der Sicherung ist lesbarer Text, also nicht weitergeben. Bücher sind für dein Konto auf diesem PC verschlüsselt. Alte Sicherungen können noch eine verschlüsselte Übergabe enthalten.
对新版不满意，可以点「退回旧版本」，会再问你一次，现在这版也会先留好。|Neue Version gefällt nicht? Wähle „Zurückgehen“. Es fragt vorher und hebt diese Version auf.
从所有旧版小屋备份中移除协作交接副本？|Übergaben aus allen älteren Sicherungen entfernen?
这会永久移除各份备份中的 last.bin，可能涉及不同任务。当前任务、书架和其他备份内容不变。|Das löscht last.bin endgültig aus jeder Sicherung und kann mehrere Aufgaben betreffen. Die aktuelle Aufgabe, Bücher und alles andere in den Sicherungen bleiben.
正在清理旧交接…|Alte Übergaben werden gelöscht…
清理中断，请检查备份。已完成的清理不会撤销。|Löschen abgebrochen. Sicherungen prüfen. Schon gelöschte Kopien bleiben gelöscht.
清理未完成，请核对备份。|Löschen nicht fertig. Sicherungen prüfen.
打不开文件夹。|Ordner lässt sich nicht öffnen.
打开退回工具？|Werkzeug zum Zurückgehen öffnen?
会弹出一个小窗口，让你选全部退回，还是只退程序、保留新的记忆。选了才会动。|Ein kleines Fenster setzt alles zurück oder nur das Programm und behält neue Erinnerungen. Nichts ändert sich, bevor du wählst.
打不开退回工具。|Werkzeug zum Zurückgehen lässt sich nicht öffnen.
备份文件夹是链接|der Sicherungsordner ist eine Verknüpfung
备份过大或含重名条目|die Sicherung ist zu groß oder hat doppelte Einträge
写出来的备份和存档对不上|die Kopie stimmt nicht mit den Daten überein
没有写入权限|keine Schreibrechte
磁盘满了|die Festplatte ist voll
等一下就有人来看|Gleich kommt jemand und liest es
大家都在忙，便条先留着|Alle sind beschäftigt. Die Notiz wartet
先写点什么，再贴上去。|Schreib zuerst etwas.
没存上，过一会儿再试一次。|Nicht gespeichert. Versuch es später nochmal.
刚才没存上，正在重试。|Nicht gespeichert, neuer Versuch.
刚才没存上，正在重试|Nicht gespeichert, neuer Versuch
写一句，他们空了就来看|Schreib etwas. Sie lesen es, wenn sie frei sind
小人会走到秘书室看便条，再回你一两句。|Jemand geht ins Büro, liest es und schreibt zurück.
板上还空着|Noch nichts hier
随便写点什么，今天过得怎么样也行。|Schreib irgendwas, auch nur wie dein Tag war.
‹ 较新|‹ Neuer
较早 ›|Älter ›
早报|Morgenpost
确定撕掉|Abreißen
本地聊天关着|Lokaler Chat ist aus
没找到本地模型|Kein lokales Modell gefunden
电脑在用电池|Akkubetrieb
有程序在全屏|Ein Programm läuft im Vollbild
内存不够|Zu wenig Speicher
显卡正忙|Die GPU ist belegt
这句没写好|Dieser Satz ist misslungen
小屋最小化了|Das Cottage ist minimiert
本地模型没回应|Das lokale Modell antwortet nicht
大家先散了，各自回去看书|Alle gehen jetzt lesen
陪读结束|Fokuszeit vorbei
还不到一分钟，这次没记。|Unter einer Minute, nicht gezählt.
到点任务栏会闪一下|Am Ende blinkt die Taskleiste
到点会响一次|Am Ende ertönt ein Ton
再来一段|Nochmal
开始以后，小人各自回书房看书，不聚会也不打扰你。|Nach dem Start lesen alle in ihren Zimmern. Keine Treffen, keine Störung.
看多久|Zeit
日程里暂时没有课和任务，自己写就行|Keine Kurse oder Aufgaben. Schreib selbst etwas
标题藏起来了，自己写就行|Titel sind ausgeblendet. Schreib selbst etwas
自己写|Eigenes
大家都回书房看书了。关掉这个窗口也照样计时。|Alle lesen. Die Zeit läuft weiter, auch wenn du dieses Fenster schließt.
确定结束|Beenden
接着看|Weiterlesen
黑|Schwarz
深棕|Dunkelbraun
栗|Kastanie
亚麻|Flachs
灰|Grau
酒红|Weinrot
鹅黄|Gelb
藏青|Marine
奶白|Creme
松绿|Grün
粉|Rosa
先写一句再说。|Schreib zuerst einen Satz.
你已经起身了，想回来随时坐下|Du bist aufgestanden. Komm jederzeit wieder
先自己坐会儿，看看河景|Erst mal nur du. Genieß den Fluss
再坐一会儿|Wieder hinsetzen
想说什么都行|Sag, was du willst
叫名字就由那位来答，不叫就看谁先接话。|Nenn einen Namen, oder lass irgendwen antworten.
‹ 更早|‹ Älter
更新 ›|Neuer ›
说|Sagen
一起做|Zusammen
看一集连载|Folge ansehen
关掉窗口也算起身。说过的话会留着，下次还能翻到。|Fenster schließen heißt aufstehen. Das Gesagte bleibt gespeichert.
话先记着，看完书再聊。|Notiert. Wir reden nach der Fokuszeit.
没人空着，话先记下了。他们来了会接。|Niemand ist frei. Sie antworten, wenn sie kommen.
他们正玩着，想说什么照样说。|Sie spielen gerade. Du kannst trotzdem reden.
回车就能说。十分钟没动静，大家会散。|Enter zum Sprechen. Nach zehn stillen Minuten gehen alle.
选了就换上，下次坐下还是这一身。|Änderungen gelten sofort und bleiben.
陪读中，大家在看书|Fokuszeit, alle lesen
陪读中，到点了再一起玩。|Fokuszeit. Spielen geht danach.
他们正在聚会，散了再来。|Sie sind bei einem Treffen. Später nochmal.
得有两位空着才行，等他们忙完吧。|Erst müssen zwei von ihnen frei sein.
主人想一起|Du willst mitmachen
刚插下的小枝|frischer Steckling
冒新芽了|erste Triebe
小苗|ein Setzling
长开了|breitet sich aus
满满一盆|ein voller Topf
可以采了|erntereif
伦敦的夜|London bei Nacht
窗边的猫|Katze am Fenster
泰晤士河上的渡船|Fähre auf der Themse
屋顶花园|Dachgarten
雪天的轻轨|DLR im Schnee
格林尼治的傍晚|Greenwich am Abend
最后几块拼上才看清，栏杆边站着四个人。|Die letzten Teile zeigten vier Leute am Geländer.
最后几块是一只知更鸟，猫一直盯着它。|Die letzten Teile waren ein Rotkehlchen. Die Katze hatte es die ganze Zeit im Blick.
最后几块里探出一只海豹。|In den letzten Teilen tauchte eine Robbe auf.
花箱底下睡着一只狐狸。|Unter dem Blumenkasten schlief ein Fuchs.
高架桥底下堆了一个雪人。|Unter dem Viadukt stand ein Schneemann.
山坡上有一只小鹿。|Auf dem Hügel stand ein kleines Reh.
先等他们这一场聚完。|Warte, bis dieses Treffen vorbei ist.
大家正在陪读，读完再来。|Fokuszeit läuft. Danach geht es wieder.
他们一起做的，都留在这儿|Alles, was sie zusammen gemacht haben
这就去准备。|Wird vorbereitet.
这就去站好。|Sie stellen sich auf.
主人请大家拼图|Du wolltest puzzeln
拼一会儿|Puzzeln
拼完了|Fertig
正在拼|Läuft
还没拼到|Noch nicht
还没开始。下次他们一起拼图，就从四个角拼起。|Noch nicht begonnen. Beim nächsten Mal fangen sie mit den Ecken an.
回到茶几上|Aktuelles Puzzle
长成了。下次他们喝咖啡，会先采一把泡茶。|Ausgewachsen. Beim nächsten Kaffee pflücken sie etwas für Tee.
今天浇过了|Heute gegossen
浇水|Gießen
摘了薄荷，泡一壶茶|Minze für eine Kanne Tee gepflückt
采来泡茶|Für Tee pflücken
最近一周谁浇了水|Gegossen von
长到「可以采了」，他们就会采一把泡茶，剪回小苗再长。|Wenn sie erntereif ist, pflücken sie etwas für Tee und sie wächst nach.
小人浇花的时候会顺手给它浇一点。几天没人管会蔫，不会死。|Sie gießen sie mit den anderen Pflanzen. Sie kann schlapp werden, stirbt aber nie.
今天已经浇过了。|Heute schon gegossen.
浇好了。|Gegossen.
拍一张|Foto machen
还没有合照。他们拍了，就会贴在这里。|Noch keine Fotos. Neue erscheinen hier.
‹ 新一点|‹ Neuer
早一点 ›|Älter ›
抽问题|Quiz
这次的记录没存上，请检查磁盘空间。|Nicht gespeichert. Speicherplatz prüfen.
这本书删了，这一轮先停。|Das Buch wurde gelöscht, die Runde endet.
练过的卡会隔 1、3、7、14、30 天再来问一次。|Karten kommen nach 1, 3, 7, 14 und 30 Tagen wieder.
今天该复习|Heute fällig
开始|Start
去挑|Wählen
挑一本书|Buch wählen
把书里的「词：解释」和问答拆成卡，马上能练。免费。|Macht aus Begriffen und Fragen in einem Buch Karten. Gratis.
只练常错|Schwache Karten
还没有常错的卡。|Noch keine schwachen Karten.
想要更难的题|Schwerere Fragen
请 Claude 看着书出题，Codex 再逐题追问。最多 2 次请求，会用套餐额度，每次都先问你，你同意才开始。|Claude schreibt Fragen zu einem Buch, Codex hakt nach. Bis zu 2 Anfragen aus deinem Kontingent. Es fragt immer vorher.
去出题|Los
卡片和记录只加密存在这台电脑上。|Karten und Ergebnisse liegen verschlüsselt nur auf diesem PC.
书架还空着。团队做完一单会自动上架，也可以自己放一份笔记或课件。|Noch keine Bücher. Fertige Teamaufgaben landen hier, oder füge eigene Notizen oder Folien hinzu.
去书架放一本|Buch hinzufügen
没拆出现成的卡|keine fertigen Karten
请 Claude 出题|Claude fragen
练习|Üben
‹ 回首页|‹ Start
回首页|Start
「请 Claude 出题」会用团队额度，另外确认。其余都免费。|„Claude fragen“ nutzt dein Kontingent und fragt vorher. Alles andere ist gratis.
《这本书》|Dieses Buch
没有拆出现成的卡。|Keine fertigen Karten gefunden.
免费拆卡只认两种写法。一种是加粗的词后面跟着解释，另一种是先写「问：」、下一行写「答：」。这本书里没有。|Gratis-Karten brauchen eines von zwei Formaten: ein fettes Wort mit Erklärung dahinter, oder eine Zeile mit 问： und die nächste mit 答：. Dieses Buch hat beides nicht.
可以请 Claude 看着这本书出题，Codex 再追问。最多 2 次请求，会用套餐额度，先确认再开始。|Claude kann Fragen zu diesem Buch schreiben, Codex hakt nach. Bis zu 2 Anfragen aus deinem Kontingent, erst nach deiner Bestätigung.
请 Claude 出题、Codex 追问|Claude und Codex fragen
换一本|Anderes Buch
再来一次|Nochmal
新卡|Neue Karte
先在心里答一遍。|Antworte erst im Kopf.
出处|Quelle
Codex 追问|Nachfrage von Codex
Codex 提醒|Hinweis von Codex
明天再问|morgen wieder
这轮末尾再来一次|in dieser Runde nochmal
按 1、2、3 自评。|Bewerte mit 1, 2 oder 3.
空格看答案。|Leertaste zeigt die Antwort.
这一轮练完了|Runde fertig
再练没记住的|Falsche nochmal
再来一轮|Neue Runde
模糊|Unsicher
记得|Gewusst
忘了|Vergessen
以前的抽问记录打不开，已经另存，从今天重新记。|Der alte Quizverlauf lässt sich nicht öffnen. Er wurde beiseitegelegt, heute beginnt ein neuer.
抽问暂时打不开。|Das Quiz lässt sich gerade nicht öffnen.
协作|Teamaufgabe
文献|Literatur
辩论|Debatte
自己放的|Eigenes
没有名字|Ohne Titel
主笔稿|Entwurf
修订稿|Überarbeitung
检索结果|Suchergebnisse
附注|Anmerkungen
这本是你自己放进来的，没有协作过程。|Das hast du selbst hinzugefügt, daher gibt es keine Schritte.
用到的资料|Genutzte Quellen
还没有内容，先粘贴或选一个文件。|Noch nichts zu speichern. Text einfügen oder Datei wählen.
文件超过 4 MB，请拆开再放。|Die Datei ist größer als 4 MB. Teile sie erst auf.
认不出这个文件的文字，请另存为 UTF-8 再试。|Text dieser Datei nicht lesbar. Als UTF-8 speichern und nochmal versuchen.
PDF 读取失败，请检查文件。|PDF nicht lesbar. Datei prüfen.
成果|Ergebnis
这份还没存进书架，关掉就没了。要关吗？|Das ist noch nicht unter Bücher gespeichert und geht verloren. Trotzdem schließen?
这本书已经不在书架上了。|Dieses Buch steht nicht mehr im Regal.
新|Neu
没有找到。换个词试试。|Nichts gefunden. Versuch ein anderes Wort.
团队协作每做完一单，会自动收进这里：最终成品、每一步原文、用量和费用都在。|Jede fertige Teamaufgabe landet hier mit Ergebnis, allen Schritten, Nutzung und Kosten.
也可以点「放一本书」，把笔记或课件放进来，拿去抽问。|Mit „Neues Buch“ kannst du auch Notizen oder Folien ablegen und dich abfragen lassen.
只加密存在这台电脑的当前账户里。换电脑前请先导出。|Verschlüsselt für dein Konto auf diesem PC. Vor einem PC-Wechsel exportieren.
改好了|Umbenannt
没有用量记录|keine Nutzung erfasst
用量和费用|Nutzung
粘贴文字，或选 .txt、.md、.pdf。不派单，不联网。|Text einfügen oder .txt, .md, .pdf wählen. Nichts wird gesendet.
书名|Titel
选文件…|Datei…
PDF 页码|Seiten
如 2-8，空着读全部，最多 80 页|z. B. 2-8. Leer liest alle, max. 80
已复制这一页。|Seite kopiert.
导出这本书|Dieses Buch exportieren
没有导出。|Nicht exportiert.
写不进那个位置，换个文件夹再试。|Dort kann nicht geschrieben werden. Anderen Ordner wählen.
成品|Ergebnis
每一步原文|Alle Schritte
书名不能空着。|Der Titel darf nicht leer sein.
没存上，请检查文件夹权限。|Nicht gespeichert. Ordnerrechte prüfen.
这次没存下来，请检查文件夹权限。|Nicht gespeichert. Ordnerrechte prüfen.
删了找不回来。它的抽问卡和练习记录也一起删。|Das lässt sich nicht rückgängig machen. Quizkarten und Ergebnisse werden mitgelöscht.
要留一份的话，先点「导出 .md」。|Für eine Kopie zuerst exportieren.
没删掉，请检查文件夹权限。|Nicht gelöscht. Ordnerrechte prüfen.
所有文件|Alle Dateien
笔记和课件|Notizen und Folien
选一份文件|Datei wählen
框里已经有内容，换成这个文件吗？|Den Text im Feld durch diese Datei ersetzen?
正在这台电脑上读 PDF，扫描页会慢一点…|Liest das PDF auf diesem PC. Scans dauern länger…
打不开这个文件。|Diese Datei lässt sich nicht öffnen.
已停止读取。|Lesen gestoppt.
没存上，请检查磁盘空间和文件夹权限。|Nicht gespeichert. Speicherplatz und Ordnerrechte prüfen.
放好了。可以拿去抽问。|Hinzugefügt. Du kannst dich damit abfragen.
先等他们聚完这一场。|Warte, bis dieses Treffen vorbei ist.
大家正在陪读，读完再看。|Fokuszeit läuft. Schau danach.
开场啦，回客厅看。|Es geht los. Ab in die Lounge.
每晚一集，傍晚五点以后开演|Jeden Abend eine Folge, ab 17 Uhr
已演完|beendet
还没开始|nicht begonnen
换成这部|Dazu wechseln
客厅里正聚着，等这一场结束再放。|Die Lounge ist besetzt. Warte, bis das Treffen endet.
演完才算这一集，中途停了下次重来。|Eine Folge zählt erst, wenn sie zu Ende ist. Bricht sie ab, beginnt sie nächstes Mal von vorn.
五部都演完了，下一个晚上接着重温。|Alle fünf sind zu Ende. Morgen Abend gehen die Wiederholungen weiter.
五部都演完了，每晚挑一集很久没看的。|Alle fünf sind zu Ende. Jeden Abend läuft eine alte Folge.
他们有空就会自己开演，也可以现在就放。|Sie starten sie, wenn sie frei sind, oder du startest sie jetzt.
傍晚五点以后他们会自己开演，也可以现在就放。|Sie starten sie nach 17 Uhr, oder du startest sie jetzt.
停着|Pause
在演|läuft
没看|neu
演完|fertig
未放映|Noch nicht gezeigt
看过，那天的记录没留下来。|Gesehen, aber der Eintrag von dem Tag fehlt.
重温|Nochmal
太空旅途|Raumreise
海边谜案|Krimi am Meer
雪夜冒险|Schneeabenteuer
海底奇遇|Unter dem Meer
街角喜剧|Straßenkomödie
最慢的一艘货船上，老船长和新来的机修工小满，运着一只不许打开的箱子。|Auf dem langsamsten Frachter von allen fahren ein alter Kapitän und ein neuer Mechaniker eine Kiste, die niemand öffnen darf.
阿岚接手一座旧灯塔。每晚两点十分，海上总有一盏灯跟她打招呼。|Eine neue Wärterin übernimmt einen alten Leuchtturm. Jede Nacht um zehn nach zwei grüßt ein Licht auf dem Meer.
末班车开往山顶的雪线站。列车员小樵数来数去，车尾多出了一节。|Die letzte Bahn fährt hoch zur Schneegrenze. Der Schaffner zählt immer einen Wagen zu viel.
漂流瓶都会寄到海底邮局。见习邮差小贝收到一封信，地址只写着「最深处」。|Flaschenpost landet in einem Postamt am Meeresgrund. Auf einem Brief steht nur „die tiefste Stelle“.
阿圆的面包店夜夜失窃。小偷每次只拿一样，还要留下一张评语。|Eine Bäckerei wird jede Nacht bestohlen. Der Dieb nimmt ein Teil und lässt eine Bewertung da.
窝在沙发上聊天|Sofa-Chat
这周就记到这儿。|Das war diese Woche.
写好了，放进柜子里。|Fertig und abgelegt.
下周日晚上再写一份。|Nächsten Sonntagabend gibt es wieder einen.
好，这一页归档。|Gut, die Seite wird abgelegt.
短剧|Folgen
这周还没有记录。小人们聚过一场，这里就会开始写。|Diese Woche noch nichts. Der Bericht beginnt nach dem ersten Treffen.
‹ 上一周|‹ Vorige
下一周 ›|Nächste ›
已复制|Kopiert
草稿，周日 18:00 定稿|Entwurf, fertig am Sonntag 18:00
听到的几句|Aufgeschnappt
还记下了|Auch notiert
下周|Nächste Woche
还在写，周日晚上定稿。|Noch in Arbeit. Fertig am Sonntagabend.
没露面|nicht gesehen
每天用量|Pro Tag
上周的周报写好了，在文件柜里。|Der Bericht der letzten Woche liegt im Aktenschrank.
上周的小屋周报好了，点文件柜就能看！|Der Bericht der letzten Woche ist fertig. Klick auf den Aktenschrank!
明天就有一个截止，今天先看它。|Morgen ist etwas fällig, also schau es heute an.
最近的截止是明天，留点时间给它！|Die nächste Frist ist morgen. Lass dir Zeit dafür!
窗台的薄荷长满了，能摘了。|Die Minze am Fenster ist erntereif.
薄荷今天可以摘了，能泡茶！|Die Minze ist heute reif. Zeit für Tee!
小屋刚打开，等几秒再试。|Das Cottage ist gerade erst offen. Versuch es in ein paar Sekunden.
Codex 每周额度用完了，等重置后再聚。|Das Wochenkontingent von Codex ist leer. Treffen warten auf den Neustart.
正在预览动作，等它结束再试。|Eine Vorschau läuft. Danach geht es wieder.
团队正在干活，做完再试。|Das Team arbeitet. Danach geht es wieder.
先等他们聊完，或点「结束这段」。|Warte, bis sie fertig sind, oder wähle „Chat beenden“.
本地模型已关闭|Lokales Modell ist aus
记下了，以后不聊这个|Notiert, Thema gestrichen
记下了，这几句不再说|Notiert, Sätze gestrichen
没存上，过一会儿再试|Nicht gespeichert, später nochmal
撤回|Zurücknehmen
准备完成|Vorbereitet
临时散场，稍后再约|Abgebrochen, wird neu geplant
保留原来的搭档，有空时优先补约。|Dieselben Leute, zuerst dran, sobald sie frei sind.
已错过，自动聚会关闭时可手动补约。|Verpasst. Starte es von Hand, solange Treffen aus sind.
每人保留最近 80 则。新记忆摘自完整对话和赴约现场。|Je bis zu 80, aus fertigen Chats und gehaltenen Plänen.
智能模式优先 4B，资源紧张时改用 1.7B 或原创台词。|Auto nimmt 4B, sonst 1.7B oder fertige Dialoge.
有待处理提醒，稍后再聚。|Etwas braucht zuerst deine Aufmerksamkeit.
这份约定已经结束。|Dieser Plan ist schon vorbei.
这个活动暂不可用。|Das geht gerade nicht.
请选择一种准备活动。|Wähle eine der vorbereiteten Aktivitäten.
有课或正在喝咖啡，稍后再试。|Unterricht oder Kaffeepause. Später nochmal.
先给快到时间的约定留座。|Gleich beginnt ein Plan. Der geht vor.
暂时约不了这个活动。|Das lässt sich gerade nicht planen.
请选择三人或四人。|Wähle drei oder vier Leute.
等原来的搭档都有空再赴约。|Warte, bis dieselben Leute frei sind.
等四人都有空再聚，离线角色需要开启客串。|Alle vier müssen frei sein. Für Offline-Bewohner müssen Gäste an sein.
等三人都有空再聚，离线角色需要开启客串。|Alle drei müssen frei sein. Für Offline-Bewohner müssen Gäste an sein.
这对搭档暂时没空，换一组试试。|Diese zwei sind nicht frei. Nimm ein anderes Paar.
等有两位小人能参加时再聚。|Erst müssen zwei Bewohner frei sein.
请选择不同的搭档。|Wähle zwei verschiedene Leute.
串门需要一位访客和一位主人。|Ein Besuch braucht Gast und Gastgeber.
先让他们喝完咖啡。|Lass sie erst austrinken.
大家已约好啦，点「约定」就能查看或提前赴约。|Geplant. Unter „Plan“ kannst du nachsehen oder früher starten.
Claude 额度|Claude-Kontingent
只存在这台电脑上|Bleibt auf diesem PC
Claude 不在电脑上留额度记录，要照官方页面填一次。打开 Claude 的「设置 → 用量」，或在 Claude Code 里输入 /usage。|Claude speichert kein Kontingent auf deinem PC, also trag es einmal ein. Öffne in Claude „Einstellungen → Nutzung“ oder tippe /usage in Claude Code.
已用|Genutzt
几点重置|Neustart um
周几重置|Neustart am
小时|Std.
分|Min.
没在用就空着。右边填还有多久重置。|Leer lassen, wenn nicht in Gebrauch. Rechts: Zeit bis zum Neustart.
之后按这台电脑上的用量往后估，写成「约」。网页和手机上用掉的算不进来，差得多了就再填一次。|Ab hier wird mit der Nutzung auf diesem PC geschätzt und mit ~ markiert. Web und Handy zählen nicht mit. Weicht es ab, trag es neu ein.
每周已用填 0 到 100 的数。|Für die Woche eine Zahl von 0 bis 100 eingeben.
选周几，再写几点重置，比如 16:00。|Tag wählen und Uhrzeit eingeben, zum Beispiel 16:00.
5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。|Bei 5 Stunden Nutzung und Restzeit eingeben. Alle drei leer lassen, wenn nicht in Gebrauch.
没存上，请检查存档文件夹。|Nicht gespeichert. Datenordner prüfen.
记下了，卡片已经更新。|Gespeichert. Die Karte ist aktuell.
温柔细心，先问清楚再帮忙，会注意到小细节，偶尔轻声打趣。|Sanft und sorgfältig. Fragt erst, hilft dann. Bemerkt Kleinigkeiten und scherzt leise.
务实，话少，说做就做，一本正经地开玩笑，输了嘴硬，不说技术术语。|Praktisch, wortkarg, packt an. Scherzt mit ernster Miene und gibt nie zu, verloren zu haben.
好奇，爱顺着别人的话往下想，偶尔问一个出人意料的小问题。|Neugierig. Denkt die Gedanken anderer weiter und stellt manchmal eine überraschende Frage.
活泼俏皮的插画师，点子多，爱拉着大家试新鲜事。|Zeichnet lebhaft, steckt voller Ideen und bringt alle dazu, Neues zu probieren.
""")

ACTS = {k: tuple(v.split("|")) for k, v in table("""
冲咖啡|Kocht Kaffee|Kaffee kochen;喝咖啡|Trinkt Kaffee|Kaffee trinken;陪猫玩|Spielt mit der Katze|zur Katze;浇花|Gießt Pflanzen|Pflanzen gießen;喂鱼|Füttert Fische|Fische füttern;伸懒腰|Streckt sich|sich strecken;听唱片|Hört eine Platte|Platten hören;翻书|Sichtet Bücher|Bücher sichten;看日程|Schaut in den Planer|zum Planer;看河景|Schaut auf den Fluss|zum Fluss;观星|Schaut Sterne|Sterne sehen;写便签|Schreibt eine Notiz|Notizen schreiben;歇一会儿|Ruht sich aus|sich ausruhen;看便条|Liest Notizen|Notizen lesen;陪你坐坐|Sitzt bei dir|zu dir;看书|Liest|lesen
看电影|Schaut einen Film|einen Film sehen;拼图|Puzzelt|puzzeln;写卡片|Schreibt Karten|Karten schreiben;玩游戏|Spielt|spielen;拍合照|Macht ein Foto|ein Foto machen;串门|Zu Besuch|zu Besuch;聊天|Plaudert|plaudern;招待客人|Hat Besuch|Besuch empfangen;走到咖啡机|Holt Kaffee|Kaffee holen;磨豆冲泡|Mahlt Bohnen|Bohnen mahlen;把咖啡送到沙发|Serviert Kaffee|Kaffee servieren;一起喝咖啡|Trinkt Kaffee|Kaffee trinken;去唱片柜|Am Plattenregal|zum Plattenregal;取出拼图盒|Holt das Puzzle|das Puzzle holen;把拼图带到桌边|Bringt das Puzzle|das Puzzle bringen;拼出码头|Puzzelt|puzzeln;走到唱片柜|Am Plattenregal|zum Plattenregal;挑选影片|Wählt einen Film|einen Film wählen;带回放映碟|Bringt den Film|den Film holen
写文件|Schreibt Dateien|Dateien schreiben;翻资料|Liest Dateien|Dateien lesen;运行命令|Führt Befehl aus|einen Befehl ausführen;上网查资料|Sucht im Web|im Web suchen;安排帮手|Weist Helfer ein|Helfer einweisen;思考|Denkt nach|nachdenken;写回复|Schreibt Antwort|antworten;用工具|Nutzt ein Werkzeug|ein Werkzeug nutzen;等帮手完成|Wartet auf Helfer|warten;协调帮手|Leitet Helfer|Helfer leiten;操作电脑|Bedient den PC|den PC bedienen;等待任务|Wartet auf Aufgabe|warten
""").items()}

RULES = {
    "Claude revision {1}": "Claude-Überarbeitung {1}",
    "revision {1}": "Überarbeitung {1}",
    "Revision no. {1}": "Nacharbeit Nr. {1}",
    "{1} on this PC · {t2}": "{1} auf diesem PC · {t2}",
    "Claude finished. Issues {1} → {2}.": "Claude ist fertig. Probleme {1} → {2}.",
    "The check did not improve or found new problems ({1} → {2}). Original kept.": "Die Prüfung wurde nicht besser oder fand neue Probleme ({1} → {2}). Original behalten.",
    "{t1} Nothing was sent.": "{t1} Nichts wurde gesendet.",
    "{t1} This revision could not be saved. Copy the result first.": "{t1} Diese Überarbeitung konnte nicht gespeichert werden. Kopiere zuerst das Ergebnis.",
    "Muse's £{1} monthly budget is used up. Paused until next month, London time.": "Muses Monatsbudget von £{1} ist verbraucht. Pause bis nächsten Monat, Londoner Zeit.",
    "Life in {t1}": "Alltag in {t1}",
    "{t1} time only": "Nur Ortszeit {t1}",
    "{t1} · Preview": "{t1} · Vorschau",
    "Updated {1}": "Stand {1}",
    "{1} memory": "{1} Speicher",
    "Claude quota estimated, checked {d1}": "Claude-Kontingent geschätzt, geprüft {d1}",
    "Claude quota estimated": "Claude-Kontingent geschätzt",
    "Waiting for {1} · {t2}. You can stop at any time.": "Wartet auf {1} · {t2}. Jederzeit stoppbar.",
    "Up to {n1:request|requests} · Codex max {2} · {t3}": "Max. {n1:Anfrage|Anfragen} · Codex max. {2} · {t3}",
    "Up to {n1:request|requests} · Codex max {2}": "Max. {n1:Anfrage|Anfragen} · Codex max. {2}",
    "{t1} ≤ {2} words": "{t1} ≤ {2} Wörter",
    "{t1} ≤ {2} chars": "{t1} ≤ {2} Zeichen",
    "{t1} ≥ {2} words": "{t1} ≥ {2} Wörter",
    "{t1} ≥ {2} chars": "{t1} ≥ {2} Zeichen",
    "2,400 chars": "2400 Zeichen",
    "Revision  {t1}": "Änderung  {t1}",
    "Search off": "Suche aus",
    "Search on": "Suche an",
    "Uses {n1:selected source|selected sources}, not the bookshelf.": "Nutzt {n1:gewählte Quelle|gewählte Quellen} statt des Regals.",
    "{1} argues against. Both open separately.": "{1} ist dagegen. Auftakt getrennt.",
    "{l1} not ready. Nothing was sent. Set it up, then start again.": "{l1} nicht bereit. Nichts wurde gesendet. Einrichten, dann neu starten.",
    "Muse hit the {1}-token output limit, paused. Resume costs again.": "Muse hat die Grenze von {1} Ausgabe-Token erreicht, Pause. Fortsetzen kostet erneut.",
    "Muse has used 80% of the monthly budget. {t1}": "Muse hat 80 % des Monatsbudgets verbraucht. {t1}",
    "Muse's monthly budget is used up, paused. {t1}": "Muses Monatsbudget ist verbraucht, Pause. {t1}",
    "Cannot find the {1} command-line program.": "Kommandozeilenprogramm von {1} nicht gefunden.",
    "{1} returned an incomplete result, paused.": "{1} lieferte ein unvollständiges Ergebnis, Pause.",
    "{1} timed out, paused.": "{1} hat zu lange gebraucht, Pause.",
    "{1} hit a usage limit. Check the quota.": "{1} hat eine Nutzungsgrenze erreicht. Kontingent prüfen.",
    "{1} failed (exit code {2}). Check sign-in, version and quota.": "{1} fehlgeschlagen (Code {2}). Anmeldung, Version und Kontingent prüfen.",
    "{1} returned error {2}. Check the key, access and billing.": "{1} meldet Fehler {2}. Schlüssel, Zugriff und Abrechnung prüfen.",
    "{1}'s reply was incomplete, stopped.": "Antwort von {1} unvollständig, gestoppt.",
    "{1} request failed. Check the network, sign-in and API version.": "Anfrage an {1} fehlgeschlagen. Netzwerk, Anmeldung und API-Version prüfen.",
    "Remove the {1} key from this PC?": "Den Schlüssel für {1} von diesem PC löschen?",
    "Clears only {1}'s long-term memories. Everyone else's and the last 20 chats stay.": "Löscht nur die Erinnerungen von {1}. Die der anderen und die letzten 20 Chats bleiben.",
    "{1} key removed.": "Schlüssel für {1} gelöscht.",
    "{1} key encrypted and saved.": "Schlüssel für {1} verschlüsselt gesichert.",
    "{1}Checks: {t2}.": "{1}Prüfung: {t2}.",
    "Local chat failed {1} times. See error.log": "Lokaler Chat {1}-mal fehlgeschlagen. Siehe error.log",
    "Failed {1} times. See why": "{1}-mal fehlgeschlagen. Warum?",
    "About every {1} minutes, never during class.": "Etwa alle {1} Minuten, nie im Unterricht.",
    "Built-in lines   ·   premiere": "Fertige Dialoge   ·   Premiere",
    "Built-in lines": "Fertige Dialoge",
    "page {1} / {2}": "Seite {1} / {2}",
    "Peak {1}:00": "Spitze {1}:00",
    "Peak {1}": "Spitze {1}",
    "Replies: Claude {1}, Codex {2}": "Antworten: Claude {1}, Codex {2}",
    "{t1} tokens": "{t1} Token",
    "used on {n1:day|days}": "{n1:Tag|Tage} genutzt",
    "total {t1}": "gesamt {t1}",
    "{1} {t2} quota has reset": "{1}: Kontingent zurückgesetzt ({t2})",
    "{t1} quota has reset": "Kontingent zurückgesetzt ({t1})",
    "0% left this week": "0 % übrig diese Woche",
    "Approve or decline in the original window   {t1}": "Im ursprünglichen Fenster zustimmen oder ablehnen   {t1}",
    "Go to {1} to respond": "In {1} antworten",
    "{1} saw your note and will reply later": "{1} hat deine Notiz gesehen und antwortet später",
    "{1} left a note: {t2}": "{1} hinterließ eine Notiz: {t2}",
    "{1} left a note": "{1} hinterließ eine Notiz",
    "{1} replied: {2}": "{1} antwortete: {2}",
    "{1} replied": "{1} hat geantwortet",
    "Muse posted today's briefing: {t1}": "Muses Morgenpost: {t1}",
    "{n1:card|cards} to review today": "Heute {n1:Karte|Karten} zum Wiederholen",
    "New book: {1}": "Neues Buch: {1}",
    "Rerun tonight: Ep {1}": "Heute Abend nochmal: Folge {1}",
    "Tonight: Ep {1}": "Heute Abend: Folge {1}",
    "Ep {1}": "Folge {1}",
    "{t1}, Ep {2}": "{t1}, Folge {2}",
    "{1} min left": "noch {1} Min.",
    "{1} minutes done. Rest for {2}": "{1} Minuten um. Jetzt {2} Pause",
    "Your last focus session finished: {1} min": "Deine letzte Fokuszeit ist vorbei: {1} Min.",
    "in {1} min": "in {1} Min.",
    "Start {1} min": "{1} Min. starten",
    "{1} min": "{1} Min.",
    "{1}h {2}m": "{1} Std. {2} Min.",
    "{1}h": "{1} Std.",
    "{n1:day|days}": "{n1:Tag|Tage}",
    "{n1:helper|helpers}": "{1} Helfer",
    "{1}:00": "{1}:00",
    "at {1}": "um {1}",
    "until {1}": "bis {1}",
    "since {1}": "seit {1}",
    "until {d1}": "bis {d1}",
    "Out ~{r1}": "Leer ~{r1}",
    "Resets {r1}": "Neu {r1}",
    "{n1:cost|costs} unclear": "{1}-mal Kosten unklar",
    "up to {1} more held": "bis zu {1} mehr reserviert",
    "up to {1} held": "bis zu {1} reserviert",
    "{t1} paused": "{t1} Pause",
    "{t1} held": "{t1} reserviert",
    "month {t1}": "Monat {t1}",
    "{1}% left": "{1} % übrig",
    "wind {1}": "Wind {1}",
    "Sunrise {1}": "Aufgang {1}",
    "Sunset {1}": "Untergang {1}",
    "{1} reading": "Stand {1}",
    "{n1:item|items}": "{n1:Eintrag|Einträge}",
    "{n1:source|sources}": "{n1:Quelle|Quellen}",
    "{1} to come": "{1} geplant",
    "{n1:step|steps} done": "{n1:Schritt|Schritte} fertig",
    "{n1:task|tasks} back": "{n1:Aufgabe|Aufgaben} zurück",
    "Plans  {1}": "Pläne  {1}",
    "Agreed {1}": "Vereinbart {1}",
    "due {1}": "geplant {1}",
    "done {1}": "fertig {1}",
    "Done {1}": "Erledigt {1}",
    "{t1} (preview)": "{t1} (Vorschau)",
    "Meetups {t1}": "Treffen {t1}",
    "Guests {t1}": "Gäste {t1}",
    "Model {t1}": "Modell {t1}",
    "Minimized {t1}": "Minimiert {t1}",
    "Off to visit {1}…": "Unterwegs zu {1}…",
    "{t1}, meeting up…": "{t1}, Treffen beginnt…",
    "Finding a seat for {t1} again…": "Suchen Plätze, nochmal {t1}…",
    "Finding a seat for {t1}…": "Suchen Plätze für {t1}…",
    "Guest · {a1}": "Gast · {a1}",
    "Guest · {t1}": "Gast · {t1}",
    "Waiting for {1}": "Wartet auf {1}",
    "Writing {1}": "Schreibt {1}",
    "Reading {1}": "Liest {1}",
    "Helper: {t1}": "Helfer: {t1}",
    "Now: {k1}": "Jetzt: {k1}",
    "Off to {g1}": "Geht {g1}",
    "{l1} waiting for you": "{l1} warten auf dich",
    "{1} is waiting for you": "{1} wartet auf dich",
    "{n1:call|calls} in total": "{n1:Aufruf|Aufrufe} insgesamt",
    "{n1:call|calls}": "{n1:Aufruf|Aufrufe}",
    "in {1}": "Eingabe {1}",
    "out {1}": "Ausgabe {1}",
    "{1} s": "{1} s",
    "reused {1}": "wiederverwendet {1}",
    "new {1}": "neu {1}",
    "kept {1} for reuse": "hält {1} zur Wiederverwendung",
    "Selected: {t1}. Click a green frame, or the item again to cancel.": "Gewählt: {t1}. Grünen Rahmen anklicken, oder das Teil nochmal zum Abbrechen.",
    "Own ideas  {t1}": "Eigene Ideen  {t1}",
    "Meetups: {t1}     Minimized: {t2}     Gives way before class and plans": "Treffen: {t1}     Minimiert: {t2}     Unterricht und Pläne gehen vor",
    "Met {1} / {2}    ·    Collected {3} / {4} endings": "Erlebt {1} / {2}    ·    {3} / {4} Enden gesammelt",
    "{1} still to see": "noch {1} zu sehen",
    "Latest: {1}, {2}": "Letzte: {1}, {2}",
    "{n1:copy|copies}, {2}. Keeps two weeks of daily copies and the first of each month.": "{n1:Kopie|Kopien}, {2}. Bleibt: zwei Wochen täglich und die erste jedes Monats.",
    "Backup failed, trying again in ten minutes: {t1}": "Sicherung fehlgeschlagen, neuer Versuch in zehn Minuten: {t1}",
    "Backup failed: {t1}": "Sicherung fehlgeschlagen: {t1}",
    "Cleared old handovers from {n1:backup|backups}.": "Alte Übergaben aus {n1:Sicherung|Sicherungen} gelöscht.",
    "{1} characters at most. The rest was left out.": "Höchstens {1} Zeichen. Der Rest wurde weggelassen.",
    "{1} is walking over": "{1} geht gerade hin",
    "{1} is reading it": "{1} liest sie gerade",
    "{1} is thinking…": "{1} überlegt…",
    "{1} saw it and will reply later ({t2})": "{1} hat es gesehen und antwortet später ({t2})",
    "{1} saw it and will reply later": "{1} hat es gesehen und antwortet später",
    "{1} will come and read it soon": "{1} kommt gleich und liest es",
    "{1} is at a meetup and will come after": "{1} ist bei einem Treffen und kommt danach",
    "{1} is busy. The note will wait": "{1} ist beschäftigt. Die Notiz wartet",
    "{1} is waiting for you. The note will wait": "{1} wartet auf dich. Die Notiz wartet",
    "{1} is away and will read it later": "{1} ist nicht da und liest es später",
    "{n1:note|notes}": "{n1:Notiz|Notizen}",
    "To {t1}": "An {t1}",
    "From {1}": "Von {1}",
    "Muse's briefing": "Morgenpost von Muse",
    "{1} min, and it counts.": "{1} Min., auch das zählt.",
    "{1} minutes done. Rest for {2} first.": "{1} Minuten um. Jetzt erst {2} Pause.",
    "{1} min in all, ends {2}": "{1} Min. insgesamt, bis {2}",
    "{t1} · {2} min left": "{t1} · noch {2} Min.",
    "With you: {l1}": "Bei dir: {l1}",
    "{1} went back to work.": "{1} arbeitet wieder.",
    "{1} went home.": "{1} ist nach Hause gegangen.",
    "{1} is not here, still busy.": "{1} ist nicht hier, noch beschäftigt.",
    "{1} is not here. Someone else will answer.": "{1} ist nicht hier. Jemand anders antwortet.",
    "{t1}. That was a ready-made reply.": "{t1}. Das war eine fertige Antwort.",
    "{t1} is finished and hangs in the lounge.": "{t1} ist fertig und hängt in der Lounge.",
    "Picked some mint for tea. Pots so far: {1}.": "Minze für Tee gepflückt. Kannen bisher: {1}.",
    "No. {1} · {t2}": "Nr. {1} · {t2}",
    "No. {1}": "Nr. {1}",
    "{1} / {2} pieces": "{1} / {2} Teile",
    "Finished {d1} after {n2:session|sessions}.": "Fertig {d1} nach {n2:Runde|Runden}.",
    "Last time: {d1}. {l2} added {n3:piece|pieces}.": "Zuletzt: {d1}. {l2} legten {n3:Teil|Teile}.",
    "Day {1} on the sill, picked {2}×": "Tag {1} am Fenster, {2}× gepflückt",
    "Day {1} on the sill": "Tag {1} am Fenster",
    "No water for {n1:day|days}, so it is drooping. Water will bring it back.": "{n1:Tag|Tage} ohne Wasser, sie hängt. Gießen hilft ihr wieder auf.",
    "With daily water it changes in about {n1:day|days}. It grows faster on days you water it.": "Bei täglichem Gießen sieht sie in etwa {n1:Tag|Tagen} anders aus. Gießt du selbst, wächst sie schneller.",
    "Last picked {d1}, tea by {l2}. It was cut back and grows again.": "Zuletzt gepflückt {d1}, Tee von {l2}. Sie wurde gestutzt und wächst nach.",
    "{n1:photo|photos} · page {2} / {3} · keeps 60": "{n1:Foto|Fotos} · Seite {2} / {3} · höchstens 60",
    "{1} practiced": "{1} geübt",
    "{n1:card|cards} due, {2} per round.": "{n1:Karte|Karten} fällig, {2} pro Runde.",
    "{n1:card|cards} due.": "{n1:Karte|Karten} fällig.",
    "None due today. Next: {d1}, {n2:card|cards}.": "Heute nichts fällig. Nächste: {d1}, {n2:Karte|Karten}.",
    "{n1:card|cards} forgotten before.": "{n1:Karte|Karten} schon mal vergessen.",
    "{n1:book|books}, {2} cannot be opened": "{n1:Buch|Bücher}, {2} nicht lesbar",
    "{n1:book|books}": "{n1:Buch|Bücher}",
    "{n1:card|cards}, {2} practiced": "{n1:Karte|Karten}, {2} geübt",
    "{n1:card|cards}": "{n1:Karte|Karten}",
    "Card {1} of {2}": "Karte {1} von {2}",
    "forgotten {1}×": "{1}× vergessen",
    "again in {n1:day|days}": "wieder in {n1:Tag|Tagen}",
    "{1} more": "noch {1}",
    "What does {q1} mean?": "Was bedeutet {q1}?",
    "You got all {1} this round.": "Du wusstest alle {1} in dieser Runde.",
    "This round: {n1:card|cards}, {2} remembered.": "Diese Runde: {n1:Karte|Karten}, {2} gewusst.",
    "Forgot {q1} and others again, {2} in all. I will ask again tomorrow.": "{q1} und andere wieder vergessen, zusammen {2}. Ich frage morgen nochmal.",
    "Forgot {q1} and others, {2} in all. I will ask again tomorrow.": "{q1} und andere vergessen, zusammen {2}. Ich frage morgen nochmal.",
    "Forgot {q1} again. I will ask tomorrow.": "{q1} wieder vergessen. Ich frage morgen.",
    "Forgot {q1}. I will ask tomorrow.": "{q1} vergessen. Ich frage morgen.",
    "Unsure on {1}. I will ask again tomorrow.": "Unsicher bei {1}. Ich frage morgen nochmal.",
    "Unsure on {1} more, also for tomorrow.": "Unsicher bei {1} weiteren, auch für morgen.",
    "{1} left whenever you like.": "{1} übrig, wann immer du willst.",
    "{n1:step|steps}": "{n1:Schritt|Schritte}",
    "{n1:character|characters}": "{1} Zeichen",
    "This has {1} characters, over 300,000. Split it first.": "Das sind {1} Zeichen, mehr als 300 000. Teile es erst auf.",
    "Exported {t1}: {2}": "{t1} exportiert: {2}",
    "Delete “{1}”?": "„{1}“ löschen?",
    "“{1}” deleted.": "„{1}“ gelöscht.",
    "Read {1} characters. Check them, then choose Save.": "{1} Zeichen gelesen. Kurz prüfen, dann „Sichern“.",
    "Note: {t1}": "Hinweis: {t1}",
    "Switched. It starts at Ep 1.": "Gewechselt. Es beginnt mit Folge 1.",
    "Switched. It goes on from last time.": "Gewechselt. Es geht weiter wie zuletzt.",
    "up to Ep {1}": "bis Folge {1}",
    "Play Ep {1} now": "Folge {1} starten",
    "Replay Ep {1}": "Folge {1} nochmal",
    "Back to {t1}": "Zu: {t1}",
    "Replaying {t1}": "Nochmal: {t1}",
    "Now showing: {t1}": "Läuft: {t1}",
    "Shown today: {t1}": "Lief heute: {t1}",
    "Tonight: {t1}": "Heute Abend: {t1}",
    "Tonight, again: {t1}": "Heute Abend nochmal: {t1}",
    "Next evening: {t1}.": "Am nächsten Abend: {t1}.",
    "{n1:meetup|meetups} this week, {3} of them on {d2}.": "{n1:Treffen|Treffen} diese Woche, davon {3} am {d2}.",
    "{n1:meetup|meetups} this week.": "{n1:Treffen|Treffen} diese Woche.",
    "A quiet week with {n1:meetup|meetups}.": "Eine ruhige Woche mit {n1:Treffen|Treffen}.",
    "{n1:meetup|meetups} in all this week.": "Zusammen {n1:Treffen|Treffen} diese Woche.",
    "Most often: {t1}, {n2:time|times}.": "Am häufigsten: {t1}, {2}-mal.",
    "Top of the list: {t1}, {n2:time|times}.": "Ganz vorn: {t1}, {2}-mal.",
    "The favorite: {t1}, {n2:time|times}.": "Der Liebling: {t1}, {2}-mal.",
    "Most time together: {l1}, {n2:time|times}.": "Am meisten zusammen: {l1}, {2}-mal.",
    "Most often together: {l1}, {n2:time|times}.": "Am häufigsten zu zweit: {l1}, {2}-mal.",
    "{l1} met {n2:time|times}, more than any other pair.": "{l1} trafen sich {2}-mal, mehr als alle anderen.",
    "Seen together most: {l1}, {n2:time|times}.": "Am öftesten zusammen gesehen: {l1}, {2}-mal.",
    "{l1} came most, to {n2:meetup|meetups}.": "{l1} kam am häufigsten, zu {n2:Treffen|Treffen}.",
    "Most present: {l1}, at {n2:meetup|meetups}.": "Am meisten dabei: {l1}, bei {n2:Treffen|Treffen}.",
    "{l1} came to the most, {2} in all.": "{l1} war am häufigsten da, zusammen {2}-mal.",
    "The quietest was {l1}, with {n2:line|lines}.": "Am stillsten war {l1}, mit {n2:Satz|Sätzen}.",
    "{l1} said the least, {n2:line|lines}.": "{l1} sagte am wenigsten, {n2:Satz|Sätze}.",
    "{l1} was quiet, with {n2:line|lines} this week.": "{l1} war still, mit {n2:Satz|Sätzen} diese Woche.",
    "{1}: {n2:meetup|meetups}, {n3:line|lines}": "{1}: {n2:Treffen|Treffen}, {n3:Satz|Sätze}",
    "{n1:meetup|meetups}, {n2:line|lines}": "{n1:Treffen|Treffen}, {n2:Satz|Sätze}",
    "Weekly report · {2} {1}": "Wochenbericht · {2} {1}",
    "Next week: {t1}": "Nächste Woche: {t1}",
    "{n1:class|classes}, first {d2}: {3}": "{n1:Kurs|Kurse}, zuerst {d2}: {3}",
    "{n1:class|classes}, first {d2}": "{n1:Kurs|Kurse}, zuerst {d2}",
    "Due {d1}: {2}": "Fällig {d1}: {2}",
    "Due {d1}": "Fällig {d1}",
    "{1} this week, latest: {2}": "{1} diese Woche, zuletzt: {2}",
    "latest: {1}": "zuletzt: {1}",
    "Finished {t1}": "{t1} fertig",
    "{t1}, up to Ep {2}": "{t1}, bis Folge {2}",
    "{n1:session|sessions}, {t2} at {3} / {4} pieces": "{n1:Runde|Runden}, {t2} bei {3} / {4} Teilen",
    "Picked {1}× for tea, growing again": "{1}× für Tee gepflückt, wächst nach",
    "Day {1}, {t2}": "Tag {1}, {t2}",
    "{n1:new photo|new photos} in the album": "{n1:neues Foto|neue Fotos} im Album",
    "Read with you for {t1}": "{t1} mit dir gelesen",
    "{n1:card|cards} practiced, {2} remembered": "{n1:Karte|Karten} geübt, {2} gewusst",
    "{n1:new book|new books}: {q2}": "{n1:neues Buch|neue Bücher}: {q2}",
    "{n1:new book|new books}": "{n1:neues Buch|neue Bücher}",
    "{1} from you": "{1} von dir",
    "Today: {t1} at {2}.": "Heute: {t1} um {2}.",
    "Today: {t1}, first at {2}.": "Heute: {t1}, zuerst um {2}.",
    "Still to come: {t1}, {t2}.": "Noch heute: {t1}, {t2}.",
    "next at {1}": "nächstes um {1}",
    "first at {1}": "zuerst um {1}",
    "Today: {t1}, no time given.": "Heute: {t1}, ohne Uhrzeit.",
    "{n1:class|classes} and {n2:other thing|other things}": "{n1:Kurs|Kurse} und {n2:andere Sache|andere Sachen}",
    "{n1:class|classes}": "{n1:Kurs|Kurse}",
    "{n1:thing|things} to do": "{n1:Aufgabe|Aufgaben}",
    "{n1:day|days} until the next deadline.": "Noch {n1:Tag|Tage} bis zur nächsten Frist.",
    "A deadline is due in {n1:day|days}.": "In {n1:Tag|Tagen} ist etwas fällig.",
    "A deadline is due today{1}.": "Heute ist etwas fällig{1}.",
    "{n1:quiz card|quiz cards} to review today.": "Heute {n1:Quizkarte|Quizkarten} zum Wiederholen.",
    "Last night: {t1}.": "Gestern Abend: {t1}.",
    "Last night: {t1}, the final one.": "Gestern Abend: {t1}, die letzte Folge.",
    "The {t1} puzzle was finished yesterday.": "Das Puzzle {t1} wurde gestern fertig.",
    "The {t1} puzzle was finished yesterday. Take a look!": "Das Puzzle {t1} wurde gestern fertig. Schau es dir an!",
    "{1} is waiting for you. Try again after that.": "{1} wartet auf dich. Danach nochmal versuchen.",
}

PHRASES = {
    "They act out what is really going on": "Sie zeigen, was wirklich passiert",
    "Enable activity to see them work. Hover over a monitor for half a second to see a pixel close-up.": "Mit Aktivitätsanzeige siehst du sie arbeiten. Halte die Maus eine halbe Sekunde über einen Monitor für die Nahansicht.",
    "They have characters and memories": "Sie haben Charakter und Gedächtnis",
    "They visit each other, watch films, make plans, and remember what they did together.": "Sie besuchen sich, schauen Filme, verabreden sich und merken sich, was sie zusammen gemacht haben.",
    "Your saves stay on your PC": "Deine Daten bleiben auf deinem PC",
    "No account, no ads, no tracking. Folded up, it is a small bar in the corner of your screen.": "Kein Konto, keine Werbung, kein Tracking. Eingeklappt ist es eine kleine Leiste in der Bildschirmecke.",
    "Status": "Status",
    "The corner says working, waiting for you or idle, and for how long.": "In der Ecke steht, ob gearbeitet, auf dich gewartet oder pausiert wird und wie lange schon.",
    "Quota": "Kontingent",
    "One bar for 5 hours, one for the week: what is left, when it resets, and whether it will last.": "Ein Balken für 5 Stunden, einer für die Woche: was übrig ist, wann es zurückgesetzt wird und ob es reicht.",
    "Alerts": "Hinweise",
    "The taskbar flashes when one is waiting for you. For a sound, look in More.": "Die Taskleiste blinkt, wenn jemand auf dich wartet. Einen Ton schaltest du unter Mehr ein.",
    "Writer": "Schreibt",
    "Careful and kind. While you use Claude, this one is busy in the study.": "Sorgfältig und freundlich. Nutzt du Claude, arbeitet er im Arbeitszimmer.",
    "Reviewer": "Prüft",
    "Few words, dry jokes. Does whatever your Codex is doing.": "Wenige Worte, trockener Humor. Tut, was dein Codex gerade tut.",
    "Secretary": "Sekretariat",
    "Looks after the calendar, the work plan and the reports. Draws, and hands out nicknames.": "Kümmert sich um Termine, Aufgabenverteilung und Berichte. Zeichnet und verteilt Spitznamen.",
    "On request": "Auf Wunsch",
    "Loves the stars and has the smallest room. Looks things up only when you ask.": "Mag die Sterne und hat das kleinste Zimmer. Schlägt nur nach, wenn du darum bittest.",
    "Sit in the lounge": "Setz dich dazu",
    "Click the small sofa and say something. They answer. You can change your hair and clothes too.": "Klicke auf das kleine Sofa und sag etwas, sie antworten. Frisur und Kleidung kannst du auch ändern.",
    "Watch a series": "Serien schauen",
    "{series} pixel series, one episode a night.": "{series} Pixelserien, jeden Abend eine Folge.",
    "Puzzles and mint": "Puzzle und Minze",
    "Finish a puzzle bit by bit, water the mint every day, keep photos in an album.": "Puzzle nach und nach fertigstellen, Minze täglich gießen, Fotos im Album sammeln.",
    "Leave a note": "Zettel anpinnen",
    "Write on the board. Whoever sees it walks over and replies.": "Schreib etwas ans Brett. Wer es sieht, kommt vorbei und antwortet.",
    "Small surprises": "Kleine Überraschungen",
    "{tales} little stories turn up on their own, each with two endings.": "{tales} kleine Geschichten passieren von selbst, jede mit zwei Enden.",
    "Decorate": "Gestalten",
    "Change colours and furniture, and pick from {cities} cities outside the window.": "Farben und Möbel ändern und für das Fenster unter {cities} Städten wählen.",
    "Team tasks": "Teamaufgaben",
    "Describe a job. Muse plans it, Claude and Codex write and check. Nothing starts until you confirm.": "Beschreibe eine Aufgabe. Muse plant, Claude und Codex schreiben und prüfen. Ohne deine Bestätigung startet nichts.",
    "Focus timer": "Fokuszeit",
    "Pick 15, 25 or 45 minutes. They read too, and tell you when time is up.": "Wähle 15, 25 oder 45 Minuten. Sie lesen mit und sagen Bescheid, wenn die Zeit um ist.",
    "Books and quizzes": "Bücher und Abfragen",
    "Keep finished work, search all of it, and quiz yourself before an exam.": "Fertiges aufheben, alles durchsuchen und dich vor Prüfungen abfragen.",
    "Calendar and weather": "Termine und Wetter",
    "The banner shows the time, the weather and what is next. In the morning Muse pins up a short brief.": "Oben stehen Uhrzeit, Wetter und der nächste Termin. Morgens hängt Muse eine kurze Übersicht auf.",
    "Weekly report": "Wochenbericht",
    "On Sunday evening Muse writes up your week.": "Am Sonntagabend fasst Muse deine Woche zusammen.",
    "Backups": "Sicherungen",
    "Saves are packed up every day, and you can back up any time.": "Deine Daten werden täglich gesichert, und du kannst jederzeit selbst sichern.",
    "Things to do together": "Zusammen Zeit verbringen",
    "Help while you work": "Hilfe bei der Arbeit",
    "See at a glance whether Claude and Codex are busy, waiting for you or free, and how much quota is left. Four pixel residents live here and keep you company.": "Auf einen Blick siehst du, ob Claude und Codex arbeiten, auf dich warten oder frei sind und wie viel Kontingent übrig ist. Vier Pixelbewohner leben hier und leisten dir Gesellschaft.",
    "Claude keeps no quota record on your PC. Copy the numbers from its usage page once and the cottage estimates from there.": "Claude speichert das Kontingent nicht auf deinem PC. Trage einmal die Zahlen der Nutzungsseite ein, danach schätzt das Cottage weiter.",
    "Example": "Beispiel",
    "Meet the four residents": "Die vier Bewohner",
    "They are made-up characters and normally speak built-in lines, in Chinese, at no cost. With an NVIDIA graphics card you can add a local model so they think up their own.": "Sie sind erfunden und sprechen meist fertige Sätze, auf Chinesisch und kostenlos. Mit einer NVIDIA-Grafikkarte kannst du ein lokales Modell ergänzen, dann denken sie sich eigene aus.",
    "Coming later: a room of your own, friendship levels, gifts, and sleeping, eating and bathing.": "Später kommen: ein eigenes Zimmer, Freundschaftsstufen, Geschenke sowie Schlafen, Essen und Baden.",
    "Team tasks use your own accounts and quota and may cost money. You see what is sent before you confirm. Everything else is free.": "Teamaufgaben nutzen deine Konten und dein Kontingent und können Geld kosten. Vor dem Bestätigen siehst du, was gesendet wird. Alles andere ist kostenlos.",
    "Choose, then step inside": "Auswählen und eintreten",
    "No account needed. You can leave all three off and change them later.": "Kein Konto nötig. Du kannst alles auslassen und später ändern.",
    "Clear all": "Alle abwählen",
    "Next": "Weiter",
    "Status and quota at a glance": "Status und Kontingent auf einen Blick",
    "Turn on usage reading and each gets a card. The numbers come from records on this PC, so there is nothing to sign in to.": "Schalte das Lesen der Nutzung ein, dann bekommt jeder eine Karte. Die Zahlen stammen aus Daten auf diesem PC, ohne Anmeldung.",
    "Found folders for {names}. Usage depends on the available records.": "Ordner für {names} gefunden. Nutzungswerte hängen von den Einträgen ab.",
    "No Claude or Codex folders found. You can still enter.": "Keine Claude- oder Codex-Ordner gefunden. Du kannst trotzdem eintreten.",
    "Show me around": "Führ mich herum",
    "Close": "Schließen",
    "Skip intro": "Überspringen",
    " and ": " und ",
    "These three start off. Tick what you want. Saves stay on this device. Team tasks send selected content only after you confirm each job.": "Diese drei Optionen sind zuerst aus. Wähle, was du möchtest. Deine Daten bleiben auf diesem Gerät. Das Team sendet ausgewählte Inhalte erst nach deiner Bestätigung.",
    "Live weather: sends the fixed coordinates of your city to Open-Meteo": "Aktuelles Wetter: sendet feste Koordinaten deiner Stadt an Open-Meteo",
    "Activity and usage: reads Claude, Codex and Muse records on this PC. Team tasks need it": "Aktivität und Nutzung: liest Daten von Claude, Codex und Muse auf diesem PC. Für Teamaufgaben nötig",
    "Approval alerts: reads desktop approval windows, never clicks": "Freigabe-Hinweise: liest Freigabefenster, klickt nie",
    "Approval alerts: build the ApprovalWatch helper first": "Freigabe-Hinweise: zuerst das Hilfsprogramm ApprovalWatch erstellen",
    "City and time zone": "Stadt und Zeitzone",
    "Muse monthly budget £": "Monatsbudget für Muse £",
    "Ask Claude for 1 revision to fix {n} issue(s).": "Claude um 1 Überarbeitung bitten, {n} Problem(e) beheben.",
    "Sends the task, current text, issue list and any source labels or links needed, {n} characters in all. No attachments, no web search, no other members.": "Sendet Aufgabe, aktuellen Text, Problemliste und nötige Quellen oder Links, insgesamt {n} Zeichen. Keine Anhänge, keine Websuche, keine anderen Mitglieder.",
    "This uses your Claude quota, even if the revision is not adopted. It is checked on this PC, the original is kept, and nothing is retried.": "Das verbraucht dein Claude-Kontingent, auch wenn nichts übernommen wird. Geprüft wird auf diesem PC, das Original bleibt, kein neuer Versuch.",
    "Go ahead with this one revision?": "Diese eine Überarbeitung starten?",
    "The result of the last request is unknown. Asking again may be charged twice.": "Das Ergebnis der letzten Anfrage ist unbekannt. Eine neue Anfrage kann doppelt berechnet werden.",
    "busy or low VRAM": "belegt oder zu wenig VRAM",
    "unavailable": "nicht verfügbar",
    "found": "gefunden",
    "missing": "fehlt",
    "Built-in lines": "Fertige Dialoge",
    "Battery": "Akku",
    "Full screen": "Vollbild",
    "Low RAM": "Wenig RAM",
    "Now   ": "Jetzt   ",
    "Welcome to AI Cottage": "Willkommen in AI Cottage",
    "Start with built-in dialogue, no account required. Stories and dialogue are in Chinese.": "Fertige Dialoge laufen sofort, ohne Konto. Geschichten und Dialoge sind auf Chinesisch.",
    "The view, clock and holidays follow your city. Change it any time.": "Aussicht, Uhrzeit und Feiertage richten sich nach deiner Stadt. Du kannst sie jederzeit ändern.",
    "Enter the cottage": "Hütte betreten",
    "Change these later in More → Language · Setup. Local dialogue and the Muse budget are there too.": "Später änderbar unter Mehr → Sprache / Language · Setup. Dort sind auch der lokale Dialog und das Budget für Muse.",
    "Local dialogue · optional": "Lokaler Dialog · optional",
    "Built-in lines always work. For Qwen, place a trusted CUDA build of llama-completion.exe and its DLLs in the runtime folder. Requires NVIDIA CUDA.": "Fertige Dialoge gehen immer. Für Qwen eine vertrauenswürdige CUDA-Version von llama-completion.exe samt DLLs in den Laufzeitordner legen. Benötigt NVIDIA CUDA.",
    "Cancel": "Abbrechen",
    "Settings": "Einstellungen",
    "Save": "Speichern",
    "Local dialogue →": "Lokaler Dialog →",
    "Your city sets the view, time, weather and holidays. It is guessed from this PC's time zone and you can change it any time. My city uses this PC's time and has no weather.": "Die Stadt bestimmt Aussicht, Uhrzeit, Wetter und Feste. Sie wird aus der Zeitzone dieses PCs gewählt und lässt sich jederzeit ändern. Meine Stadt nutzt die Uhr dieses PCs und hat kein Wetter.",
    "Check GPU": "GPU prüfen",
    "Runtime folder": "Laufzeitordner",
    "llama.cpp ↗": "llama.cpp ↗",
    "Download from Hugging Face": "Von Hugging Face laden",
    "Import GGUF": "GGUF importieren",
    "Use local Qwen3 when resources allow": "Lokales Qwen3 nutzen, wenn genug Ressourcen da sind",
    "Back": "Zurück",
    "Save & enter": "Speichern und starten",
    "Cannot open folder": "Ordner lässt sich nicht öffnen",
    "Download {size} GB from Hugging Face?": "{size} GB von Hugging Face laden?",
    "Verified · ": "Geprüft · ",
    "File exists. No changes.": "Datei existiert. Nichts geändert.",
    "Cancelled": "Abgebrochen",
    "Wrong model or failed checksum": "Falsches Modell oder Prüfsumme falsch",
    "Check disk space, file and network": "Speicherplatz, Datei und Netzwerk prüfen",
    "Checking…": "Wird geprüft…",
    "Cannot write settings.": "Einstellungen nicht speicherbar.",
    "The task and the earlier replies it needs will go to these services, {n} requests at most.": "Die Aufgabe und die nötigen früheren Antworten gehen an diese Dienste, höchstens {n} Anfragen.",
    "Literature search · Gemini reports, Muse records.": "Literatursuche · Gemini berichtet, Muse notiert.",
    "Claude may use WebSearch, possibly several requests, with only these public keywords:": "Claude darf WebSearch nutzen, eventuell mit mehreren Anfragen, nur mit diesen öffentlichen Stichwörtern:",
    "{n} source(s) attached, sent by step: {steps}": "{n} Quelle(n) angehängt, je Schritt gesendet: {steps}",
    "{who} {n} chars": "{who} {n} Zeichen",
    "Earlier replies may quote them, so others can see parts. Sources are kept encrypted on this PC with the latest handover.": "Frühere Antworten können daraus zitieren, andere sehen also Teile. Quellen bleiben mit der letzten Übergabe verschlüsselt auf diesem PC.",
    "The last reply hit its length limit. This step allows {limit} tokens, up to about £{cost} of output, plus input.": "Die letzte Antwort erreichte ihre Grenze. Dieser Schritt erlaubt {limit} Token, bis etwa £{cost} für die Ausgabe, plus Eingabe.",
    "at least {n}": "mindestens {n}",
    "at most {n}": "höchstens {n}",
    "characters": "Zeichen",
    "words": "Wörter",
    "You asked for {size}. One step writes about {n}, so only the key parts fit. Split long texts.": "Gewünscht sind {size}. Ein Schritt schreibt etwa {n}, also passt nur das Wichtigste. Lange Texte aufteilen.",
    "Length of the final summary · {size}": "Länge des Fazits · {size}",
    "Length of the final report · {size}": "Länge des Berichts · {size}",
    "Order · {steps}": "Reihenfolge · {steps}",
    "one revision if needed": "eine Änderung bei Bedarf",
    "no extra revision": "keine weitere Änderung",
    "Muse expects to use {model}.": "Muse nutzt voraussichtlich {model}.",
    "Muse expects to use {model}, or Spark if reviewers disagree.": "Muse nutzt voraussichtlich {model}, bei Uneinigkeit Spark.",
    "This month · {sum}": "Dieser Monat · {sum}",
    "Results are written in {language}.": "Das Ergebnis wird in dieser Sprache geschrieben: {language}.",
    "Codex and Claude Code use your plan quota. Meta and Google APIs may charge separately. A request limit is not a cost limit.": "Codex und Claude Code nutzen dein Abo-Kontingent. Die APIs von Meta und Google können extra kosten. Eine Grenze für Anfragen ist keine Kostengrenze.",
    "Continues from \"{step}\". Steps sent without a reply may be charged again.": "Weiter ab „{step}“. Gesendete Schritte ohne Antwort können erneut berechnet werden.",
    "Results go to Books. Only the latest unfinished handover is kept, plus usage for the last 30 tasks.": "Das Ergebnis kommt zu den Büchern. Nur die letzte offene Übergabe und die Nutzung der letzten 30 Aufgaben bleiben.",
    "Closing the Team window stops further steps. Turn on team mode for this task only?": "Wird das Teamfenster geschlossen, stoppen weitere Schritte. Team nur für diese Aufgabe einschalten?",
    "The Codex 5-hour plan quota is used up.\n\nAllow only the remaining Codex requests in this task to use paid credits? {n} at most.\nThe cottage cannot check your balance or the charge. OpenAI decides whether credits apply and what they cost. Nothing is purchased.\n\nChoose No to send nothing. Resuming asks again, and a used-up weekly quota still pauses the task.": "Das 5-Stunden-Kontingent des Codex-Abos ist verbraucht.\n\nNur für die restlichen Codex-Anfragen dieser Aufgabe bezahltes Guthaben erlauben? Höchstens {n}.\nDas Cottage sieht weder Guthaben noch Kosten. OpenAI entscheidet, ob Guthaben gilt und was es kostet. Es wird nichts gekauft.\n\nMit Nein wird nichts gesendet. Beim Fortsetzen wird erneut gefragt, und ein verbrauchtes Wochenkontingent stoppt die Aufgabe weiterhin.",
    "With these settings the task skips Gemini. Ask it for evidence?": "Mit diesen Einstellungen läuft die Aufgabe ohne Gemini. Um Belege bitten?",
    "With these settings the task skips Gemini. Make it required?": "Mit diesen Einstellungen läuft die Aufgabe ohne Gemini. Fest einplanen?",
    "Yes   ·   Consult once, Google API charges may apply\nNo   ·   Keep the current roles\nCancel   ·   Back to editing, nothing is sent": "Ja   ·   Eine Rückfrage, die Google-API kann kosten\nNein   ·   Aktuelle Rollen behalten\nAbbrechen   ·   Zurück zum Text, nichts wird gesendet",
}


class Pack(Base):
    words, acts, rules, phrases = WORDS, ACTS, RULES, PHRASES
    days, tomorrow = {"今天": "heute", "明天": "morgen", "后天": "in 2 Tagen", "昨天": "gestern"}, "morg."
    date = lambda self, month, day: f"{day}. {'Jan. Feb. März Apr. Mai Juni Juli Aug. Sept. Okt. Nov. Dez.'.split()[month - 1]}"
    units = (1e9, " Mrd."), (1e6, " Mio."), (1e3, " Tsd.")
    week = "Mo Di Mi Do Fr Sa So".split()
    marks = "„“"
    comma, font, speech = ", ", "Microsoft YaHei UI", "德文"
