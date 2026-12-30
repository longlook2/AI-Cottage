"""Additional display strings for the avatar, cards and quick switcher."""
import re

LABELS = """每人每天一次|Once per friend daily|各人1日1回|친구마다 하루 한 번|Una vez al día por amigo|Une fois par ami et par jour|Pro Person täglich
好感 +2|+2|+2|+2|+2|+2|+2
礼物盒|Gifts|ギフト箱|선물함|Regalos|Cadeaux|Geschenke
手写卡|Handwritten card|手書きカード|손편지|Tarjeta a mano|Carte manuscrite|Handschriftliche Karte
猫玩具|Cat toy|猫のおもちゃ|고양이 장난감|Juguete|Jouet|Katzenspielzeug
双人合照|Photo together|二人の写真|함께 찍은 사진|Foto juntos|Photo à deux|Foto zu zweit
房间里可以摆一件|Display one in your room|部屋に1つ飾れます|방에 하나만 전시|Uno en tu cuarto|Un objet dans ta chambre|Ein Stück im Zimmer
有一份新礼物|New gift|新しい贈り物|새 선물|Nuevo regalo|Nouveau cadeau|Neues Geschenk
已收藏|Collected|受取済み|수령 완료|Guardado|Rangé|Gesammelt
送压花书签|Give bookmark|しおりを贈る|책갈피 주기|Dar marcapáginas|Offrir un signet|Lesezeichen geben
送迷你拼图|Give puzzle|パズルを贈る|퍼즐 주기|Dar puzle|Offrir un puzzle|Puzzle schenken
送花果茶|Give fruit tea|お茶を贈る|과일차 주기|Dar té de frutas|Offrir du thé|Tee schenken
送星空贴纸|Give stickers|シールを贈る|스티커 주기|Dar pegatinas|Offrir des autocollants|Sticker schenken
正在送礼|Delivering|お届け中|전달 중|Entregando|En chemin|Unterwegs
先回到屋里|Come home|家に戻る|집에 오기|Vuelve a casa|Rentrer|Heimkehren
一起读书|Read together|一緒に読書|함께 읽기|Leer juntos|Lire ensemble|Zusammen lesen
露台看船|Watch boats|船を眺める|배 구경|Ver barcos|Voir les bateaux|Schiffe ansehen
喝杯咖啡|Have coffee|コーヒーを飲む|커피 한 잔|Tomar un café|Prendre un café|Kaffee trinken
一起观星|Stargaze|星を見る|별 보기|Ver estrellas|Voir les étoiles|Sterne ansehen
书房|Study|書斎|서재|Estudio|Bureau|Arbeitszimmer
工作室|Studio|仕事場|작업실|Taller|Atelier|Studio
办公室|Office|オフィス|사무실|Oficina|Bureau|Büro
小房间|Annex|別室|별실|Anexo|Annexe|Anbau
西卧室|West room|西の寝室|서쪽 방|Cuarto oeste|Chambre ouest|Westzimmer
东卧室|East room|東の寝室|동쪽 방|Cuarto este|Chambre est|Ostzimmer
走廊|Hall|廊下|복도|Pasillo|Couloir|Flur
正在走动|Walking|散歩中|산책 중|Paseando|En balade|Spaziert
正在走过去|On my way|移動中|이동 중|En camino|En route|Unterwegs
收到邀请|New invite|招待が届きました|새 초대|Nueva invitación|Invitation reçue|Neue Einladung
正在赴约|Joining|参加中|합류 중|En camino|En route|Unterwegs
已入座|Seated|着席中|앉음|Sentado|Assis|Am Platz
走动中|Walking|散歩中|산책 중|Paseando|En balade|Spaziert
外出中|Out|外出中|외출 중|Fuera|Dehors|Außer Haus
书桌礼物解锁|Unlock at {0}|{0} 点で解放|{0}점에 열림|A los {0} puntos|Dès {0} points|Ab {0} Punkten
收到礼物数|{0} new|未開封 {0}|새 선물 {0}|{0} sin abrir|À ouvrir : {0}|{0} ungeöffnet
回礼来自|From {0}|{0} から|{0}의 선물|De {0}|De {0}|Von {0}
快捷入口|Quick find|クイック検索|빠른 찾기|Accesos|Accès rapide|Schnellwahl
输入搜索|Type to search|入力して検索|입력하여 검색|Buscar|Rechercher|Suchen
没有匹配的入口|No results. Try a shorter search.|見つかりません|결과 없음|Sin resultados|Aucun résultat|Keine Treffer
全部|All|すべて|전체|Todo|Tout|Alle
生活|Home|暮らし|생활|Casa|Maison|Zuhause
学习|Study|学習|학습|Estudio|Études|Lernen
工具|Tools|ツール|도구|Utilidades|Outils|Werkzeuge
去处理 ›|Review ›|確認へ ›|확인 ›|Revisar ›|Voir ›|Prüfen ›
安排活动|Activities|遊び|활동|Actividades|Activités|Aktivitäten
单聊|1:1 chat|二人で話す|1:1 대화|Charlar|En privé|Einzelchat
更多 ›|More ›|その他 ›|더 보기 ›|Más ›|Plus ›|Mehr ›
打开应用|Open|開く|열기|Abrir|Ouvrir|Öffnen
前往应用|Review in|確認先|확인하기|Revisar en|Voir dans|Prüfen in
小屋主人|My avatar|アバター|내 캐릭터|Mi personaje|Mon avatar|Meine Figur
回房写便签、陪猫玩、给伙伴送礼|Your room, cat and gifts|自室・猫・贈り物|내 방, 고양이, 선물|Cuarto, gato y regalos|Chambre, chat et cadeaux|Zimmer, Katze und Geschenke
我的房间|My room|自分の部屋|내 방|Mi cuarto|Ma chambre|Mein Zimmer
陪猫咪玩|Cat time|猫と遊ぶ|고양이|Gato|Le chat|Katze
伙伴礼物|Gifts|贈り物|선물|Regalos|Cadeaux|Geschenke
好感度|Bonds|親密度|친밀도|Afinidad|Liens|Bindung
伙伴邀约|Invites|お誘い|초대|Invitaciones|Invitations|Einladungen
打招呼|Wave|手を振る|인사|Saludar|Saluer|Winken
击掌|High five|ハイタッチ|하이파이브|Chocar|Tape-là|High five
摸猫|Pet cat|猫をなでる|쓰다듬기|Acariciar|Caresser|Streicheln
暂停散步|Pause walk|散歩を中断|산책 중지|Pausar|Pause|Pausieren
自动散步|Auto walk|自動で散歩|자동 산책|Paseo auto.|Balade auto.|Automatisch
手动走动|Manual walk|手動で移動|직접 걷기|Paseo manual|Balade libre|Manuell
出门|Go out|外出|외출|Salir|Sortir|Rausgehen
回家|Come home|帰宅|귀가|Volver|Rentrer|Heimkehren
休息|Resting|休憩|휴식|Descanso|Repos|Ruht
有事|Away|取り込み中|자리 비움|Ausente|Absent|Abwesend
找伙伴|Meet a friend|仲間を探す|친구 찾기|Amigos|Les amis|Freunde
在家走走|Around the cottage|家で過ごす|집에서|En casa|À la maison|Im Haus
返回主人|My avatar|アバターへ|내 캐릭터|Mi personaje|Mon avatar|Meine Figur
回到小屋|Back home|小屋へ戻る|집으로|A casa|Retour|Zurück
坐到书桌前|At the desk|机に座る|책상에 앉기|Escritorio|Au bureau|Am Tisch
窗边看河|Window|窓辺へ|창가|Ventana|Fenêtre|Fenster
关台灯|Lamp off|消灯|조명 끄기|Apagar luz|Éteindre|Licht aus
开台灯|Lamp on|点灯|조명 켜기|Encender|Allumer|Licht an
睡觉|Sleep|寝る|잠자기|Dormir|Dormir|Schlafen
吃饭|Eat|食事|식사|Comer|Manger|Essen
洗澡|Shower|入浴|샤워|Ducha|Douche|Duschen
起床|Wake up|起きる|일어나기|Despertar|Se lever|Aufstehen
结束吃饭|Finish meal|食事終了|식사 종료|Terminar|Fin du repas|Essen beenden
结束洗澡|Finish shower|入浴終了|샤워 종료|Terminar|Finir|Fertig
书桌便签|Desk note|机のメモ|책상 메모|Mi nota|Ma note|Notiz
陪读计时|Focus timer|集中タイマー|집중 타이머|Temporizador|Minuteur|Fokuszeit
摸摸头|Pet|なでる|쓰다듬기|Acariciar|Caresser|Streicheln
逗猫|Play|遊ぶ|놀기|Jugar|Jouer|Spielen
喂零食|Treat|おやつ|간식|Premio|Friandise|Leckerli
跟我走|Follow me|ついてきて|따라와|Sígueme|Suis-moi|Mitkommen
羽毛|Feather|羽根|깃털|Pluma|Plume|Feder
纸鹤|Crane|折り鶴|종이학|Grulla|Grue|Kranich
齿轮球|Gear ball|歯車ボール|톱니 공|Pelota|Balle|Zahnrad
彩带结|Ribbon|リボン|리본|Lazo|Ruban|Schleife
小行星|Asteroid|小惑星|소행성|Asteroide|Astéroïde|Asteroid
拆开|Unwrap|開ける|열기|Abrir|Ouvrir|Auspacken
摆进房间|Display|飾る|진열|Exponer|Exposer|Aufstellen
收起来|Put away|しまう|보관|Guardar|Ranger|Weglegen
待确认|Waiting|確認待ち|승인 대기|En espera|En attente|Wartet
忙碌|Busy|作業中|작업 중|Ocupado|Occupé|Beschäftigt
伙伴正忙|Busy|取り込み中|바쁨|Ocupado|Occupé|Beschäftigt
今天已送|Given today|渡し済み|오늘 완료|Ya enviado|Déjà offert|Schon gegeben
去打招呼|Going to say hi|挨拶に向かう|인사하러 가는 중|Va a saludar|Va saluer|Geht begrüßen
主动打招呼|Greetings|挨拶|인사|Saludos|Salutations|Grüße
主动邀约|Invites|お誘い|초대|Invitaciones|Invitations|Einladungen
一起去|Accept|行く|수락|Aceptar|Accepter|Annehmen
婉拒|Decline|断る|거절|Rechazar|Refuser|Ablehnen
提前结束|End early|終了|종료|Finalizar|Terminer|Beenden
临水露台|River deck|川辺のテラス|강변 테라스|Terraza|Terrasse|Terrasse
客厅|Lounge|居間|거실|Sala|Salon|Wohnzimmer
打招呼中|Waving|挨拶中|인사 중|Saludando|Salue|Winkt
初识|New|初対面|첫 만남|Nuevo|Nouveau|Neu
熟悉|Familiar|顔なじみ|익숙함|Conocido|Connaissance|Bekannt
朋友|Friend|友達|친구|Amigo|Ami|Freund
知己|Close|親友|절친|Íntimo|Proche|Vertraut
在等你|Waiting|待機中|응답 대기|En espera|En attente|Wartet
小屋主人 · 点击互动|My avatar · Interact|アバター · 交流|내 캐릭터 · 상호작용|Mi personaje · Interactuar|Mon avatar · Interagir|Meine Figur · Interagieren
点击前往|Click to open|クリックで開く|클릭하여 열기|Clic para abrir|Cliquer pour ouvrir|Zum Öffnen klicken
伙伴好感度|Friendship|親密度|친밀도|Amistad|Amitié|Freundschaft"""
HELP = """点空地走过去  ·  按住 Shift 点选物件附近|Click to walk · Shift-click near objects
先从客厅起身，就能回自己的房间|Leave the sofa to visit your room
先点回家，就能进自己的房间|Come home to visit your room
单聊只请一位，记录保存在客厅|One guest · Saved in lounge history
可到「布置小屋」添置鱼缸或盆栽|Add plants or a fish tank in Decor
今天已完成|Done today
还没有，点上面的按钮开始|Choose an activity above
仅存本机|Local only
关窗自动保存|Saved on close
最多 80 字|80 characters
点床可以睡觉，点窗户、台灯、书桌或书柜也能互动。|Click the bed, window, lamp, desk or bookcase.
便签已保存|Note saved
存档暂未写入，稍后自动重试。|Save pending. Will retry.
存档暂未写入，会自动重试|Save pending. Will retry.
达到对应好感度后，伙伴会把回礼放进这里。|Reach a friendship milestone to receive a keepsake.
亲近度|Cat bond
慢慢熟悉|Getting to know you
贴心跟班|Your little shadow
一起散步中|Walking together
摸猫、逗猫、喂零食，每天各加 1 分。|Pet, play or feed for 1 point each day.
满 3 分就能叫猫咪跟着你走。|At 3 points the cat can follow you.
猫咪的玩具|Cat toys
与伙伴达到 15 分后去礼物盒拆开|Open a gift at 15 friendship points
自带|Starter
今天已喂|Fed today
点小屋空地，猫咪会跟到你身边。|Click the floor and the cat will follow.
零食每天只能喂一次，按小屋日期更新。|One treat per cottage day.
每位伙伴单独计算|Tracked per friend
满分 100|100 points max
招呼 +1    击掌 +2    聊天 +3    咖啡或拼图 +2    送礼 +2|Wave +1    High five +2    Chat +3    Coffee / puzzle +2    Gift +2
每人每类每天记一次，按小屋日期算。3 分熟悉，15 分朋友，40 分知己。|Once a day per friend and activity. Milestones at 3, 15 and 40.
熟悉后，空闲的伙伴偶尔会走过来打招呼。在自己房间里不会被打扰。|Friends may stop to say hi. Your room stays private.
只在你同意后出发|Join only when you accept
还没有新邀请|No new invites
伙伴空闲时，会在小屋横幅上邀请你。|Free friends can invite you via the banner.
不用马上答复，过两分钟会自动收起。|Invites expire after two minutes.
每次相聚 20 秒，邀请至少间隔半小时。工作和已有约定优先。|Meet for 20 s, at least 30 min apart. Work and plans come first.
关闭「自动聚会」或「主动准备」时也会暂停邀约。|Turn off auto gatherings or initiative to pause invites.
先回到屋里，站起来再陪猫咪玩。|Return home and leave the sofa first.
现在不方便，稍后再来吧。|Busy now. Try again later.
主人正在去找猫咪。|On the way to the cat.
猫咪正忙，稍后就能散步。|The cat is busy. Try again later.
这次只有你们两位。关窗后可回到群聊。|Just you two. Close to return to the group.
一对一|One-to-one
记录留在客厅|Saved in the lounge
安静陪读|Focus time
书桌便签还没存上，请稍后再关闭小屋|Your desk note is unsaved. Please try again.
先从客厅起身吧|Leave the sofa first
离开房间会取消这次活动|Leaving cancels this activity
陪读中，结束后可以继续。|Resume after the focus session."""


def labels(code):
    index = ("zh", "en", "ja", "ko", "es", "fr", "de").index(code)
    mapping = dict(row.split("|") for row in HELP.splitlines())
    for row in LABELS.splitlines():
        fields = row.split("|")
        mapping[fields[0]] = fields[index]
    return mapping


def dynamic(text, words):
    for pattern, template in (
        (r"还差 (\d+) 分", "+{0}"),
        (r"(\d+) 分解锁", words.get("书桌礼物解锁", "Unlock at {0}")),
        (r"(\d+) 份待拆", words.get("收到礼物数", "{0} new")),
        (r"礼物 · (\d+) 待拆", "Gifts · {0}"),
        (r"来自 (.+) 的回礼", words.get("回礼来自", "From {0}")),
        (r"和 (.+) 单聊", "1:1 · {0}"),
        (r"去找 (.+)", "→ {0}"),
        (r"(\d+) 秒内回应", "{0} s"),
        (r"还剩 (\d+) 秒", "{0} s"),
        (r"对话 (\S+)", "Chat · {0}"),
        (r"正在打开 (.+)", "Opening {0}"),
        (r"没能打开 (.+)，请从开始菜单打开", "Open {0} from the Start menu."),
        (r"(.+) 在终端窗口里等你，请切过去处理", "Switch to the terminal for {0}."),
        (r"(.+) 的窗口没能叫到前面，请从任务栏点它", "Select {0} in the taskbar."),
    ):
        if m := re.fullmatch(pattern, text):
            return template.format(m[1])
    if text.startswith("主人 · "):
        return words.get("小屋主人", "小屋主人") + " · " + words.get(text[5:], text[5:])
    if text.endswith(" 在等你"):
        return text[:-4] + " · " + words.get("在等你", "在等你")
    if text in ("正在睡觉", "正在洗澡", "正在吃饭"):
        return words.get(text[2:], text)
