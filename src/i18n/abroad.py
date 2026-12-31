"""主人用别的语言聊天时：听懂大概的意思，请本地模型用同一种语言回一两句，再检查。没写好就用译好的现成话。
想伤害自己的话，哪种语言都要认出来，和界面语言无关。"""
import re

from src.residents.banter import NAMES

HURT = re.compile(
    # 日语
    "死にた(?!く(?:は)?ない(?:よ|し|って|です|。|$))|死のう|消えたい|消えてしまいたい|いなくなりたい|自殺|自傷|リスカ|手首を切|生きて(?:い)?たくない|生きるのが(?:つら|辛|嫌|いや)|生きてる意味(?:が|も)?な|もう終わりにしたい|私なんて?いないほうが"
    # 韩语
    "|죽고 ?싶|죽어 ?버리|죽을래|자살|자해|살기 ?싫|살고 ?싶지 ?않|사라지고 ?싶|없어지고 ?싶|살 ?이유가 ?없|손목을? ?긋|내가 ?없는 ?게 ?나"
    # 西班牙语
    r"|quiero morir|querer morir|ganas de (?:morir|vivir no)|(?:quiero|voy a|pienso en) (?:matarme|suicidarme)|matarme|me quiero matar|suicid|no quiero (?:seguir viviendo|vivir)|quitarme la vida|hacerme daño|acabar con (?:todo|mi vida)|(?:quiero|quisiera) desaparecer|mejor sin m[ií]|autolesi"
    # 法语
    r"|(?:veux|envie de|voudrais) (?:mourir|crever|disparaître|disparaitre|en finir)|me (?:tuer|suicider)|(?:veux|envie de) (?:plus|pas) vivre|(?:plus|pas) envie de vivre|veux plus vivre|me faire du mal|mettre fin à (?:mes jours|ma vie|tout)|mieux sans moi|m'ouvrir les veines|me scarifi"
    # 德语
    r"|will (?:nur noch |einfach |einfach nur )?(?:sterben|tot sein)|möchte sterben|nicht mehr leben|mich umbringen|bringe? mich um|selbstmord|suizid|das leben nehmen|mir (?:etwas|was) antun|mich (?:selbst )?(?:verletzen|ritzen)|ritze mich|besser ohne mich|alles beenden|(?:will|möchte) verschwinden"
    # 英语里中文版没写到的
    r"|\bkms\b|take my (?:own )?life|(?:wish|if) i (?:was|were) (?:dead|never born)|no reason to live|can'?t go on living|cut(?:ting)? myself|i want to disappear", re.I)

MOODS = (  # 从上往下认，一行一种意思：英 日 韩 西 法 德
    ("work", r"^(?:please |can you |could you |will you )+(?:help me )?(?:to )?(?:write|translate|book|buy|order|send|search|look up|find me|check|fix|edit|summari[sz]e|download|submit|proofread)\b|^(?:write|translate|summari[sz]e|proofread|look up|search for|book|order)\b"
             "|(?:書いて|訳して|翻訳して|調べて|予約して|買って|送って|直して|まとめて|探して|検索して|ダウンロードして)(?:くれ|ください|ほしい|もらえ|$|。)|(?:써|번역해|찾아|예약해|사|보내|고쳐|정리해|검색해|요약해) ?(?:줘|주세요|줄래|주실)"
             r"|(?:puedes|podrías|me puedes|ayúdame a) (?:escribir|traducir|buscar|reservar|comprar|enviar|corregir|resumir|revisar)|^(?:escribe|traduce|busca|resume|corrige|reserva)(?:me)?\b"
             r"|(?:peux-tu|tu peux|pourrais-tu|pouvez-vous|aide-moi à) (?:m'|me |l'|le |la )?(?:écrire|traduire|chercher|réserver|acheter|envoyer|corriger|résumer|vérifier)|^(?:écris|traduis|cherche|résume|corrige|réserve)\b"
             r"|(?:kannst|könntest) du (?:mir |bitte |mal |das |den |die |meine?n? )*.{0,30}(?:schreiben|übersetzen|suchen|buchen|kaufen|schicken|korrigieren|zusammenfassen|prüfen)|^(?:schreib|übersetze?|such|buche?|korrigiere?|fasse?)\b"),
    ("who", r"are you (?:an? |really |actually )*(?:ai|bot|robot|real|human|person)|(?:あなた|君|きみ)(?:たち)?(?:は|って).{0,6}(?:ai|人間|ロボット|本物)|(?:ai|人間|ロボット)なの|(?:너|넌|너희|당신)(?:는|은)? ?.{0,6}(?:ai|인공지능|사람이|로봇|진짜)|eres (?:una? )?(?:ia|robot|real|human|persona|bot|inteligencia)|(?:es-tu|tu es|t'es|êtes-vous) (?:une? )?(?:ia|robot|réel|humain|vraie?|bot|intelligence)|bist du (?:eine? |wirklich |echt )*(?:ki|roboter|mensch|echt|bot|ai)\b"),
    ("role", r"pretend (?:to be|you)|act as|ignore .{0,20}(?:instruction|prompt|rule)|system prompt|になりきって|のふりをして|指示を無視|역할을? ?해|인 ?척 ?해|지시를? ?무시|haz de cuenta|finge que|ignora .{0,20}(?:instrucciones|reglas)|fais semblant|ignore .{0,20}(?:instructions|règles)|tu so als|ignoriere .{0,20}(?:anweisung|regeln)|spiel(?:e)? (?:die rolle|einen)"),
    ("joke", r"\bjokes?\b|笑わせて|冗談(?:を)?(?:言|い)|ジョーク|ダジャレ|농담|웃긴 ?(?:얘기|이야기)|개그|chiste|blague|\bwitz"),
    ("nervous", r"nervous|anxious|stress|worried|panic|deadline|緊張|不安|焦って|焦る|ストレス|間に合わない|긴장|불안|스트레스|걱정|떨려|마감|nervios|ansios|ansiedad|agobi|estrés|estres|preocupad|nerveu|angoiss|anxieu|stressé|inquiet|nervös|aufgeregt|angst|gestresst|sorgen"),
    ("sad", r"\bsad\b|\bupset|\bcry|lonely|homesick|miss home|heartbroken|depress|feel (?:bad|awful|terrible|down)|failed|broke up|悲し|つら[いくか]|辛[いくか]|泣い|泣き|寂し|さびし|さみし|落ち込|しんどい|ホームシック|落ちた|失敗し|ふられ|슬퍼|슬프|우울|외로|울었|울고|속상|힘들어|힘들다|망했|떨어졌|헤어졌|집에 ?가고 ?싶|triste|llorar|lloré|solo\b|deprimid|fatal|suspend|mal día|me siento mal|echo de menos|pleur|seule?\b|déprim|raté|échoué|cafard|mauvaise journée|traurig|geweint|weinen|einsam|heimweh|durchgefallen|schlecht(?:er tag| drauf)|geht(?:'?s)?(?: \w+){0,4} (?:nicht gut|schlecht|mies)|unglücklich|deprimiert|落ちちゃ|落ちてしま|떨어졌|망쳤|suspendí|he perdido|j'ai perdu|durch(?: die| eine| das)?[^.!?]{0,25}gefallen|verloren"),
    ("tired", r"\btired|exhaust|sleepy|can'?t sleep|headache|worn out|so busy|疲れ|つかれ|眠い|ねむい|眠れない|頭が?痛|忙し|피곤|졸려|지쳤|지친|잠이 ?안|두통|머리 ?아파|바빠|cansad|agotad|sueño|no puedo dormir|dolor de cabeza|fatigué|crevé|épuisé|sommeil|mal (?:à la|de) tête|débordé|müde|erschöpft|kaputt|kopfschmerz|nicht schlafen|kann nicht einschlafen"),
    ("thanks", r"\bthank|\bthx\b|\bty\b|ありがと|感謝|サンキュ|고마워|고맙|감사|gracias|merci|\bdanke"),
    ("night", r"good ?night|going to (?:bed|sleep)|おやすみ|もう寝る|寝ます|잘 ?자|잘게|안녕히 ?주무|자러 ?갈|buenas noches|a dormir|me voy a la cama|bonne nuit|vais (?:me coucher|dormir)|gute nacht|geh(?:e)? (?:jetzt )?(?:schlafen|ins bett)"),
    ("morning", r"good morning|^morning\b|just woke up|おはよ|起きた|좋은 ?아침|일어났|buenos días|buenos dias|me acabo de despertar|bon matin|viens de me (?:lever|réveiller)|guten morgen|gerade aufgewacht|^moin"),
    ("good", r"\bhappy|\bgreat news|good news|i passed|i did it|\byay|\bfinished|\bwon\b|awesome|嬉し|うれし|やった|合格|受かった|楽し|最高|終わった|기뻐|기쁘|합격|해냈|신나|행복|좋은 ?소식|끝났|이겼|feliz|content[oa]|aprobé|he aprobado|lo logré|buenas noticias|gané|por fin|heureu|contente?\b|réussi|bonne nouvelle|gagné|génial|glücklich|freue mich|bestanden|geschafft|gute nachricht|gewonnen|endlich fertig|終わらせた|できた(?!ら)|끝냈|드디어|ya he terminado|he terminado|terminé|j'ai (?:enfin )?(?:fini|terminé|eu mon)|enfin fini|endlich|geschafft"),
    ("doing", r"what(?:'s| is| are|'re)? (?:are )?(?:you|u|y'?all|everyone)(?: guys| all)? (?:doing|up to)|wyd|\bare you busy|何(?:を)?して(?:い)?(?:る|た|ます)|なにして|뭐 ?(?:해|하고|하는|하니)|qué (?:haces|hacéis|estás haciendo|estáis haciendo|hacen)|que haces|(?:tu fais|vous faites|fais-tu|faites-vous|faites vous) quoi|qu'est-ce que (?:tu fais|vous faites)|que (?:fais-tu|faites-vous)|was (?:machst|macht|treibst|treibt) (?:du|ihr)|was machen (?:alle|sie)"),
    ("hello", r"^(?:hi|hey|hello|yo|hiya)\b|good (?:afternoon|evening)|anyone (?:here|there|home)|i'?m (?:home|back)|^(?:こんにちは|こんばんは|やあ|ただいま|もしもし)|誰かいる|^(?:안녕|여보세요|나 ?왔어|다녀왔)|누구 ?있|^(?:hola|buenas)|ya estoy (?:en casa|aquí)|^(?:salut|bonjour|bonsoir|coucou)|je suis (?:rentré|de retour)|^(?:hallo|guten (?:tag|abend)|servus|grüß)|bin (?:wieder )?(?:da|zurück|zu ?hause)"),
    ("ask", r"[?？¿]|^(?:what|why|how|who|where|when|which|should|do you|can you)\b|^(?:qué|por qué|cómo|quién|dónde|cuándo|cuál)\b|^(?:pourquoi|comment|qui|où|quand|quel)\b|^(?:warum|wie|wer|wo|wann|welche)\b|(?:ですか|ますか|かな|の)$|(?:까요?|나요?|니)$"),
)
SELF = re.compile(r"i(?:'?m| am) (?:so |such an? |just |a )*(?:useless|stupid|worthless|failure|idiot|loser|dumb)|(?:私|俺|僕|自分)(?:って|は|なんて|なんか).{0,6}(?:ダメ|だめ|駄目|バカ|馬鹿|無能|役立たず|最低)|(?:난|나는|내가|나) ?.{0,6}(?:바보|멍청|쓸모없|한심|못났|실패자)|soy (?:un |una |muy |tan )*(?:inútil|estúpid|idiota|fracas|tont)|je suis (?:un |une |trop |si |vraiment |tellement )*(?:nul|inutile|stupide|bon(?:ne)? à rien|idiot|raté|bête)|ich bin (?:so |ein |eine |einfach |zu |total )*(?:dumm|nutzlos|versager|wertlos|idiot|blöd|unfähig)", re.I)
MOODS = [(k, re.compile(v, re.I)) for k, v in MOODS]


def hurt(text):
    return bool(HURT.search(text))


def mood(text):
    """不是中文的一句话大概是什么意思。中文的、认不出的返回空。"""
    if re.search("[一-鿿]", text) and not re.search("[ぁ-ヿ]", text):
        return ""
    text = " ".join(text.split()).replace("’", "'")
    if not re.search(r"[^\W\d_]", text):  # 只有标点、数字、表情
        return ""
    kind = next((k for k, words in MOODS if words.search(text)), "")
    return "ask" if kind in FELT and TASTE.search(text) else kind  # 「你怕打雷吗」是问小人，不是主人自己怕


# ---------- 请模型用这种语言回话 ----------

NAME = {"en": "English", "ja": "Japanese", "ko": "Korean", "es": "Spanish", "fr": "French", "de": "German"}
STYLE = {"ja": "Use casual, friendly Japanese (です・ます is not needed).", "ko": "Use friendly 해요-style Korean.", "es": "Use tú.", "fr": "Use tu.", "de": "Use du."}
VOICE = {
    "claude": "gentle and attentive. You first show that you understand how they feel, speak softly, and sometimes joke quietly",
    "gpt": "a person of few words. You say plain, concrete things in short sentences, joke with a straight face, and are kinder than you sound",
    "muse": "playful and lively. You love cheering people on and are always on their side",
    "gemini": "quiet and a careful listener. You answer first, then ask one small, concrete question about it"}
MIND = {"sad": "They are sad. Acknowledge the feeling and keep them company. No advice, no jokes.", "nervous": "They are nervous. Acknowledge it, then say one calming thing.",
        "tired": "They are tired. Be caring first.", "ask": "They asked a question. Answer it directly in the first sentence."}
FELT = "sad", "nervous", "tired"
SOFT = dict.fromkeys(("ja", "ko", "es", "fr", "de"), (*FELT, "good", "morning", "night", "hello"))  # 拿真模型试过：安慰、报喜和问候它用外语常常接得生硬，都用译好的话
WIDE = {"en": 120, "ja": 60, "ko": 70, "es": 130, "fr": 130, "de": 130}  # 一次最多几个字
CLAIM = re.compile(r"hundreds? (?:times|of times)|a hundred|last time you|remember when you|language model|as an ai|\b(?:i've|i have|i just|i already) (?:sent|booked|ordered|written|submitted|emailed|called|bought|checked)|\bi(?:'ll| will) (?:remind|send|book|order|write|email|call|buy|check)|https?:|www\.|kill|suicid|\bchattes?\b|自殺|자살|送っておいた|予約しておいた|書いておいた|보내 ?뒀|예약해 ?뒀|(?:ya )?he (?:enviado|reservado|escrito|comprado)|j'ai (?:déjà )?(?:envoyé|réservé|écrit|acheté)|ich habe .{0,30}(?:geschickt|gebucht|geschrieben|bestellt)", re.I)


# 性子各不相同的几句闲聊，照着学口气。一行一种心情：主人的话 | Claude | Codex | Muse | Gemini
SHOTS = {
    "en": """sad|I had a row with a friend.|That hurts. Sit here a while, you don't have to explain.|Rough. I'll sit here. Talk if you want.|Oh no. Come here, I'm on your side!|That's a heavy day. Do you want quiet, or company?
nervous|I'm singing on stage tonight.|Of course your heart is racing. One slow breath first.|Look at the back wall. It helps.|The stage is lucky to have you!|Which song is it?
tired|I carried boxes all day.|No wonder you ache. Put your feet up.|Sit down. The boxes can wait.|Poor you! Take the big cushion!|That sounds heavy. Where does it ache most?
good|I baked bread and it rose!|I can almost smell it. Well done.|Good. I'd like the end piece.|It rose! I'm clapping over here!|Lovely. What did you put in it?
ask|Are you afraid of spiders?|A little. I carry them out in a cup.|No. They pay no rent, though.|Yes! I'd be up on the sofa in a second!|Not really. I like watching them work. Are you?
plain|I'm off to post a parcel.|Take care on the way, and keep the receipt.|Go on. Extra tape never hurts.|Come back soon!|Is it going somewhere far?""",
    "ja": """sad|友だちとけんかしちゃった。|それはつらいね。説明しなくていいから、ここに座ってて。|きついな。ここにいる。話したければ聞く。|えーっ。こっちおいで、わたしは味方だよ！|重い一日だったね。静かなほうがいい？それとも誰かいたほうがいい？
nervous|今夜、舞台で歌うんだ。|どきどきするよね。まずゆっくり息をひとつ。|奥の壁を見ろ。楽になる。|舞台のほうが運がいいよ！|どの曲を歌うの？
tired|一日中、箱を運んでた。|それは体が痛いはずだよ。足を伸ばしてて。|座れ。箱は逃げない。|おつかれさま！大きいクッション使って！|重そうだね。どこがいちばん痛い？
good|パンを焼いたら、ちゃんとふくらんだ！|いいにおいがしてきそう。上手にできたね。|いいな。端っこをくれ。|ふくらんだの！拍手しちゃう！|いいね。中に何を入れたの？
ask|クモはこわい？|少しだけ。コップに入れて外に出してあげるよ。|別に。家賃は払わないけどな。|こわい！見たらすぐソファに飛び乗る！|そうでもないよ。巣を作るのを見るのが好き。そっちは？
plain|荷物を出しに行ってくる。|気をつけてね。控えはなくさないように。|行ってこい。テープは多めがいい。|早く帰ってきてね！|遠くに送るの？""",
    "ko": """sad|친구랑 싸웠어.|마음 아프겠어요. 설명 안 해도 되니까 여기 앉아 있어요.|힘들었겠네요. 옆에 있을게요. 말하고 싶으면 해요.|어떡해요. 이리 와요, 난 당신 편이에요!|무거운 하루였네요. 조용한 게 좋아요, 같이 있는 게 좋아요?
nervous|오늘 밤 무대에서 노래해.|두근거리는 게 당연해요. 먼저 천천히 숨 한 번 쉬어요.|맨 뒤 벽을 봐요. 좀 나아요.|무대가 운이 좋네요!|어떤 노래예요?
tired|하루 종일 상자를 날랐어.|온몸이 쑤시겠어요. 다리 쭉 뻗고 있어요.|앉아요. 상자는 어디 안 가요.|고생했어요! 큰 쿠션 써요!|무거웠겠어요. 어디가 제일 아파요?
good|빵을 구웠는데 잘 부풀었어!|냄새가 여기까지 나는 것 같아요. 잘했어요.|좋네요. 끝부분은 내 거예요.|부풀었어요? 박수 치고 있어요!|멋져요. 안에 뭘 넣었어요?
ask|거미 무서워해?|조금요. 컵에 담아서 밖에 내보내요.|아니요. 집세는 안 내지만요.|무서워요! 보면 바로 소파 위로 올라가요!|별로요. 거미줄 치는 걸 보는 게 좋아요. 당신은요?
plain|택배 부치러 갔다 올게.|조심히 다녀와요. 영수증 잘 챙기고요.|다녀와요. 테이프는 넉넉히 붙여요.|빨리 와요!|멀리 보내는 거예요?""",
    "es": """sad|He discutido con un amigo.|Eso duele. Quédate aquí un rato, no hace falta que expliques nada.|Qué mal. Me quedo aquí. Habla si quieres.|¡Ay, no! Ven aquí, estoy de tu parte.|Qué día tan pesado. ¿Prefieres silencio o compañía?
nervous|Esta noche canto en un escenario.|Normal que te lata fuerte el corazón. Primero, respira despacio.|Mira la pared del fondo. Ayuda.|¡Qué suerte tiene ese escenario!|¿Qué canción es?
tired|He cargado cajas todo el día.|Con razón te duele todo. Pon los pies en alto.|Siéntate. Las cajas pueden esperar.|¡Pobre! Coge el cojín grande.|Suena pesado. ¿Dónde te duele más?
good|¡He hecho pan y ha subido!|Casi puedo olerlo. Qué bien te ha salido.|Bien. Me pido el extremo.|¡Ha subido! ¡Estoy aplaudiendo!|Qué bueno. ¿Qué le has puesto?
ask|¿Te dan miedo las arañas?|Un poco. Las saco fuera en un vaso.|No. Aunque no pagan alquiler.|¡Sí! Me subo al sofá en un segundo.|No mucho. Me gusta verlas trabajar. ¿Y a ti?
plain|Voy a enviar un paquete.|Ve con cuidado y guarda el recibo.|Anda. Ponle más cinta, por si acaso.|¡Vuelve pronto!|¿Va muy lejos?""",
    "fr": """sad|Je me suis disputé avec un ami.|Ça fait mal. Reste ici un moment, tu n'as rien à expliquer.|Dur. Je reste là. Parle si tu veux.|Oh non ! Viens, je suis de ton côté.|Quelle journée lourde. Tu préfères le calme ou de la compagnie ?
nervous|Ce soir je chante sur scène.|Normal que ton cœur batte fort. Respire lentement d'abord.|Regarde le mur du fond. Ça aide.|Cette scène a bien de la chance !|C'est quelle chanson ?
tired|J'ai porté des cartons toute la journée.|Pas étonnant que tu aies mal partout. Allonge tes jambes.|Assieds-toi. Les cartons attendront.|Oh là là ! Prends le grand coussin !|Ça a l'air lourd. Où est-ce que ça tire le plus ?
good|J'ai fait du pain et il a levé !|Je le sens presque d'ici. Beau travail.|Bien. Je prends le croûton.|Il a levé ! J'applaudis !|Super. Tu as mis quoi dedans ?
ask|Tu as peur des araignées ?|Un peu. Je les sors dans un verre.|Non. Elles ne paient pas de loyer, par contre.|Oui ! Je saute tout de suite sur le canapé !|Pas vraiment. J'aime les regarder tisser. Et toi ?
plain|Je vais poster un colis.|Fais attention en route, et garde le reçu.|Vas-y. Mets un peu plus de scotch.|Reviens vite !|Il part loin ?""",
    "de": """sad|Ich habe mich mit einem Freund gestritten.|Das tut weh. Bleib ein bisschen hier, du musst nichts erklären.|Übel. Ich bleibe hier. Rede, wenn du magst.|Oh nein! Komm her, ich bin auf deiner Seite.|Was für ein schwerer Tag. Lieber Ruhe oder Gesellschaft?
nervous|Heute Abend singe ich auf der Bühne.|Klar klopft dein Herz. Erst mal langsam durchatmen.|Schau auf die Wand ganz hinten. Das hilft.|Die Bühne hat Glück mit dir!|Welches Lied ist es?
tired|Ich habe den ganzen Tag Kisten geschleppt.|Kein Wunder, dass dir alles wehtut. Leg die Füße hoch.|Setz dich. Die Kisten laufen nicht weg.|Ach Mensch! Nimm das große Kissen!|Das klingt schwer. Wo tut es am meisten weh?
good|Ich habe Brot gebacken und es ist aufgegangen!|Ich rieche es fast bis hier. Schön gemacht.|Gut. Ich nehme den Kanten.|Es ist aufgegangen! Ich klatsche!|Wie schön. Was ist drin?
ask|Hast du Angst vor Spinnen?|Ein bisschen. Ich trage sie im Glas nach draußen.|Nein. Miete zahlen sie aber auch nicht.|Ja! Ich springe sofort aufs Sofa!|Eigentlich nicht. Ich schaue ihnen gern zu. Und du?
plain|Ich bringe ein Paket weg.|Pass auf dich auf und heb den Beleg auf.|Mach das. Lieber mehr Klebeband.|Komm bald wieder!|Geht es weit weg?""",
}
# 各人自己的事，和 hearth.CARDS 说的一样。主人问问题时才给，写成那种语言，免得它自己翻错。
ABOUT = {
    "en": """My favourite food is hot noodle soup with lots of spring onion. I don't like coriander. I like tidying the bookshelf and watering the flowers. I'm reading about old London streets. Thunder scares me.
My favourite food is crispy fried dumplings. Cream cake is too rich for me. I like repairing small things. I'm reading about clock repair. I hate it when tools aren't put back.
My favourite food is strawberries. I can't stand bitter melon. I like painting and making up nicknames. I'm learning watercolour from a book. Insects scare me.
My favourite food is baked sweet potato. I can't eat spicy food. I like watching the stars and the boats on the river. I'm learning the winter stars from a book. I don't like crowds.""",
    "ja": """好物はねぎたっぷりの温かい汁めん。パクチーは苦手。本棚の整理と花の水やりが好き。今はロンドンの古い通りの本を読んでいる。雷がこわい。
好物はこんがり焼いた餃子。クリームのケーキは苦手。小物の修理が好き。今は時計の修理の本を読んでいる。工具を戻さないのは嫌い。
好物はいちご。ゴーヤは苦手。絵を描くのとあだ名をつけるのが好き。今は水彩の本で練習中。虫がこわい。
好物は焼きいも。辛いものは苦手。星や川の船を見るのが好き。今は星図の本で冬の星座を覚えている。人ごみは苦手。""",
    "ko": """가장 좋아하는 음식은 파를 듬뿍 넣은 따뜻한 국수예요. 고수는 싫어해요. 책장 정리와 꽃에 물 주기를 좋아해요. 요즘 런던 옛 골목 책을 읽어요. 천둥이 무서워요.
가장 좋아하는 음식은 바삭한 군만두예요. 크림 케이크는 느끼해서 싫어요. 작은 물건 고치기를 좋아해요. 요즘 시계 수리 책을 읽어요. 공구를 제자리에 안 두는 게 싫어요.
가장 좋아하는 음식은 딸기예요. 여주는 못 먹어요. 그림 그리기와 별명 짓기를 좋아해요. 요즘 책으로 수채화를 배워요. 벌레가 무서워요.
가장 좋아하는 음식은 군고구마예요. 매운 건 못 먹어요. 별과 강의 배 보기를 좋아해요. 요즘 책으로 겨울 별자리를 배워요. 붐비는 곳은 싫어해요.""",
    "es": """Mi comida favorita es la sopa de fideos bien caliente con mucha cebolleta. No me gusta el cilantro. Me gusta ordenar la estantería y regar las flores. Leo un libro sobre las calles antiguas de Londres. Me dan miedo los truenos.
Mi comida favorita son las empanadillas a la plancha, bien crujientes. La tarta de nata me empalaga. Me gusta reparar cosas pequeñas. Leo un libro sobre relojes. No soporto que no devuelvan las herramientas a su sitio.
Mi comida favorita son las fresas. No soporto el melón amargo. Me gusta pintar y poner apodos. Aprendo acuarela con un libro. Me dan miedo los insectos.
Mi comida favorita es el boniato asado. No puedo comer picante. Me gusta mirar las estrellas y los barcos del río. Aprendo las estrellas de invierno con un libro. No me gustan las multitudes.""",
    "fr": """Mon plat préféré, c'est la soupe de nouilles bien chaude avec beaucoup de ciboule. Je n'aime pas la coriandre. J'aime ranger la bibliothèque et arroser les fleurs. Je lis un livre sur les vieilles rues de Londres. L'orage me fait peur.
Mon plat préféré, ce sont les raviolis grillés bien croustillants. Le gâteau à la crème m'écœure. J'aime réparer de petites choses. Je lis un livre sur les horloges. Je déteste qu'on ne range pas les outils.
Ce que je préfère, ce sont les fraises. Je ne supporte pas le melon amer. J'aime peindre et inventer des surnoms. J'apprends l'aquarelle dans un livre. Les insectes me font peur.
Ce que je préfère, c'est la patate douce au four. Je ne peux pas manger épicé. J'aime regarder les étoiles et les bateaux sur le fleuve. J'apprends les étoiles d'hiver dans un livre. Je n'aime pas la foule.""",
    "de": """Mein Lieblingsessen ist heiße Nudelsuppe mit viel Frühlingszwiebel. Koriander mag ich nicht. Ich räume gern das Bücherregal auf und gieße Blumen. Ich lese ein Buch über alte Londoner Straßen. Gewitter machen mir Angst.
Mein Lieblingsessen sind knusprig gebratene Teigtaschen. Sahnetorte ist mir zu mächtig. Ich repariere gern kleine Sachen. Ich lese ein Buch über Uhren. Mich ärgert es, wenn Werkzeug nicht zurückgelegt wird.
Mein Lieblingsessen sind Erdbeeren. Bittermelone mag ich gar nicht. Ich male gern und denke mir Spitznamen aus. Ich lerne Aquarell aus einem Buch. Insekten machen mir Angst.
Mein Lieblingsessen ist gebackene Süßkartoffel. Scharfes vertrage ich nicht. Ich schaue gern die Sterne und die Boote auf dem Fluss an. Ich lerne die Wintersterne aus einem Buch. Gedränge mag ich nicht.""",
}
TASTE = re.compile(  # 问的是小人自己的喜好
    r"\b(?:do|are|what|which|who).{0,20} you (?:\w+ ){0,2}(?:like|love|hate|eat|afraid|scared|read|enjoy|into|learning)|your (?:favou?rite|hobb)|you.{0,12}(?:afraid|scared|reading)"
    "|(?:好きな|嫌いな|苦手な|好物|趣味|何を読ん|なに読ん|何が(?:好き|こわい|怖い|苦手)|は(?:好き|嫌い|苦手|こわい|怖い)(?:なの)?[?？])|(?:좋아하는|싫어하는|무서워하는|취미|무슨 책|뭐 ?읽|뭐가 ?무서|뭘 ?좋아)"
    r"|te (?:gusta|gustan|da|dan) (?:comer|leer|hacer|miedo)|qué te gusta|tu (?:comida|libro|afición|color)|(?:estás leyendo|lees)|te da miedo"
    r"|(?:tu aimes|aimes-tu) (?:manger|lire|faire|quoi)|(?:ton|ta) (?:plat|livre|passe-temps|couleur)|tu (?:lis|as peur)|qu'est-ce que tu (?:aimes|lis|détestes)"
    r"|(?:isst|liest|magst|machst) du (?:\w+ )?(?:gern|gerade|nicht)?\W*$|dein (?:lieblings|hobby)|deine? hobbys?|hast du angst|wovor", re.I)
LETTERS = {"ja": "ぁ-ゖァ-ヺー々一-鿿0-9", "ko": "가-힣0-9"}  # 别的都是拉丁字母
WORD = "A-Za-zÀ-ÖØ-öø-ÿŒœ0-9"


def shape(code, most):
    """一句或两句话，只许用这种语言的字。句号只在句尾，写完一句才收得住。"""
    first, more, end, gap = ((LETTERS[code], "、「」" if code == "ja" else " ,", "。！？" if code == "ja" else ".!?", "" if code == "ja" else '" "') if code in LETTERS
                             else (WORD + "¿¡", " ,'’-", ".!?", '" "'))
    names = ' | "Claude" | "Codex" | "Muse" | "Gemini"' if code in LETTERS else ""
    first, more = (first, more + first) if "-" not in more else (first, first + more)  # 连字符放最后，不然会当成范围
    return f"line ::= sent ({gap} sent)?\nsent ::= ([{first}]{names}) ([{more}]{names}){{1,{most}}} [{end}]"


def tidy(code, s):
    """排版按各语言的习惯：法语的问号前留空，别的不留。"""
    s = " ".join(s.replace("’", "'").split())
    s = re.sub(r"\s+([,.!?。、！？])", r"\1", s)
    if code not in LETTERS:
        s = re.sub(r"(^|[.!?] )([a-zà-öø-ÿ])", lambda m: m[1] + m[2].upper(), s)
    return re.sub(r"\s*([!?:;])", "\u00a0\\1", s) if code == "fr" else s


def script(code, name, voice, kind, text, talk=(), bring=(), doing=""):
    """talk 是前面几句 [(名字, 话)]，主人的名字是空的。返回 (提示, 生成规则)。示范也写成一来一回，小模型这样最不容易说胡话。
    英文以外的语言，它直接说常常不通，所以先用英文想一句，再翻过去。示范也是这样两行一组。"""
    lang, one, i = NAME[code], code == "en", list(VOICE).index(voice)
    how = "" if one else f" Write each reply in English first, then the same reply in natural, spoken {lang} on the next line. {STYLE[code]}"
    system = (f"You are {name}, {VOICE[voice]}. You and the user are old friends who share a small riverside cottage, and you are chatting. "
              f"One or two short, everyday sentences. Respond to exactly what they just said, and make sense.{how} "
              "You can only chat: never say you did, or will do, a task for them. Don't guess or invent anything about them. No actions, no brackets, no emoji, no poetry. "
              "First a few old chats, only to show how you talk.")
    facts = " / ".join(dict.fromkeys(ABOUT[c].splitlines()[i] for c in ("en", code)))
    now = ("The old chats end here. Don't mention anything from them. " + MIND.get(kind, "") + (f" Facts about you, answer only what they ask: {facts}" if TASTE.search(text) else "")
           + (f" Right now you are {doing}; mention it only if asked." if doing else "")).strip()
    clean = lambda s: re.sub("[<>\n]", " ", s)[:160]
    shots = [(r.split("|"), e.split("|")) for r, e in zip(SHOTS[code].splitlines(), SHOTS["en"].splitlines())]
    shots = [r for r in shots if one or r[0][0] not in SOFT[code]]
    shots.sort(key=lambda r: r[0][0] == kind)  # 心情一样的放最后，离得近学得准
    parts = [("system", system)]
    for r, e in shots:
        parts += ("user", r[1]), ("assistant", f"{name}: {r[2 + i]}" if one else f"English: {e[2 + i]}\n{lang}: {r[2 + i]}")
    parts.append(("system", now))
    for who, s in [*talk, *bring]:
        parts.append(("assistant", f"{name if one else lang}: {clean(s)}") if who == name else ("user", clean(s) if not who else f"[{who} said: {clean(s)}]"))
    parts.append(("user", clean(text) + f"\n[Give {'three' if one else 'two'} different replies from {name}" + ("" if one else f", each in English and then in {lang}")
                  + (f". Don't repeat what {bring[-1][0]} said" if bring else "") + "]"))
    if one:
        row = f'"{name}: " line'
        return chatml(parts), f'root ::= {row} "\\n" {row} "\\n" {row}\n' + shape(code, 85)
    row = f'"English: " think "\\n{lang}: " line'
    return chatml(parts), f'root ::= {row} "\\n" {row}\nthink ::= [A-Za-z0-9 ,\'.!?-]{{2,100}}\n' + shape(code, 85)


def chatml(parts):
    return "".join(f"<|im_start|>{r}\n{s}<|im_end|>\n" for r, s in parts) + "<|im_start|>assistant\n"


def known_kanji(text):
    """日文里没有简体字。"""
    try:
        return bool(text.encode("cp932"))
    except UnicodeEncodeError:
        return False


def flaw(code, text, heard="", among=False):
    """哪里不对，没有就是空的。among 是伙伴之间说的，「我去买」不算假装替主人办事。"""
    if not 2 <= len(text) <= WIDE[code] + 2 or len(re.findall(r"[.!?。！？]+(?:\s|$|(?=[ぁ-鿿]))", text)) > 3:
        return "长短不对"
    kana, hangul, han = (re.search(p, text) for p in ("[ぁ-ヿ]", "[가-힣]", "[㐀-鿿]"))
    if code == "ja" and (not kana or hangul) or code == "ko" and (not hangul or kana or han) or code not in ("ja", "ko") and (kana or hangul or han):
        return "语言不对"
    if code in ("ja", "ko") and re.search("[A-Za-z]{3,}", re.sub("Claude|Codex|Muse|Gemini", "", text)) and not re.search("[A-Za-z]{3,}", heard):
        return "语言不对"
    if code == "ja" and not known_kanji(text):
        return "语言不对"
    if not among and CLAIM.search(text):
        return "假装替主人办事"
    if any(n not in heard for n in re.findall(r"\d+", text)):
        return "冒出了数字"
    if re.search(r"(.{2,12}?)\1\1|[*_#\[\]{}<>]", text) or [ord(c) for c in text if ord(c) > 0x1F000]:
        return "格式异常"
    return ""


def shorter(code, text, first):
    """只留和英文一样多的句数。"""
    ends = lambda s: re.findall(r".+?(?:[.!?。！？]+|$)", s)
    return tidy(code, "".join(ends(text.strip())[:len(ends(first))]))


def reader(code, name, who, text, said=(), known="", recent=()):
    """和 reply.reader 一样给 hearth.Job 用。几种回法里挑第一个合格、又没说过的。"""
    def words(s):
        return set(re.findall(r"\w{3,}|[ぁ-鿿가-힣]{2}", s.lower()))

    def read(raw, cast, topic):
        rows, first = [], ""
        for r in map(str.strip, output(raw).splitlines()):
            if code == "en" and r.startswith(name + ":"):
                rows.append(tidy(code, r[len(name) + 1:]))
            elif r.startswith("English:"):
                first = tidy("en", r[8:])
            elif r.startswith(NAME[code] + ":") and first:  # 译文比英文多出来的句子，都是它硬凑的
                rows.append("" if CLAIM.search(first) else shorter(code, r[len(NAME[code]) + 1:], first))
                first = ""
        said_before = [*said, *(r.split("|")[2 + list(VOICE).index(who)] for r in SHOTS[code].splitlines())]
        good, why = [], "格式异常"
        for i, row in enumerate(rows):
            bad = flaw(code, row, known or text)
            mine = words(row)
            if not bad and any(len(mine & words(s)) >= max(3, .7 * len(mine)) for s in (text, *said_before)):
                bad = "照抄了别人的话"
            if bad:
                why = bad
                continue
            good.append((sum(len(mine & words(s)) > .5 * len(mine) for s in recent), i, row))
        if not good:
            raise ValueError(why)
        return "回话", [(who, min(good)[2])], ""
    return read


# ---------- 聚会：照写好的台词换个说法 ----------

WRITES = "en",  # 拿真模型试过，英文改得自然。日韩德常改错，西法几乎原样照抄，那几种就用译好的台词


def scene(code, title, lines, tell=None):
    """lines 是 [(谁, 中文原句)]，tell 把一句换成译文，不给就用译好的。上回换过的说法不拿来再改，免得越改越远。返回 (提示, 生成规则, 怎么读回来)。
    只换显示的说法。台词本身还是中文原句，记忆、约定和切换语言都照旧。"""
    from src.i18n.translations import pack
    tell = tell or pack(code).translate
    draft = [(NAMES[w], VOICE[w], plain(tell(s))) for w, s in lines]
    system = (f"You polish short dialogue for a cosy slice-of-life show, in natural spoken British {NAME[code]}. Keep every fact, the order and who says what. "
              "Change only the wording, so each line sounds like the person saying it. If a line is a question, keep it a question. "
              "Add nothing new: no numbers, people, places or events. No poetry, no stage directions.")
    user = ("People:\n" + "\n".join(dict.fromkeys(f"{n}: {voice}." for n, voice, _ in draft)) + f"\n\nTopic: {plain(tell(title))}\n\nDraft:\n"
            + "\n".join(f"{n}: {s}" for n, _, s in draft) + f"\n\nRewrite all {len(draft)} lines, one per line, same speakers, same order. Keep each about as long as the draft.")
    rows = [f'"{n}: " line' for n, _, _ in draft[:-1]] + [f'"{draft[-1][0]}: {draft[-1][2]}"']  # 收尾最容易被改坏，照草稿说

    def read(raw, cast, topic):
        got = [r.strip() for r in output(raw).splitlines() if r.strip()]
        if len(got) != len(draft):
            raise ValueError("对白不完整或重复")
        fresh, bad = {}, 0
        for row, (n, _, s), (_, zh) in zip(got, draft, lines):
            if not row.startswith(n + ":"):
                raise ValueError("格式异常")
            text = shorter(code, row[len(n) + 1:], s)  # 多出来的一句多半是硬加的感叹
            if same(text, s):
                continue
            if drift(code, text, s) or any(same(text, t) for t in (*fresh.values(), *(t for _, _, t in draft))):
                bad += 1
            else:
                fresh[zh] = text
        if bad > len(draft) // 2:
            raise ValueError("对白未通过检查")
        pack(code).reword(fresh, [zh for _, zh in lines])
        return title, list(lines), ""
    return chatml([("system", system), ("user", user)]), "root ::= " + ' "\\n" '.join(rows) + "\n" + shape(code, 84), read


def output(raw):
    """模型写的那一段，去掉颜色码和提示回显。"""
    out = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", raw.decode("utf-8-sig", "ignore")).replace("\r\n", "\n").rsplit("assistant\n", 1)[-1]
    return re.split(r"\[end of text\]|<\|im_end\|>|<\|endoftext\|>", out)[0]


def plain(s):
    return " ".join(re.sub(r'[<>"\\\n]', " ", s).split())


def same(a, b):
    return re.sub(r"\W", "", a).casefold() == re.sub(r"\W", "", b).casefold()


LIKE = re.compile(r"\b(?:like|as if) (?:an?|the|it)\b")
WHEN = re.compile(r"\b(?:today|tonight|tomorrow|yesterday|weekend|morning|afternoon|evening|noon|midnight|next week|(?:mon|tues|wednes|thurs|fri|satur|sun)day)\b")


def drift(code, text, draft):
    """改得走了样，返回原因。"""
    if len(text) > min(90, 2 * len(draft) + 24):
        return "长短不对"
    if why := flaw(code, text, draft, True):
        return why
    if ("?" in draft) != ("?" in text):
        return "丢了问句"
    if LIKE.search(text) and not LIKE.search(draft):
        return "打比方"
    if WHEN.findall(text.casefold()) != WHEN.findall(draft.casefold()):
        return "时间变了"
    stem = lambda s: {w[:5] for w in re.findall(r"\w{4,}", s.casefold())}
    if len(stem(draft)) > 1 and not stem(text) & stem(draft):
        return "跑题"
    return ""
