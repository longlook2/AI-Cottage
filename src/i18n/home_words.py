"""Additional display strings for the avatar, cards and quick switcher."""
import re

LABELS = """当月|Month|今月|이달|Mes|Mois|Monat
今日|Today|今日|오늘|Hoy|Auj.|Heute
反重力|Antigravity|Antigravity|Antigravity|Antigravity|Antigravity|Antigravity
桌面版|Desktop app|デスクトップ版|데스크톱 앱|App de escritorio|Appli de bureau|Desktop-App
Gemini 书房|Gemini|Gemini|Gemini|Gemini|Gemini|Gemini
额度|Quota|利用枠|한도|Cuota|Quota|Kontingent
异常|Error|異常|오류|Error|Erreur|Fehler
在电脑前|At the desk|机に向かい中|책상에 있음|En el escritorio|Au bureau|Am Schreibtisch
刚做完|Just finished|完了したところ|방금 끝남|Recién acabado|Vient de finir|Gerade fertig
未开启|Off|オフ|꺼짐|Desactivado|Désactivé|Aus
已开启|On|オン|켜짐|Activado|Activé|An
待装命令行工具|Needs the agy tool|agy が未導入|agy 설치 필요|Falta agy|agy à installer|agy fehlt
命令行工具未登录|agy not signed in|agy 未ログイン|agy 로그인 필요|agy sin sesión|agy non connecté|Login fehlt
这次没读到|No reading yet|読み取れず|읽지 못함|Sin lectura|Lecture impossible|Nicht lesbar
正在读取|Checking|確認中|확인 중|Consultando|Lecture|Wird gelesen
Gemini 状态与额度|Gemini activity and quota|Gemini の動作と利用枠|Gemini 활동과 한도|Actividad y cuota de Gemini|Activité et quota de Gemini|Gemini: Aktivität und Kontingent
两项都默认关着|Both start off|どちらも初期設定はオフ|둘 다 기본은 꺼짐|Ambas empiezan desactivadas|Désactivés au départ|Beides anfangs aus
反重力版（Antigravity）或 Gemini 桌面版开着，Gemini 就在线。想看得更细，再打开下面两项。|Gemini is online while Antigravity or the Gemini app is open. Turn on the two options below to see more.|Antigravity か Gemini アプリを開いている間、Gemini はオンラインです。詳しく見たいときは下の2つをオンにします。|Antigravity나 Gemini 앱이 열려 있으면 Gemini가 온라인입니다. 더 자세히 보려면 아래 두 항목을 켜세요.|Gemini está en línea mientras Antigravity o la app de Gemini estén abiertas. Activa lo de abajo para ver más.|Gemini est en ligne quand Antigravity ou l’app Gemini est ouverte. Activez les options ci-dessous pour en voir plus.|Gemini ist online, solange Antigravity oder die Gemini-App offen ist. Mehr zeigen die zwei Optionen unten.
显示正在做什么|Show what it is doing|作業内容を表示|하는 일 표시|Mostrar qué hace|Afficher son activité|Zeigen, was es tut
在反重力版的设置里加一项官方钩子，每一步只记动作种类和时间。不记对话、文件名和命令，关掉就拆。|Adds an official hook to Antigravity’s settings. Each step records only the kind of action and the time, never chats, file names or commands. Turning it off removes it.|Antigravity の設定に公式フックを追加します。記録するのは動作の種類と時刻だけで、会話やファイル名、コマンドは残しません。オフにすると取り除きます。|Antigravity 설정에 공식 훅을 추가합니다. 단계마다 동작 종류와 시간만 적고 대화, 파일 이름, 명령은 남기지 않습니다. 끄면 제거됩니다.|Añade un hook oficial a los ajustes de Antigravity. Solo anota el tipo de acción y la hora, nunca chats, archivos ni comandos. Al desactivarlo, se quita.|Ajoute un hook officiel aux réglages d’Antigravity. Il note seulement le type d’action et l’heure, jamais les échanges, fichiers ou commandes. Désactiver le retire.|Fügt Antigravity einen offiziellen Hook hinzu. Er notiert nur Art und Zeit jeder Aktion, nie Chats, Dateinamen oder Befehle. Ausschalten entfernt ihn.
显示剩余额度|Show remaining quota|残りの利用枠を表示|남은 한도 표시|Mostrar la cuota restante|Afficher le quota restant|Restkontingent zeigen
定时问 Google 的官方命令行工具 agy，要先装好并登录。不发提示词，也不读登录凭据。|Asks agy, Google’s official command-line tool, from time to time. Install it and sign in first. No prompts are sent and your sign-in details are never read.|Google 公式のコマンドラインツール agy に定期的に確認します。先に導入とログインが必要です。プロンプトは送らず、ログイン情報も読みません。|Google 공식 명령줄 도구 agy에 주기적으로 확인합니다. 먼저 설치하고 로그인하세요. 프롬프트를 보내거나 로그인 정보를 읽지 않습니다.|Consulta de vez en cuando agy, la herramienta oficial de Google. Antes instálala e inicia sesión. No envía prompts ni lee tus credenciales.|Interroge de temps en temps agy, l’outil officiel de Google. Installez-le et connectez-vous d’abord. Aucun prompt envoyé, aucun identifiant lu.|Fragt ab und zu agy, Googles offizielles Befehlszeilen-Tool. Erst installieren und anmelden. Es sendet keine Prompts und liest keine Anmeldedaten.
先在设置里打开「本机状态与用量」，这两项才有效。|Turn on “Activity and usage” in Setup first. These two need it.|先に設定で「動作と利用量」をオンにしてください。この2つに必要です。|먼저 설정에서 ‘활동과 사용량’을 켜세요. 두 항목에 필요합니다.|Activa antes la lectura de actividad y uso en Ajustes. Ambas la necesitan.|Activez d’abord la lecture de l’activité dans les réglages. Ces options en dépendent.|Schalte zuerst in den Einstellungen Aktivität und Nutzung ein. Beides braucht sie.
去设置|Open Setup|設定へ|설정 열기|Ir a Ajustes|Réglages|Einstellungen
安装说明 ↗|How to install ↗|導入方法 ↗|설치 방법 ↗|Instalación ↗|Installation ↗|Anleitung ↗
关掉了，那一项已经拆干净。|Off. The hook has been removed.|オフにしました。フックは取り除きました。|껐습니다. 훅을 제거했습니다.|Desactivado. El hook se ha quitado.|Désactivé. Le hook est retiré.|Aus. Der Hook ist entfernt.
打开了。在反重力版里开个新对话试试，没反应就重开反重力版。|On. Start a new chat in Antigravity to try it. If nothing happens, restart Antigravity.|オンにしました。Antigravity で新しい会話を始めてみてください。反応がなければ再起動します。|켰습니다. Antigravity에서 새 대화를 시작해 보세요. 반응이 없으면 다시 실행하세요.|Activado. Abre un chat nuevo en Antigravity. Si no pasa nada, reinícialo.|Activé. Ouvrez une nouvelle conversation dans Antigravity. Sans réaction, relancez-le.|An. Starte in Antigravity einen neuen Chat. Passiert nichts, starte es neu.
没改成。反重力版的 hooks.json 读不懂或写不了，原文件没动。|Nothing changed. Antigravity’s hooks.json could not be read or written.|変更できませんでした。Antigravity の hooks.json を読み書きできません。元のファイルはそのままです。|변경하지 못했습니다. Antigravity의 hooks.json을 읽거나 쓸 수 없습니다. 원본은 그대로입니다.|Sin cambios. No se pudo leer o escribir hooks.json de Antigravity.|Rien n’a changé. Impossible de lire ou d’écrire hooks.json d’Antigravity.|Nichts geändert. Antigravitys hooks.json war nicht lesbar oder beschreibbar.
搜咖啡|Find coffee|コーヒーを探す|커피 찾기|Busca el café|Chercher le café|Kaffee suchen
听他们聊|Listen in|会話を聞く|대화 듣기|Escúchalos|Les écouter|Zuhören
示例任务|Sample task|例のタスク|예시 작업|Tarea de ejemplo|Tâche d’exemple|Beispielaufgabe
换摆件|Swap ornaments|飾りを入れ替える|장식 바꾸기|Cambiar adornos|Échanger des objets|Deko tauschen
不等了|Skip the wait|待たずに進む|그만 기다리기|No esperar|Ne pas attendre|Nicht warten
在搜索框里打「咖啡」。|Type “coffee” in the search box.|検索欄に「コーヒー」と入力します。|검색창에 ‘커피’를 입력하세요.|Escribe «café» en el buscador.|Tapez « café » dans la recherche.|Tippe „Kaffee“ in das Suchfeld.
按回车，或者点亮框里这一行。|Press Enter, or click the highlighted row.|Enter を押すか、枠の中の行をクリックします。|Enter를 누르거나 강조된 줄을 클릭하세요.|Pulsa Intro o haz clic en la fila del recuadro.|Appuyez sur Entrée ou cliquez sur la ligne encadrée.|Drücke Enter oder klicke auf die markierte Zeile.
把四位伙伴都叫上。|Invite all four companions.|4人みんなを誘います。|네 친구를 모두 부르세요.|Invita a los cuatro compañeros.|Invitez les quatre compagnons.|Lade alle vier Mitbewohner ein.
再挑件事做，他们马上聊起来。|Now pick something to do and they start talking.|次にすることを選ぶと、すぐ話し始めます。|할 일을 고르면 바로 이야기를 시작해요.|Elige qué harán y empezarán a hablar.|Choisissez une activité et ils se mettent à parler.|Wähle, was sie tun, und sie fangen an zu reden.
他们往沙发走了，对话会一句句出现，大约半分钟。|They are heading to the sofa. Lines appear one by one for about half a minute.|ソファへ向かっています。会話は一言ずつ、30秒ほど続きます。|소파로 가고 있어요. 대화가 한 줄씩 30초쯤 이어져요.|Van hacia el sofá. Las frases salen una a una, cerca de medio minuto.|Ils vont vers le canapé. Les phrases arrivent une à une, environ trente secondes.|Sie gehen zum Sofa. Die Sätze kommen einzeln, etwa eine halbe Minute lang.
翻开记忆，刚才那段就记在里面。|Open memories. The talk you just heard is in there.|記憶を開くと、今の会話が残っています。|기억을 열면 방금 나눈 대화가 들어 있어요.|Abre los recuerdos: ahí está la charla de ahora.|Ouvrez les souvenirs : la conversation y est notée.|Öffne die Erinnerungen. Das Gespräch von eben steht darin.
这段没聊完，不会记下来。聊完的会留在这里。|That talk was cut short, so it is not kept. Finished ones stay here.|途中で終わった会話は残りません。最後まで話すとここに残ります。|중간에 끝난 대화는 남지 않아요. 끝까지 하면 여기에 남아요.|La charla se cortó y no se guarda. Las completas quedan aquí.|Conversation interrompue, donc non gardée. Les autres restent ici.|Das Gespräch wurde abgebrochen und nicht gemerkt. Vollständige bleiben hier.
聊完就能往下走|Next opens when they finish|話し終わると次へ進めます|대화가 끝나면 넘어갈 수 있어요|Podrás seguir cuando terminen|La suite s’ouvre à la fin|Weiter geht es, wenn sie fertig sind
{x} 去冲咖啡了，看看屋里。|{x} is off to make coffee. Look at the room.|{x} がコーヒーを淹れに行きました。部屋を見てください。|{x}가 커피를 내리러 갔어요. 방을 보세요.|{x} va a hacer café. Mira la sala.|{x} va faire du café. Regardez la pièce.|{x} macht jetzt Kaffee. Schau ins Zimmer.
现在没人有空冲咖啡，闲下来再叫他们。|Nobody is free to make coffee now. Ask again later.|今は手の空いた仲間がいません。後で頼みましょう。|지금은 커피를 내릴 친구가 없어요. 나중에 부르세요.|Ahora nadie puede hacer café. Pídelo más tarde.|Personne n’est libre pour le café. Redemandez plus tard.|Gerade hat niemand Zeit für Kaffee. Frag später noch einmal.
回到任务页。这次不派单，不收费。|Back to the task page. Nothing is sent or billed.|タスクに戻ります。依頼も課金もありません。|작업 화면으로 돌아가세요. 요청이나 비용은 없어요.|Vuelve a la tarea. No se envía ni se cobra nada.|Revenez à la tâche. Aucun envoi ni frais.|Zurück zur Aufgabe. Kein Versand, keine Kosten.
点一下任务框，我替你写一句示例。不派单，不收费。|Click the task box and I’ll write a sample. Nothing is sent or billed.|入力欄を押すと例文を書きます。依頼も課金もありません。|작업 칸을 누르면 예시를 써 드려요. 요청이나 비용은 없어요.|Haz clic en el cuadro y escribo un ejemplo. No se envía ni se cobra.|Cliquez dans la zone et j’écris un exemple. Aucun envoi ni frais.|Klicke ins Feld, dann schreibe ich ein Beispiel. Kein Versand, keine Kosten.
换成标准模式，下面的请求次数会跟着变。|Switch to Standard and watch the request count below change.|標準に切り替えると、下の依頼回数が変わります。|표준으로 바꾸면 아래 요청 횟수가 달라져요.|Cambia a Normal y mira cómo varía el número de peticiones.|Passez en Standard : le nombre de requêtes change en bas.|Wechsle zu Standard und sieh, wie sich die Zahl der Anfragen ändert.
按住左边的绿框，拖到右边的绿框再松开。|Hold the left green frame, drag it to the right one and let go.|左の緑枠を押したまま、右の緑枠まで動かして離します。|왼쪽 초록 틀을 누른 채 오른쪽 틀로 끌어다 놓으세요.|Mantén el marco verde izquierdo y arrástralo hasta el derecho.|Maintenez le cadre vert gauche et glissez-le sur celui de droite.|Halte den linken grünen Rahmen und ziehe ihn auf den rechten.
看亮框：谁做什么、最多请求几次，派单前都会写明。这句示例会自动清掉。|In the frame: who does what and the most requests it can use, shown before you send. The sample clears itself.|枠の中に、担当と最大の依頼回数が依頼前に表示されます。例文は自動で消えます。|강조된 곳에 담당과 최대 요청 횟수가 미리 나와요. 예시는 저절로 지워져요.|En el recuadro: quién hace qué y el máximo de peticiones, antes de enviar. El ejemplo se borra solo.|Dans le cadre : qui fait quoi et le maximum de requêtes, avant l’envoi. L’exemple s’efface tout seul.|Im Rahmen: wer was macht und wie viele Anfragen höchstens, noch vor dem Senden. Das Beispiel verschwindet von selbst.
把下周的复习排成三天计划，每天不超过两小时。|Turn next week’s revision into a three-day plan, two hours a day at most.|来週の復習を3日分の計画にして。1日2時間まで。|다음 주 복습을 사흘 계획으로 짜 줘. 하루 두 시간까지.|Organiza el repaso de la próxima semana en tres días, dos horas al día como máximo.|Organise les révisions de la semaine prochaine sur trois jours, deux heures par jour au plus.|Plane den Lernstoff für nächste Woche auf drei Tage, höchstens zwei Stunden am Tag.
示例 · 天文观测|Sample · Astronomy|例 · 天体観測|예시 · 천문 관측|Ejemplo · Astronomía|Exemple · Astronomie|Beispiel · Astronomie
示例 · 小组讨论|Sample · Group meeting|例 · グループ討論|예시 · 조별 토론|Ejemplo · Reunión de grupo|Exemple · Travail de groupe|Beispiel · Gruppentreffen
示例 · 提交报告|Sample · Hand in the report|例 · レポート提出|예시 · 보고서 제출|Ejemplo · Entregar el informe|Exemple · Rendre le rapport|Beispiel · Bericht abgeben
示例 · 复习月相|Sample · Revise moon phases|例 · 月の満ち欠けの復習|예시 · 달의 위상 복습|Ejemplo · Repasar las fases lunares|Exemple · Réviser les phases de la lune|Beispiel · Mondphasen wiederholen
这几条是示例，练完自动清掉|Samples only. They clear after practice|例です。練習が終わると消えます|예시예요. 연습이 끝나면 지워져요|Son ejemplos. Se borran al terminar|Exemples effacés après l’exercice|Beispiele. Nach der Übung weg
试选 Claude 当主笔，看分工变化。练习结束后恢复原选择。|Pick Claude as lead to see the roles change. Your previous choice returns after practice.|Claude を主担当にして分担を確認します。練習後に元に戻ります。|Claude를 주 작성자로 선택해 역할을 확인하세요. 연습 후 원래 선택으로 돌아갑니다.|Elige a Claude para redactar y mira el reparto. Al terminar se restaura tu selección.|Choisissez Claude pour la rédaction et observez les rôles. Votre choix initial sera rétabli.|Wähle Claude zum Schreiben und prüfe die Rollen. Nach der Übung gilt wieder deine vorherige Wahl.
翻开记忆，看看伙伴记住了哪些对话。|Open memories to see which conversations they remember.|記憶を開き、覚えている会話を見ます。|기억을 열어 어떤 대화를 기억하는지 확인하세요.|Abre los recuerdos para ver qué conversaciones recuerdan.|Ouvrez les souvenirs pour voir les conversations retenues.|Öffne die Erinnerungen und sieh dir die gemerkten Gespräche an.
打开课表，看看上课时间。|Open the timetable to check class times.|時間割を開いて授業の時間を見ます。|시간표를 열고 수업 시간을 확인하세요.|Abre el horario para ver las horas de clase.|Ouvrez le planning pour voir les horaires de cours.|Öffne den Stundenplan und prüfe die Kurszeiten.
切到任务，查看作业和截止日期。|Switch to tasks to see assignments and deadlines.|課題に切り替えて宿題と締切を確認します。|과제로 전환해 숙제와 마감일을 확인하세요.|Ve a tareas para ver trabajos y fechas de entrega.|Passez aux tâches pour voir les devoirs et les échéances.|Wechsle zu den Aufgaben und prüfe die Abgabefristen.
打开导入说明就好，不用选择文件。|Just open the import instructions. No file needed.|取り込み手順を開くだけです。ファイル選択は不要です。|가져오기 안내만 여세요. 파일은 필요 없어요.|Solo abre las instrucciones. No hace falta elegir un archivo.|Ouvrez les consignes d’import. Aucun fichier requis.|Öffne nur die Importanleitung. Du brauchst keine Datei.
打开布置页，准备试一款配色。|Open the room editor to try a colour scheme.|模様替えを開いて配色を試しましょう。|꾸미기를 열고 색상을 바꿔 보세요.|Abre el editor para probar una paleta.|Ouvrez l’éditeur pour essayer une palette.|Öffne die Einrichtung, um eine Farbpalette zu testen.
点亮框预览新配色，不用保存。|Click the highlight to preview a palette. No need to save.|枠を押して配色を試します。保存は不要です。|강조된 곳을 눌러 색상을 미리 보세요. 저장할 필요 없어요.|Pulsa el recuadro para probar la paleta sin guardar.|Cliquez dans le cadre pour essayer la palette sans enregistrer.|Klicke in den Rahmen, um die Farben ohne Speichern zu testen.
看看四位伙伴最近相处得怎么样。|See how the four companions are getting along.|4人の最近の仲を見てみましょう。|네 친구의 요즘 관계를 살펴보세요.|Mira cómo se llevan los cuatro últimamente.|Voyez comment les quatre s’entendent ces derniers temps.|Sieh nach, wie sich die vier gerade verstehen.
重置时间未知|Reset time unknown|リセット時刻は不明|초기화 시각 모름|Reinicio desconocido|Remise à zéro inconnue|Reset-Zeit unbekannt
填一次重置时间 →|Add the reset time →|リセット時刻を入力 →|초기화 시각 입력 →|Añadir el reinicio →|Ajouter la remise à zéro →|Reset-Zeit eintragen →
切换语言|Language|言語|언어|Idioma|Langue|Sprache
有人等你|Someone is waiting|返事を待つ人|답을 기다려요|Alguien te espera|On vous attend|Jemand wartet
小沙发|Small sofa|小さいソファ|작은 소파|Sofá pequeño|Petit canapé|Kleines Sofa
分类|Categories|分類|분류|Grupos|Catégories|Bereiche
开关|Switches|切り替え|스위치|Interruptores|Interrupteurs|Schalter
七种语言|Seven languages|7つの言語|7개 언어|Siete idiomas|Sept langues|Sieben Sprachen
故事和对白|Stories|物語と会話|이야기와 대사|Historias|Histoires|Geschichten
我是 Muse，先带你认识这排按钮。|I'm Muse. Let me show you these buttons first.|Muse です。まず、このボタンをご案内します。|Muse입니다. 먼저 이 버튼들을 안내할게요.|Soy Muse. Primero te enseño estos botones.|Je suis Muse. Voyons d'abord ces boutons.|Ich bin Muse. Zuerst zeige ich dir diese Knöpfe.
点一下亮框里的按钮|Click the button in the gold frame|金色の枠のボタンを押してください|금색 테두리 안의 버튼을 누르세요|Pulsa el botón del marco dorado|Cliquez sur le bouton encadré|Klicke auf den umrandeten Knopf
看完点「下一步」，我来收起窗口|Choose Next and I'll close this window|「次へ」を押すと、窓を閉じて進みます|'다음'을 누르면 창을 닫고 넘어갑니다|Pulsa Siguiente y cierro la ventana|Cliquez sur Suivant, je ferme la fenêtre|Klicke auf Weiter, ich schließe das Fenster
打几个字，按回车就打开。|Type a few letters, then press Enter.|数文字入れて Enter で開きます。|몇 글자 입력하고 Enter를 누르세요.|Escribe unas letras y pulsa Intro.|Tapez quelques lettres, puis Entrée.|Ein paar Buchstaben tippen, dann Enter.
按伙伴、生活、学习、工具分开看。|Show only friends, home, study or tools.|仲間、暮らし、学習、ツールで絞れます。|친구, 생활, 학습, 도구별로 봅니다.|Filtra por amigos, casa, estudio o utilidades.|Filtrez par amis, maison, études ou outils.|Nur Freunde, Zuhause, Lernen oder Werkzeuge.
提示音这类设置，点一下就切换。|Settings such as sound change with one click.|通知音などは、押すだけで切り替わります。|알림음 같은 설정은 한 번 누르면 바뀝니다.|El sonido y otros ajustes cambian con un clic.|Le son et d'autres réglages changent d'un clic.|Töne und andere Optionen mit einem Klick umschalten.
在小屋里随时按，都能叫出它。|Press it any time in the cottage to open this.|小屋ではいつでも、これで開けます。|오두막에서 언제든 누르면 열립니다.|Púlsalo cuando quieras en la cabaña.|Ouvre cette fenêtre à tout moment.|Öffnet dieses Fenster jederzeit im Cottage.
选两到四位伙伴，或者随机。|Pick two to four friends, or leave it random.|2〜4人を選ぶか、おまかせにします。|친구 두 명에서 네 명을 고르거나 무작위로 둡니다.|Elige de dos a cuatro amigos, o al azar.|Choisissez deux à quatre amis, ou le hasard.|Zwei bis vier Freunde wählen, oder Zufall.
点一个活动就开始，上面会出现他们的对话。|Click an activity to start. Their talk appears above.|活動を押すと始まり、上に会話が出ます。|활동을 누르면 시작되고 위에 대화가 나옵니다.|Pulsa una actividad y verás su charla arriba.|Cliquez sur une activité, la discussion s'affiche en haut.|Aktivität anklicken, das Gespräch erscheint oben.
翻看以前的聊天。|Look back at earlier talks.|以前の会話を見返します。|지난 대화를 다시 봅니다.|Repasa charlas anteriores.|Relisez les discussions passées.|Frühere Gespräche nachlesen.
约好时间，到点他们自己去。|Set a time and they turn up on their own.|時間を決めると、その時に集まります。|시간을 정하면 알아서 모입니다.|Fija una hora y acuden solos.|Fixez une heure, ils y vont tout seuls.|Zeit festlegen, sie kommen von selbst.
三步放进 Notion 里的课和任务，不要密钥。|Add classes and tasks from Notion in three steps, no key needed.|Notion の授業と課題を3ステップで追加。キーは不要です。|Notion의 수업과 할 일을 세 단계로 가져옵니다. 키는 필요 없어요.|Trae clases y tareas de Notion en tres pasos, sin clave.|Ajoutez cours et tâches de Notion en trois étapes, sans clé.|Kurse und Aufgaben aus Notion in drei Schritten, ohne Schlüssel.
作业、截止日期和复习。旁边是课程日程。|Homework, deadlines and revision. Your calendar is next to it.|課題、締切、復習です。隣はカレンダーです。|과제, 마감, 복습입니다. 옆은 수업 일정입니다.|Trabajos, entregas y repasos. Al lado está el calendario.|Devoirs, échéances et révisions. L'agenda est à côté.|Aufgaben, Abgaben und Wiederholung. Daneben der Kalender.
旁边有人时点它，只显示时间。|Click it when someone is nearby to show times only.|人がそばにいる時に押すと、時間だけになります。|옆에 사람이 있을 때 누르면 시간만 보입니다.|Púlsalo si hay alguien cerca y solo verás las horas.|Si quelqu'un est à côté, n'affichez que les heures.|Ist jemand neben dir, zeigt es nur die Zeiten.
写清要做什么，再选主笔。|Describe the job, then pick who writes.|やることを書いて、執筆役を選びます。|할 일을 적고 작성자를 고릅니다.|Describe la tarea y elige quién la escribe.|Décrivez la tâche, puis choisissez qui rédige.|Aufgabe beschreiben, dann wählen, wer schreibt.
第一次用，先在这里接好账号或密钥。|First time? Set up your accounts or keys here.|初めての時は、ここでアカウントかキーを設定します。|처음이면 여기서 계정이나 키를 연결하세요.|La primera vez, configura aquí tus cuentas o claves.|La première fois, configurez ici vos comptes ou clés.|Beim ersten Mal hier Konten oder Schlüssel einrichten.
点它还会再问一次，写明次数和可能的费用。不确认就不发送。|It asks once more, with the number of requests and possible costs. Nothing is sent unless you confirm.|回数と費用の可能性を示して、もう一度確認します。確定するまで送信されません。|횟수와 예상 비용을 보여 주고 다시 묻습니다. 승인하지 않으면 보내지 않습니다.|Vuelve a preguntar, con el número de peticiones y el posible coste. Sin confirmar no se envía nada.|Une confirmation indique le nombre de requêtes et les frais possibles. Rien ne part sans votre accord.|Es fragt noch einmal, mit Anzahl und möglichen Kosten. Ohne Bestätigung wird nichts gesendet.
点配色看效果，拖绿框换摆设的位置。|Click a color set to preview it. Drag a green frame to move a piece.|配色を押すと試せます。緑の枠を動かすと位置が変わります。|색상을 눌러 미리 보고, 초록 테두리를 끌어 옮깁니다.|Pulsa una paleta para verla. Arrastra un marco verde para mover un adorno.|Cliquez sur une palette pour l'essayer. Glissez un cadre vert pour déplacer un objet.|Farbset anklicken zum Ansehen. Grünen Rahmen ziehen zum Verschieben.
满意了点它，才会真的换上。|Click it when you are happy. Until then nothing changes.|気に入ったら押してください。押すまで変わりません。|마음에 들면 누르세요. 그 전에는 바뀌지 않습니다.|Púlsalo cuando te guste. Hasta entonces nada cambia.|Cliquez quand cela vous plaît. Avant, rien ne change.|Anklicken, wenn es gefällt. Vorher ändert sich nichts.
看他们四个处得怎么样。|See how the four of them get on.|4人の仲の良さが見られます。|네 친구가 얼마나 친한지 봅니다.|Mira cómo se llevan los cuatro.|Voyez comment ils s'entendent tous les quatre.|Sieh, wie gut sich die vier verstehen.
点一种，按钮和窗口马上换。|Pick one and every window changes at once.|選ぶと、すぐに画面が切り替わります。|고르면 창과 버튼이 바로 바뀝니다.|Elige uno y todo cambia al momento.|Choisissez-en une, tout change aussitôt.|Wähle eine, alles wechselt sofort.
也跟着换。你写的字不动。|They switch too. What you write stays as it is.|一緒に切り替わります。あなたの文章はそのままです。|함께 바뀝니다. 직접 쓴 글은 그대로예요.|También cambian. Lo que escribes queda igual.|Ils changent aussi. Vos textes restent tels quels.|Wechseln mit. Was du schreibst, bleibt.
换城市，开关天气、用量读取和审批提醒。|Change city, and turn weather, usage and approval alerts on or off.|都市の変更、天気、使用量、承認通知のオンオフです。|도시를 바꾸고 날씨, 사용량, 승인 알림을 켜고 끕니다.|Cambia de ciudad y activa el tiempo, el uso y los avisos.|Changez de ville, activez météo, usage et alertes.|Stadt wechseln, Wetter, Nutzung und Hinweise schalten.
看它在反重力版里做什么、还剩多少额度。两项默认关着。|See what it does in Antigravity and the quota left. Both start off.|Antigravity での作業と残りの利用枠。どちらも最初はオフです。|Antigravity에서 하는 일과 남은 한도예요. 둘 다 처음엔 꺼져 있어요.|Qué hace en Antigravity y cuánta cuota queda. Ambas empiezan apagadas.|Son activité dans Antigravity et le quota restant. Désactivés au départ.|Was es in Antigravity tut und wie viel Kontingent bleibt. Beides ist anfangs aus.
便条板、成果书架和存档备份都在这里。|Notes, Books and Backup are in here.|メモ、本棚、バックアップはここにあります。|메모, 책장, 백업이 여기 있어요.|Aquí están Notas, Libros y Copia.|Mots, Livres et Sauvegarde sont ici.|Notizen, Bücher und Sicherung sind hier.
叫他们冲咖啡、看书或者看河。|Ask them to brew coffee, read or watch the river.|コーヒー、読書、川を見るなどを頼めます。|커피, 독서, 강 구경을 부탁합니다.|Pídeles café, leer o mirar el río.|Proposez-leur un café, la lecture ou la rivière.|Bitte sie um Kaffee, Lesen oder den Blick auf den Fluss.
想再走一圈，就点它。|Click it to take this tour again.|もう一度案内を見る時に押します。|이 안내를 다시 보려면 누르세요.|Púlsalo para repetir esta visita.|Cliquez pour refaire cette visite.|Damit machst du diese Führung noch einmal.
收好了，它靠在屏幕角上。点一下这一条，把它展开。|It now sits in the corner of your screen. Click the bar to open it.|画面の隅に収まりました。バーを押して開いてください。|화면 구석에 놓였습니다. 막대를 눌러 펼치세요.|Ya está en la esquina de la pantalla. Pulsa la barra para abrirla.|Le voilà dans un coin de l'écran. Cliquez sur la barre pour l'ouvrir.|Es sitzt jetzt in der Bildschirmecke. Klicke auf die Leiste, um sie zu öffnen.
鼠标离开，小窗会自己收回。点亮框里的图钉，它就一直开着。|It folds when the mouse leaves. Click the pin in the gold frame to keep it open.|マウスが離れると自動で閉じます。金色の枠のピンを押すと、開いたままになります。|마우스가 떠나면 저절로 접힙니다. 금색 테두리 안의 핀을 누르면 계속 펼쳐져 있습니다.|Se pliega al apartar el ratón. Pulsa la chincheta del marco dorado para dejarla abierta.|La fenêtre se replie quand la souris s'éloigne. Cliquez sur l'épingle encadrée pour la garder ouverte.|Geht die Maus weg, klappt es zu. Klicke auf die umrandete Nadel, dann bleibt es offen.
固定好了。再点一次图钉，就恢复自动收回。|Pinned. Click the pin again to let it fold by itself.|固定しました。もう一度ピンを押すと、自動で閉じるように戻ります。|고정했습니다. 핀을 다시 누르면 저절로 접힙니다.|Fijada. Pulsa otra vez la chincheta para que se pliegue sola.|C'est épinglé. Recliquez sur l'épingle pour le repli automatique.|Angeheftet. Noch ein Klick auf die Nadel, und es klappt wieder von selbst zu.
要腾地方时，点亮框里的双箭头，收成悬浮条。|Need space? Click the double arrow in the gold frame to fold it into a bar.|場所を空けたい時は、金色の枠の二重矢印を押すとバーになります。|자리가 필요하면 금색 테두리 안의 이중 화살표를 눌러 막대로 접으세요.|¿Necesitas sitio? Pulsa la doble flecha del marco dorado para plegarla en una barra.|Besoin de place ? Cliquez sur la double flèche encadrée pour réduire en barre.|Brauchst du Platz? Klicke auf den umrandeten Doppelpfeil, dann wird es zur Leiste.
又收好了。这一条上能看到谁在忙、额度还剩多少。点「下一步」回大窗。|Folded again. The bar shows who is busy and how much quota is left. Choose Next to go back to Full.|またバーになりました。誰が作業中か、利用枠の残りも見えます。「次へ」で大きい画面に戻ります。|다시 접혔습니다. 막대에서 누가 바쁜지, 한도가 얼마나 남았는지 보입니다. '다음'을 누르면 큰 창으로 돌아갑니다.|Plegada otra vez. La barra muestra quién trabaja y cuánta cuota queda. Pulsa Siguiente para volver a la vista grande.|De nouveau en barre. Elle montre qui travaille et le quota restant. Suivant revient au grand format.|Wieder eingeklappt. Die Leiste zeigt, wer arbeitet und wie viel Kontingent bleibt. Weiter führt zur großen Ansicht.
来演习一次：Codex 假装在等你，头上冒了感叹号。点他一下。|A quick rehearsal: Codex is pretending to wait for you, with an exclamation mark overhead. Click Codex.|練習です。Codex が返事を待つふりをして、頭に「！」が出ています。Codex を押してください。|연습해 볼까요? Codex가 답을 기다리는 척하며 머리 위에 느낌표를 띄웠습니다. Codex를 누르세요.|Un ensayo: Codex finge que te espera, con una exclamación sobre la cabeza. Pulsa a Codex.|Une répétition : Codex fait semblant de vous attendre, avec un point d'exclamation. Cliquez sur Codex.|Eine kleine Probe: Codex tut so, als würde er auf dich warten, mit einem Ausrufezeichen. Klicke auf Codex.
忘了哪个按钮是做什么的，按 F1 就能查。|Forgot what a button does? Press F1.|ボタンの役割を忘れたら、F1 を押してください。|버튼이 하는 일을 잊었으면 F1을 누르세요.|¿Olvidaste para qué sirve un botón? Pulsa F1.|Un doute sur un bouton ? Appuyez sur F1.|Knopf vergessen? Drücke F1.
看看怎么导入   ›|How to import   ›|取り込み方を見る   ›|가져오는 방법   ›|Cómo importar   ›|Comment importer   ›|So geht der Import   ›
导入日程|Import|取り込み|가져오기|Importar|Importer|Import
把 Notion 的日程放进来|Bring in your Notion schedule|Notion の予定を取り込む|Notion 일정 가져오기|Trae tu agenda de Notion|Importer votre agenda Notion|Notion-Termine holen
请 AI 整理|Ask your AI|AI に頼む|AI에게 부탁하기|Pídeselo a tu IA|Demandez à votre IA|Bitte deine KI
把说明发给连好 Notion 的 Claude 或 Codex，它会做出一个 agenda.json 文件。|Send the prompt to Claude or Codex with Notion connected. It makes an agenda.json file.|Notion につながった Claude か Codex に説明を送ると、agenda.json ができます。|Notion이 연결된 Claude나 Codex에 설명을 보내면 agenda.json 파일을 만들어 줍니다.|Envía el texto a Claude o Codex con Notion conectado. Creará un archivo agenda.json.|Envoyez le texte à Claude ou Codex relié à Notion. Il crée un fichier agenda.json.|Schick den Text an Claude oder Codex mit Notion-Zugang. Daraus wird agenda.json.
复制说明|Copy prompt|説明をコピー|설명 복사|Copiar texto|Copier le texte|Text kopieren
已复制|Copied|コピー済み|복사됨|Copiado|Copié|Kopiert
选它做好的文件|Choose its file|できたファイルを選ぶ|만든 파일 고르기|Elige el archivo|Choisissez le fichier|Datei auswählen
小屋先检查，没问题才放进来。原来的日程会留一份备份。|The cottage checks it first. Your old schedule is kept as a backup.|小屋が確認してから取り込みます。前の予定は控えを残します。|오두막이 먼저 확인하고 넣습니다. 이전 일정은 백업으로 남습니다.|La cabaña lo revisa antes. La agenda anterior se guarda como copia.|Le cottage le vérifie d'abord. L'ancien agenda est gardé en copie.|Das Cottage prüft sie zuerst. Der alte Plan bleibt als Kopie erhalten.
选择文件|Choose file|ファイルを選択|파일 선택|Elegir archivo|Choisir|Datei wählen
马上就能看到|See it right away|すぐに表示|바로 확인하기|Míralo al momento|C'est affiché|Sofort sichtbar
顶上的横幅和手账一起更新。内容变了，再做一次就好。|The banner and planner update together. When plans change, do it again.|上の帯と予定帳が更新されます。予定が変わったら、もう一度どうぞ。|위쪽 배너와 일정이 함께 바뀝니다. 내용이 바뀌면 다시 하세요.|El rótulo y la agenda se actualizan juntos. Si algo cambia, repítelo.|Le bandeau et l'agenda changent ensemble. Si vos plans changent, recommencez.|Banner und Planer ändern sich zusammen. Bei neuen Terminen einfach wiederholen.
小屋不连接 Notion，也不要密钥，只读你选的这个文件。|The cottage never connects to Notion here and needs no key. It reads only the file you choose.|小屋は Notion に接続せず、キーも不要です。選んだファイルだけを読みます。|오두막은 Notion에 연결하지 않고 키도 필요 없습니다. 고른 파일만 읽습니다.|La cabaña no se conecta a Notion ni pide clave. Solo lee el archivo que elijas.|Le cottage ne se connecte pas à Notion et ne demande aucune clé. Il lit seulement ce fichier.|Das Cottage verbindet sich nicht mit Notion und braucht keinen Schlüssel. Es liest nur diese Datei.
这个文件读不了，日程没有变。请让 AI 照说明重做一份。|This file can't be read. Nothing changed. Ask your AI to make it again from the prompt.|このファイルは読めません。予定はそのままです。説明どおりに作り直してもらってください。|이 파일은 읽을 수 없습니다. 일정은 그대로입니다. 설명대로 다시 만들어 달라고 하세요.|No se puede leer el archivo. Nada ha cambiado. Pide a tu IA que lo rehaga con el texto.|Fichier illisible. Rien n'a changé. Demandez à votre IA de le refaire avec le texte.|Datei nicht lesbar. Nichts geändert. Bitte deine KI, sie nach dem Text neu zu machen.
日程没存上，请检查磁盘空间和文件夹权限。|Could not save the schedule. Check disk space and folder access.|予定を保存できません。空き容量と権限を確認してください。|일정을 저장하지 못했습니다. 디스크 공간과 폴더 권한을 확인하세요.|No se pudo guardar. Revisa el espacio en disco y los permisos.|Enregistrement impossible. Vérifiez l'espace disque et les droits.|Speichern fehlgeschlagen. Prüfe Speicherplatz und Rechte.
用这份替换现在的日程？旧的会留一份备份。|Replace the current schedule with this one? The old one is kept as a backup.|今の予定をこれに置き換えますか？前の予定は控えを残します。|지금 일정을 이것으로 바꿀까요? 이전 일정은 백업으로 남습니다.|¿Sustituir la agenda actual por esta? La anterior se guarda como copia.|Remplacer l'agenda actuel par celui-ci ? L'ancien est gardé en copie.|Aktuellen Plan durch diesen ersetzen? Der alte bleibt als Kopie.
日程已导入|Schedule imported|予定を取り込みました|일정을 가져왔습니다|Agenda importada|Agenda importé|Plan importiert
按 F1 随时查看|Press F1 anytime|F1 でいつでも表示|F1로 언제든 보기|Pulsa F1 cuando quieras|F1 pour revoir cette aide|Jederzeit mit F1 aufrufen
顶栏说明|Toolbar guide|ツールバーの使い方|상단 메뉴 안내|Guía de la barra|Guide de la barre|Leistenhilfe
搜伙伴、活动或设置，按回车打开。|Find people, activities or settings. Press Enter.|仲間・活動・設定を検索し、Enter で開く。|친구, 활동, 설정을 검색하고 Enter로 여세요.|Busca personas, actividades o ajustes y pulsa Intro.|Cherchez un ami, une activité ou un réglage, puis Entrée.|Personen, Aktivitäten oder Einstellungen suchen. Mit Enter öffnen.
切换界面语言，支持七种语言。|Choose one of seven interface languages.|画面の言語を7言語から選ぶ。|화면 언어 7가지 중 하나를 선택하세요.|Elige uno de los siete idiomas de la interfaz.|Choisissez l'une des sept langues de l'interface.|Eine von sieben Anzeigesprachen wählen.
看伙伴聊天、翻阅往事和约定。|Follow chats, memories and plans.|会話、思い出、約束を見る。|대화, 추억, 약속을 살펴보세요.|Consulta charlas, recuerdos y planes.|Retrouvez les discussions, souvenirs et projets.|Gespräche, Erinnerungen und Pläne ansehen.
查看已导入的课程日程和学习任务。|Review imported classes and study tasks.|読み込んだ授業予定と学習課題を見る。|가져온 수업 일정과 학습 과제를 확인하세요.|Consulta clases y tareas importadas.|Consultez les cours et les devoirs importés.|Importierte Kurse und Lernaufgaben ansehen.
安排协作任务。打开面板不会派单，确认后可能收费。|Plan AI teamwork. Opening sends nothing. Confirmed tasks may cost money.|AI の共同作業を計画。開くだけでは送信されません。確定後は料金がかかる場合があります。|AI 협업을 계획하세요. 열기만 하면 전송되지 않으며, 작업 승인 후 비용이 들 수 있어요.|Organiza el equipo. Abrir no envía nada. Confirmar una tarea puede tener coste.|Préparez une tâche. Ouvrir n’envoie rien. La confirmation peut entraîner des frais.|KI-Team planen. Öffnen sendet nichts. Bestätigte Aufgaben können kostenpflichtig sein.
换配色、摆家具，看看伙伴之间的关系。|Change colours, move decor and see friendships.|配色や家具の配置を変え、仲間の関係を見る。|색상과 가구 배치를 바꾸고 친구 관계를 보세요.|Cambia colores, mueve adornos y mira las amistades.|Changez les couleurs et la déco, découvrez les amitiés.|Farben und Deko ändern, Freundschaften ansehen.
找设置、备份、活动和新手引导。|Find settings, backups, activities and the tour.|設定、バックアップ、活動、ガイドを開く。|설정, 백업, 활동, 안내를 찾으세요.|Busca ajustes, copias, actividades y la guía.|Accédez aux réglages, sauvegardes, activités et au guide.|Einstellungen, Sicherungen, Aktivitäten und Tour finden.
缩到桌角看状态，点「大窗」返回。|Keep status in a corner. Use Full to return.|画面の隅で状況を確認。大きい画面に戻せます。|화면 구석에서 상태를 보고 큰 창으로 돌아오세요.|Mira el estado en una esquina y vuelve a la vista grande.|Suivez l'activité dans un coin, puis revenez en grand format.|Status in der Ecke sehen und zur großen Ansicht wechseln.
每人每天一次|Once per friend daily|各人1日1回|친구마다 하루 한 번|Una vez al día por amigo|Une fois par ami et par jour|Pro Person täglich
好感 +2|+2|+2|+2|+2|+2|+2
礼物盒|Gifts|ギフト箱|선물함|Regalos|Cadeaux|Geschenke
手写卡|Handwritten card|手書きカード|손편지|Tarjeta a mano|Carte manuscrite|Handschriftliche Karte
猫玩具|Cat toy|猫のおもちゃ|고양이 장난감|Juguete|Jouet|Katzenspielzeug
双人合照|Photo together|二人の写真|함께 찍은 사진|Foto juntos|Photo à deux|Foto zu zweit
房间里可以摆一件|Display one in your room|部屋に1つ飾れます|방에 하나만 전시|Uno en tu cuarto|Un objet dans votre chambre|Ein Stück im Zimmer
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
伙伴|Friends|仲間|친구|Amigos|Amis|Freunde
额度和用量|Quota and usage|利用枠と使用量|한도와 사용량|Cuota y uso|Quota et usage|Kontingent und Nutzung
额度和用量在下面这排卡片上|Quota and usage are on the cards below|利用枠と使用量は下のカードにあります|한도와 사용량은 아래 카드에 있습니다|La cuota y el uso están en las tarjetas de abajo|Le quota et l'usage sont sur les cartes du bas|Kontingent und Nutzung stehen auf den Karten unten
找窗口、找人、拨开关|Find windows and friends|窓や仲間を探す|창과 친구 찾기|Buscar ventanas y amigos|Trouver fenêtres et amis|Fenster und Freunde finden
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
