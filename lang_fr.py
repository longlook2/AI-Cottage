"""Français. Corrections are welcome: no native speaker has reviewed this file yet.

words  中文|Français      short labels, several per line
lines  中文|Français      whole sentences, one per line
acts   中文|doing now|about to do
rules  English pattern -> Français. Keep every {1} {t2} {n1:one|many} slot, in any order.
phrases  English -> Français. Keep every {name} slot.
Anything missing falls back to English."""
from translations import Pack as Base, lines, table

WORDS = table("""
小窗|Mini;更多|Plus;河湾生活|Vie;团队|Équipe;码头手账|Agenda;小屋对话|Discussion;今天|Aujourd'hui;30 天|30 j;会话|Sessions;明细|Détails
Claude 书房|Claude;Codex 书房|Codex;河湾客厅|Salon;秘书室|Bureau;辅助间|Annexe;观星手记|Carnet d'étoiles;当前状态|État;最近动态|Dernier;今日估费|Jour;本月|Mois;今日回复|Réponses;今日待确认|Demandes
在休息|Au repos;在工作|Au travail;睡着了|Endormi;未打开|Hors ligne;未运行|Hors ligne;空闲|Libre;等你回复|En attente;等你确认|Accord;工作中|Occupé;桌面端未运行|App fermée;任务记录暂不可用|Aucune activité;没花钱|£0;小屋里|Activité;上次聚会|Dernier;还没聚过|Aucun événement;共同记忆|Souvenirs;待赴约|Projets
今日用量|Jour;近 7 天|7 jours;5 小时|5 h;每周|Semaine;剩余|reste;还没有额度数据|Pas de données de quota;在 Codex 里跑一次任务后会出现|Lancez d'abord une tâche Codex;这台电脑上没有找到 Codex|Codex introuvable;还没有用量|Aucun usage;今天还没有用过|Aucun usage aujourd'hui;最近 30 天没有记录|Rien depuis 30 jours;大窗置顶|Toujours visible;提示音|Son
奇遇图鉴|Découvertes;来个随机事件|Événement au hasard;小屋生活日志|Journal de vie;小屋里的东西|Explorer;小屋导览|Guide;便条板 · 给小人留言|Laisser un mot;便条板|Mots;坐进客厅|S'installer;陪读|Étude;成果书架|Livres;考前抽问|Quiz;共同作品|Créations;连载剧场|Théâtre;小屋周报|Hebdo;存档备份|Sauvegarde
冲咖啡|Faire du café;喝咖啡|Café;陪猫玩|Jouer avec le chat;浇花|Arroser;喂鱼|Nourrir;伸懒腰|S'étirer;听唱片|Passer un disque;翻书|Feuilleter;看日程|Agenda;看河景|Voir la rivière;观星|Voir les étoiles;写便签|Écrire un mot;歇一会儿|Se reposer;看便条|Lire les mots;陪你坐坐|Tenir compagnie;看书|Lire;Claude 和 Codex 碰杯|Café avec Claude et Codex
预览|Aperçu;跟随实际状态|Suivre l'activité réelle;写文件|Écrire des fichiers;翻资料|Lire des fichiers;运行命令|Lancer une commande;上网查资料|Recherche web;思考|Réfléchir;去沙发休息|Se détendre;去睡觉|Dormir;带两个帮手|Deux assistants;前台使用|Utilisé;去露台观星|Voir les étoiles;处理任务|Au travail;撰写回复|Répond;整理便笺|Trier les mots
聊天|Parler;奇遇|Trouver;手账|Plan;生活|Vie;大窗|Grand;展开小窗|Agrandir;收成悬浮条|Réduire en barre;打开大窗|Vue complète;固定展开，不自动收回|Garder ouvert;悬浮条也显示聚会台词|Dialogues dans la barre;不透明|Opaque;悬浮条透明度|Opacité de la barre;最小化|Réduire;关闭小屋|Quitter
天气已关闭|Météo désactivée;天气暂不可用|Météo indisponible;天气更新中|Météo en cours;尚未导入日程|Aucun agenda importé;快照内暂无后续安排|Rien à venir;查看课表与任务   ›|Tâches et agenda   ›;更新天气|Actualiser;关闭天气|Couper;开启天气|Activer;学习任务|Tâches;课程日程|Agenda;待核对|À vérifier;隐藏标题|Masquer;显示标题|Afficher;本周总览 ↗|Semaine ↗;打开日历 ↗|Agenda ↗;上一页|Préc.;下一页|Suiv.;打开|Ouvrir;快照内没有这类安排。|Rien dans cette section.
团队协作|Équipe;○  协作已关闭|○  Arrêtée;●  本次已开启|●  Active;新任务|Nouvelle;资料与检索|Sources;协作记录|Historique;接口设置|Comptes;普通任务|Tâche;辩论夜|Débat;协作模式|Mode;智能省额度|Économe;标准|Standard;选择主笔|Auteur;自动|Auto;按需参与|Si besoin;强制参与|Toujours;关闭|Non;开启本次协作|Vérifier la tâche;流程与回复|Étapes;用量与费用|Usage;成果验收|Contrôles;分工与汇报|Coordonne;协作与复核|Relit;主笔|Rédige;本单休息|Ne participe pas;自动优先 Claude，按当前额度调整。|Claude en priorité, selon le quota.;已手选主笔，本单不自动切换。|Auteur choisi à la main.;正方|Pour;反方|Contre;总结|Bilan;四人协作|Tous les 4
检查接口|Vérifier;打开登录|Connexion;申请密钥|Obtenir;保存|Garder;移除|Retirer;待检查|Non vérifié;未配置 API 密钥|Pas de clé;复制全部|Tout copier;复制本次汇报|Copier rapport;打开书架|Livres;上一步|Retour;确认续接|Reprendre;停止派单|Arrêter;复制修订要求|Copier retouches;仅选资料|Sélection
聚会设置|Réglages;等待故事开始|En attente d'une histoire;上一段|Préc.;下一段|Suiv.;看现场|En direct;生活日志|Journal;角色记忆|Mémoire;返回对话|Retour;自动聚会|Rencontres;离线客串|Invités;对白模型|Modèle de dialogue;最小化后|Réduit;改动立刻生效|Effet immédiat;热闹|Souvent;日常|Normal;偶尔|Rare;开|Oui;关|Non;智能|Auto;节能|Éco;轻量|Léger;暂停|Pause;现场|En direct;闲聊|Parler;串门|Visite;打游戏|Jeu;看电影|Film;拍合照|Photo;都行|Tout;小屋约定|Projets;现在去|Lancer;取消|Annuler;清空本页|Vider
贴上去|Coller;大家|Tous;写给|À;撕掉|Déchirer;换装|Style;好了|Fini;起身|Partir;发型|Coiffure;发色|Couleur;上衣|Haut;配饰|Extra;短发|Courts;长发|Longs;丸子头|Chignon;卷发|Bouclés;无|Rien;眼镜|Lunettes;围巾|Écharpe;帽子|Chapeau;发言|Envoyer;拼图|Puzzle;薄荷|Menthe;相册|Photos;放一本书|Ajouter;搜全文|Chercher;复制|Copier;正文|Texte;导出 .md|Exporter;改名|Renommer;删除|Effacer;拿去抽问|Quiz;存进书架|Garder;提前结束|Finir;选多久|Durée;看什么|Matière;这次看|Étude;本周|Semaine;看答案（空格）|Voir (Espace);先到这里|Finir;立即备份|Sauver;打开文件夹|Dossier;保存并应用|Appliquer;撤销|Annuler;恢复默认|Rétablir;伙伴关系|Liens;布置小屋|Décorer;活动|Événements;返回|Retour;关窗|Fermer
周|Sem.;秘书|Aide;辅助|Coin;河湾小屋|AI Cottage;Codex 权限审批|Accord Codex;自动审核已结束|Relecture auto finie;离线|Hors ligne;前台|Utilisé;后台|Arrière-plan;前台使用中|Utilisé;后台运行|Arrière-plan;暂无额度|Pas de quota;暂无额度数据|Pas de données de quota;暂无记录|Rien;待处理|En attente;待命|Prêt;在待命|Prêt;待核实|Non vérifié;状态待核实|Non vérifié;自动审核|Relecture auto;自动审核中|Relecture auto;时间未定|Sans heure;待更新|Mise à jour;手账 ›|Plan ›;日程手账|Agenda;现在没有会话|Aucune session;刚刚|à l'instant;剩余额度|quota restant;Codex 周额度用完|Quota hebdo de Codex épuisé;本次启动暂无记录|Rien depuis le démarrage;云端状态未知|État du cloud inconnu;更新|actualisé;小屋|Cottage;本地聊天|Discussion locale;动态|Infos;约定|Projet;聚会|Rencontre;交接|En pause;AI 小屋|AI Cottage;伦敦时间|Heure de Londres
已连接|Connecté;连接中|Connexion;已断开|Déconnecté;未登录|Sans session;连接未知|Inconnu;心跳过期|Pas de signal;正在处理|Au travail;正在回复|Répond;等你处理|À vous;任务完成|Terminé;回复结束|Répondu;任务失败|Échec;任务取消|Annulé;确认已结束|Accepté;在等你确认|Accord requis;在等你回复|Vous attend;等你回答|Réponse requise
晴|Clair;少云|Plutôt clair;多云|Nuageux par endroits;阴|Couvert;有雾|Brouillard;有雪|Neige;雷雨|Orage;毛毛雨|Bruine;阵雨|Averses;有雨|Pluie;天气未知|Météo inconnue;缓存|en cache;更新中…|Mise à jour…;开课周|Rentrée;截止周|Semaine de rendus;假期|Vacances;平时|Période de cours
课程|Cours;日程|Événement;学习|Étude;截止|Rendu;复习|Révision;明天|Demain;后天|Dans 2 jours;昨天|Hier;未定日期|Sans date;已隐藏标题|Titre masqué;尚未读取日程|Agenda non lu;未导入|non importé;快照|instantané;读取失败|Lecture impossible;进行中|En cours;马上开始|commence;点开看看   ›|Voir   ›
剧场|Théâtre;周报|Hebdo;导览|Guide;备份|Sauvegarde;便条|Mot;书架|Livres;抽问|Quiz;慢船去火星|Le bateau lent pour Mars;灯塔守夜人|Le gardien du phare;雪线上的列车|Le train des neiges;海底邮局|La poste sous-marine;面包店与怪盗|Le boulanger et le voleur
已重置，等新数据|Remis à zéro, en attente;用了才开始计时|Démarre au premier usage;已经用完|Épuisé;够用到重置|Bon rythme;最近 30 天明细|30 derniers jours;日期|Date;新输入|Nouvelle entrée;输出|Sortie;合计|Total;回复次数|Réponses
小屋对话与聚会|Discussions et rencontres;按次开启|par tâche;布置小屋与伙伴关系|Décor et liens;奇遇图鉴与频率|Découvertes et fréquence;天气与日程|météo et agenda
沙发闲聊|Discussion au salon;双人游戏|Jeu à deux;沙发电影|Soirée film;一起喝咖啡|Café ensemble;一起拼图|Puzzle ensemble;一起写卡片|Écrire des cartes;三人游戏|Jeu à trois;三人闲聊|Discussion à trois;三人电影夜|Film à trois;三人合照|Photo à trois;四人游戏|Jeu à quatre;四人闲聊|Discussion à quatre;四人电影夜|Film à quatre;全家福|Photo de groupe;赴约|Projet tenu
谁来|Qui;做什么|Quoi;随机|Hasard;四人一起|Tous les 4;结束这段|Finir;约看电影|Prévoir film;约打游戏|Prévoir jeu;回看|Revoir;提前散场|fini tôt;正在构思|écrit;原创台词|Dialogues fournis;小屋原创台词|Dialogues fournis;本机生成|écrit sur ce PC;不喜欢这段|Je n'aime pas;首映|première;模型|Modèle;今天还没有|Rien aujourd'hui;前一天|Avant;后一天|Après;查看约定|Projets;当天记录|Ce jour;三人及以上|Trois ou plus;后台完成|En arrière-plan;兑现约定|Projets tenus;展开|Ouvrir;清空这本|Vider;约好了|Prévu;已兑现|Tenu;中断|Interrompu;待补约|À replanifier;已取消|Annulé;已补约|Tenu en retard;补约排队|En file;约定变更|Projet modifié;手动|Manuel;旧记录|Ancienne entrée;后台自动|Auto, arrière-plan;后台手动|Manuel, arrière-plan;补约中|Ensemble;与|avec;邀请|invite;赴约中|Ensemble;等空闲|En attente;看电影、喝咖啡、拼图、写卡片、打游戏或拍合照|Films, café, puzzles, cartes, jeux ou photos;写卡片|Cartes;游戏|Jeu;合照|Photo
证据|Preuves;正方反驳|Rép. pour;反方反驳|Rép. contre;分工|Plan;独立补充|Avis;起草|Brouillon;复核|Relire;修订|Retouche;汇报|Rapport;补充意见|Avis;主笔派单|Brouillon;协作答复|Relire;回派修订|Retouche;管理汇报|Rapport;文献检索|Recherche;成果汇报|Rapport;秘书记录|Note;记录|Note;正方开场|Ouverture pour;反方开场|Ouverture contre;补充证据|Preuves;辩论总结|Bilan;出题|Questions;追问|Relances;开场|ouvre;反驳|réplique;完成|Fait;等待|En file;跳过|Sauté;按需|Option;待续接|En pause;停止|Arrêté;失败|Échec
已咨询|Consulté;文献检索兼主笔|Cherche et rédige;记录成果|Prend note;汇总与汇报|Rapporte;查文献|Cherche;按需回派|Retouche si besoin;文献汇报|Articles;文献流程不回派|Sans retouche;写辩题|Une affirmation;写重点，不改也行|Axe facultatif;不联网|hors ligne;抽哪本书|Livre;也可以用资料|Ou un fichier;去选 PDF 或 Notion|Choisir PDF ou Notion;补证据|Preuves;补证据一次|Une étape de preuves;不参加|Ne participe pas;省额度|Mode économe;标准模式|Mode standard;检查协作接口|Vérification des services;团队汇报已到|Rapport d'équipe prêt;团队暂停|Équipe en pause;待交接|à transmettre;本单|Cette tâche;走订阅，没用收费接口|forfaits seuls, sans API payante;费用不清楚|coût inconnu
待交付|Inachevé;需修改|À retoucher;规则通过|Règles respectées;本机核对|Vérifié sur ce PC;不追加调用|sans autre appel;不改原文|texte inchangé;更早一单|Avant;较新一单|Après;复制验收|Copier contrôles;复制用量|Copier usage;删除本机记录|Effacer;去抽问|Quiz;复制本单汇报|Copier rapport;复制本单总结|Copier bilan;复制本单题目|Copier questions
本机 PDF|PDF local;页面|Page;数据库|Base;数据源|Source;中文|Chinois;英文|Anglais;页码（如 2-8）|Pages, ex. 2-8;扫描页 OCR|OCR;选择 PDF|Choisir PDF;读取链接或 ID|Lire lien ou ID;公开检索词|Mots-clés;加入文献检索|Ajouter;关闭文献检索|Retirer;资料预览|Aperçu;智能摘录|Extraits;全文|complet;清空资料|Vider;停止读取|Arrêter;回到任务|Tâche;登录和密钥|Connexion et clés;订阅登录|via forfait;仅勾选 Read content|Read content seul;已登录|Connecté;已保存|Enregistrée;未联网验证|non vérifié en ligne;密钥|clé;未知|inconnu;账本异常|Erreur de compte;已暂停|en pause;本月预算用完|Budget épuisé;存档文件夹|Données
语言 / Language · Setup|Langue / Language · Setup;等显卡空一点，再接着聊…|En attente du GPU…;正在想下一句…|Cherche une réplique…;进门啦，找个位置坐坐。|Entre et cherche une place.;正在沙发边碰头…|Rendez-vous au canapé…;去客厅拿手柄…|Va chercher les manettes…;正在准备合照…|Prépare la photo…;去沙发上找位置，电影要开场啦…|Cherche une place. Le film va commencer…
固定展开|Garder ouvert;故事正在上演…|Histoire en cours…;已收藏|Collecté;走到咖啡机|Vers la cafetière;走到唱片柜|Vers les disques
任务|Tâche;没有调用|pas d'appel;每一步|Chaque étape;没写完，到了长度上限|coupé à la limite de longueur;Codex 和 Claude 合计|Codex et Claude ensemble;伦敦|Londres
""") | lines("""
一键返工|Corriger
返工|Révision
验收返工|Correction
复制返工稿|Copier révision
确认 Claude 返工|Confirmer la révision par Claude
本机验收免费|Contrôle local gratuit
返工需确认|correction à confirmer
原稿|Original
修改前|Avant
采用稿|Adopté
曼彻斯特|Manchester
北京|Pékin
上海|Shanghai
香港|Hong Kong
新加坡|Singapour
东京|Tokyo
巴黎|Paris
柏林|Berlin
马德里|Madrid
广州|Canton
台北|Taipei
首尔|Séoul
悉尼|Sydney
纽约|New York
多伦多|Toronto
旧金山|San Francisco
我的城市|Ma ville
可以先试试|À essayer
未启用|Désactivé
用量读取未开启|Lecture de l'usage désactivée
去设置打开 →|Activer dans Réglages →
这里没有天气|Pas de météo ici
点小沙发，坐进客厅聊天|Petit canapé : asseyez-vous
我是 Muse，这里的秘书，带你走一圈。这两张卡片写着 Claude 和 Codex 的状态、剩余额度和重置时间。点一下卡片。|Je suis Muse et je tiens le secrétariat. Je vous fais visiter. Ces deux cartes montrent ce que font Claude et Codex, le quota restant et l'heure de remise à zéro. Cliquez sur une carte.
我是 Muse，这里的秘书，带你走一圈。在用 Claude 或 Codex 的话，点「去设置打开」，卡片上就会写状态和额度。不用就按「下一步」。|Je suis Muse et je tiens le secrétariat. Je vous fais visiter. Si vous utilisez Claude ou Codex, cliquez sur Activer dans Réglages : les cartes montreront leur état et leur quota. Sinon, choisissez Suivant.
点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。|Cliquez sur ce petit canapé pour vous asseoir au salon. Vous pouvez parler avec tout le monde, ou proposer un café ou un puzzle.
点「河湾生活」，给小屋换配色和摆设，也能看他们四个的关系。|Cliquez sur Vie pour changer les couleurs et les objets, et voir comment les quatre s'entendent.
干活时点「小窗」，小屋会收成一条，放在屏幕角上。|Pendant le travail, cliquez sur Mini. Le cottage devient une barre dans un coin de l'écran.
其他能玩的都在「更多」里。先看「小屋导览」，每样东西在哪、能干什么，都写在上面。|Tout le reste se trouve dans Plus. Commencez par le Guide : il indique où se trouve chaque chose et à quoi elle sert.
哪边在等你，状态会变红，小人头上冒感叹号，任务栏也会闪。额度剩不到两成，横条变红。|Quand l'un d'eux vous attend, son état devient rouge, un point d'exclamation apparaît au-dessus du personnage et la barre des tâches clignote. La barre de quota devient rouge sous 20 %.
以后想改，点「更多 → 语言 / Language · Setup」。|Pour changer cela plus tard, ouvrez Plus → Langue / Language · Setup.
你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。|Vous voilà au salon. Écrivez une phrase dans la fenêtre qui vient de s'ouvrir, ils vous répondront. Fermez la fenêtre pour vous lever.
点一种配色看效果，拖绿框能换摆设的位置。满意了点「保存并应用」。|Cliquez sur des couleurs pour les essayer, ou faites glisser un cadre vert pour déplacer un objet. Choisissez Appliquer pour garder.
收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。|C'est réduit. Cliquez sur la barre pour l'ouvrir, elle se replie quand la souris s'éloigne. Choisissez Grand pour revenir et je continue.
图上的数字对着下面的清单，点一下就能打开。带路到这里，想再看就点「更多 → 重看引导」。|Les numéros du dessin sont ceux de la liste en dessous. Cliquez pour ouvrir. La visite s'arrête ici. Pour la revoir, ouvrez Plus → Revoir la visite.
跳过引导|Passer la visite
回大窗|Revenir à Grand
打开导览|Ouvrir le Guide
重看引导|Revoir la visite
填 Claude 额度|Saisir le quota Claude
照官方用量页填一次就有|À copier de la page d'usage
去填写 →|Saisir →
小屋里能玩什么，点这里看看|Voyez ce que vous pouvez faire ici
下一步|Suivant
知道了|Compris
点猫，它会醒来|Cliquez le chat pour le réveiller
点拼图，看大家一起拼|Cliquez le puzzle pour le voir
「河湾生活」里能布置小屋|Décorez la maison dans Vie
「小屋对话」里看聊天记录|Lisez leurs échanges : Discussion
点小人，看 TA 在做什么|Cliquez un résident : que fait-il ?
小屋时间|Heure du cottage
最近一次采用的修改（− 删除，+ 新增）|Dernières modifications adoptées (− supprimé, + ajouté)
为保护额度，派单前请在「更多 → 语言 / Language · Setup」启用本机用量读取。|Pour protéger votre quota, activez la lecture de l'usage dans Plus → Language · Setup avant de commencer.
最后以平台账单为准。只有 Muse 算进所设月预算。|Seule la facture du fournisseur fait foi. Seul Muse compte dans votre budget mensuel.
删除本机这份任务、交接和全部用量明细？书架、服务端和月预算账本不变。旧备份可能留有加密副本，可在「存档备份」中另行清理旧交接。|Supprimer de ce PC cette tâche, son relais et tous les détails d'usage ? Les livres, les données du fournisseur et le budget restent. D'anciennes sauvegardes peuvent garder une copie chiffrée, à effacer dans la fenêtre des sauvegardes.
无法保存返工状态，未派单。|Impossible d'enregistrer l'état de la révision. Rien n'a été envoyé.
正在检查 Claude 登录，尚未发送返工请求…|Vérification de la connexion Claude. Rien n'est encore envoyé…
Claude 尚未就绪，请在接口设置检查登录。未派单。|Claude n'est pas prêt. Vérifiez la connexion dans Comptes. Rien n'a été envoyé.
任务已变化，取消返工。|La tâche a changé, révision annulée.
已确认，登录检查未完成，未派单。|Confirmé, mais la vérification de connexion n'a pas abouti. Rien n'a été envoyé.
已进入发送阶段，结果未知，请核对用量后再决定是否重试。|L'envoi avait commencé et le résultat est inconnu. Vérifiez votre usage avant de réessayer.
退出时已中止。未派单。|Arrêté à la fermeture. Rien n'a été envoyé.
退出时已中止。结果未知，已发送请求可能计费。|Arrêté à la fermeture. Résultat inconnu, la requête envoyée peut être facturée.
仅已交付且有明确错误的成品可以返工。|Seul un travail terminé avec des erreurs nettes peut être corrigé.
返工格式或行号有误，保留原稿，未重试。|Format ou numéro de ligne incorrect. Original conservé, aucun nouvel essai.
当前成品无需返工。|Ce travail n'a pas besoin de correction.
没有可采用的修改，保留原稿，未重试。|Aucune modification utilisable. Original conservé, aucun nouvel essai.
返工稿丢失链接或引入检索以外的链接，保留原稿。|La révision a perdu des liens ou en a ajouté hors de la recherche. Original conservé.
返工稿删去了待核实提示，保留原稿。|La révision a retiré une mention à vérifier. Original conservé.
返工稿丢失可核对的出处，保留原稿。|La révision a perdu une source vérifiable. Original conservé.
返工稿改动了已有题面，保留原题和复习进度。|La révision a modifié des questions existantes. Les originales et votre progression sont conservées.
自动优先 Claude，按当前额度调整。|Claude en priorité, selon le quota.
Codex 低于 10%，本单跳过普通复核。|Codex est sous 10 %. La relecture est sautée.
普通任务跳过咨询，选四人请点强制参与。|Tâche simple, sans avis. Choisissez Toujours pour les quatre.
只用公开关键词搜索，不带任务和附件。|Cherche par mots publics, sans tâche ni fichier.
一步最多写约 800 字，长文请分段来。|Une étape écrit environ 800 caractères. Découpez les longs textes.
任务超过 2400 字，请缩短。|Plus de 2400 caractères. Raccourcissez.
写一个说法，正方支持，反方反对。写「A 还是 B」，正方主张 A，反方主张 B。|Écrivez une affirmation à débattre, ou « A ou B » pour donner une option à chacun.
Claude 看书出题，Codex 逐题追问。最多 8 题，收到就进卡片盒。|Claude écrit jusqu'à 8 questions, Codex en ajoute. Elles vont dans votre boîte à quiz.
不发送给 Google，最省额度。|Rien n'est envoyé à Google. Quota minimal.
仅复杂任务由 Muse 按需咨询。|Muse consulte pour les tâches complexes.
由 Muse 决定，最多咨询一次。|Muse décide. Un avis au plus.
必问一次，失败暂停，不自动重试。|Un avis demandé. Pause en cas d'échec.
Claude 查文献，Gemini 汇报，Muse 记录|Claude cherche, Gemini rapporte, Muse note
开场后补一次证据，可能产生 Google 费用。|Ajoute des preuves. Google peut facturer.
书架还空着。|Aucun livre.
选了资料就优先用资料。|Les sources choisies passent d'abord.
协作完成或遇到错误后自动关闭，不会自行重试。|L'équipe s'arrête après chaque tâche ou erreur. Elle ne réessaie jamais seule.
密钥只在本机加密保存，请勿粘贴到任务里。检查接口不会发起推理。|Les clés sont chiffrées sur ce PC. Ne les collez pas dans une tâche. La vérification n'appelle aucun modèle.
Muse 上次没写完就到了长度上限，已暂停。点「确认续接」会重做这一步，再花一次钱。|Muse a atteint la limite de longueur et s'est arrêté. Reprendre refait l'étape et coûte à nouveau.
正在检查登录与密钥，尚未发送任务…|Vérification de la connexion et des clés. Rien n'est encore envoyé…
正在检查登录状态…|Vérification de la connexion…
检查结束，未向模型派单。|Vérification finie. Aucun modèle appelé.
正在打开登录入口…|Ouverture de la connexion…
请自行在官方窗口完成登录，再点「检查接口」。|Connectez-vous dans la fenêtre officielle, puis choisissez Vérifier.
辩论结束，Muse 已总结。|Débat fini. Muse en a fait le bilan.
题出好了，点「去抽问」就能练。|Questions prêtes. Choisissez Quiz pour vous entraîner.
Gemini 已汇报，Muse 已记录。|Gemini a fait son rapport et Muse l'a noté.
Muse 已汇报。本次协作已关闭。|Muse a fait son rapport. L'équipe est de nouveau arrêtée.
抽问卡保存失败，题目仍在协作记录里。|Cartes de quiz non enregistrées. Les questions restent dans l'historique.
书架保存失败，这一单仍在协作记录里。|Non enregistré dans Livres. La tâche reste dans l'historique.
未授权使用付费额度，未派单。可以等 5 小时额度重置后再开启。|Crédits payants refusés, rien n'est envoyé. Vous pouvez attendre la remise à zéro des 5 heures.
无法读取上次交接。请检查 Windows 账户，或在记录页清除。|Dernier relais illisible. Vérifiez le compte Windows ou effacez-le dans l'historique.
无法保存加密交接，未发送任务。|Relais chiffré non enregistré. Rien n'a été envoyé.
加密保存失败，已停止。请在关闭前复制当前结果。|Échec de l'enregistrement chiffré, arrêt. Copiez le résultat avant de fermer.
Codex 5 小时额度已用完，已暂停。点「确认续接」选择付费额度，或等重置。|Le quota de 5 heures de Codex est épuisé, pause. Reprenez pour choisir les crédits payants, ou attendez.
已停止。已发送的请求可能仍会计费。|Arrêté. Les demandes déjà envoyées peuvent être facturées.
已停止读取，未添加本次资料。|Lecture arrêtée. Cette source n'est pas ajoutée.
操作未完成，请检查接口和网络。|Inachevé. Vérifiez le service et le réseau.
用量保存失败，已停止。|Usage non enregistré, arrêt.
这一步没做成，已停下，后面的步骤不会再派。|Cette étape a échoué. Les suivantes ne partiront pas.
已停止|Arrêté
已复制。|Copié.
记录已删除。|Trace effacée.
删除失败，请检查文件权限。|Non effacé. Vérifiez les droits du fichier.
已读取，尚未发给模型。请检查下方预览。|Lu, envoyé à aucun modèle. Vérifiez l'aperçu ci-dessous.
正在本机提取 PDF…|Lecture du PDF sur ce PC…
正在只读访问选定的 Notion 资料…|Lecture de la source Notion choisie…
请填写 1 到 240 字的公开检索词。|Entrez de 1 à 240 caractères de mots-clés publics.
写入失败，请检查本机目录权限。|Écriture impossible. Vérifiez les droits du dossier.
团队正在忙，等这一单结束再来。|L'équipe est occupée. Réessayez après cette tâche.
先挑一本书，或者在「资料与检索」里选一份资料。|Choisissez d'abord un livre, ou un fichier dans Sources.
全文接收人未参与写作或复核，请重新选择资料范围。|Le destinataire du texte complet n'a pas d'étape ici. Choisissez à nouveau la portée.
正在读取额度，请稍后。|Lecture du quota. Patientez.
Codex 周额度已用完，请重置后交接。|Quota hebdomadaire de Codex épuisé. Reprenez après la remise à zéro.
Codex 额度已用完，请重置后交接。|Quota de Codex épuisé. Reprenez après la remise à zéro.
Claude 剩余额度估计为零，已暂停。请核对额度或等重置。|Quota de Claude estimé à zéro, pause. Vérifiez-le ou attendez la remise à zéro.
双方偏低，请确认是否继续|les deux sont bas, confirmez
调用 Codex 需确认付费|Codex : accord payant requis
请输入 1 到 2400 字的任务。|Entrez une tâche de 1 à 2400 caractères.
文献检索需要公开关键词和 Gemini 汇报授权。|La recherche demande des mots-clés publics et l'accord pour le rapport de Gemini.
资料过长，请缩小范围或改用智能摘录。|Sources trop longues. Réduisez-les ou utilisez les extraits.
回复为空、过长或顺序异常，未继续派单。|Réponse vide, trop longue ou dans le désordre. Arrêt ici.
汇报缺少来源或出现检索以外的链接，已暂停。请对照 Claude 的检索记录。|Le rapport manque de sources ou cite des liens hors recherche, pause. Comparez avec les notes de Claude.
没认出一道完整的题，已暂停。续接会重新出题并计费。|Aucune question complète, pause. Reprendre en écrit d'autres et coûte à nouveau.
Windows 无法保护或解锁记录，请检查当前账户。|Windows ne peut pas chiffrer ou ouvrir la trace. Vérifiez le compte actuel.
本地记录异常，请检查。|La trace locale est abîmée. Vérifiez-la.
请填写完整的 API 密钥，不含空格或换行。|Entrez la clé API complète, sans espace ni retour à la ligne.
已停止，未继续派单。|Arrêté. Rien d'autre n'est parti.
Claude 检索未返回完整结果，已暂停。|Recherche de Claude incomplète, pause.
未核对到 Claude 搜索返回的引用链接，已暂停。请检查搜索权限或关键词。|Aucun lien cité dans la recherche de Claude, pause. Vérifiez l'accès ou les mots-clés.
缺少官方 API 密钥。|La clé API officielle manque.
回复超出容量，已停止。|Réponse trop grande, arrêt.
缺少费用预留。|Aucun budget réservé.
回复超过 2400 字，已停止转发。|Réponse de plus de 2400 caractères. Elle n'est pas transmise.
Muse 账本写入失败，已暂停。|Compte de Muse impossible à écrire, pause.
Muse 账本异常，已暂停。|Compte de Muse abîmé, pause.
Muse 剩余预算不足以预留本次费用，已暂停。|Le budget restant de Muse ne couvre pas cette étape, pause.
PDF 超过 64 MB，请先拆分。|Le PDF dépasse 64 Mo. Découpez-le d'abord.
页码请填 3 或 3-12，留空表示全部。|Entrez 3 ou 3-12. Vide pour tout lire.
请检查页码范围。|Vérifiez les pages.
PDF 处理超时，请减少页数。|Le PDF prend trop de temps. Prenez moins de pages.
PDF 读取失败，请检查文件或减少页数。|PDF illisible. Vérifiez le fichier ou prenez moins de pages.
没有可用文字 请检查 OCR 设置。|Aucun texte. Vérifiez le réglage OCR.
资料过大，请缩小范围。|Source trop grande. Réduisez-la.
请粘贴 Notion 页面或数据库的链接或 ID。|Collez un lien ou un ID de page ou de base Notion.
请在接口设置中保存 Notion 只读连接密钥。|Enregistrez d'abord une clé Notion en lecture seule dans Comptes.
Notion 内容层级过多，请选择更小的页面。|Cette page Notion a trop de niveaux. Choisissez-en une plus petite.
数据库含多个数据源或没有可读源，请选「数据源」并填指定源 ID。|La base a plusieurs sources ou aucune lisible. Choisissez Source de données et entrez son ID.
未找到可读文字，请检查类型和授权。|Aucun texte lisible. Vérifiez le type et l'accès.
内容超过 50 万字，请缩小资料范围。|Plus de 500 000 caractères. Réduisez la source.
只在本单读取。PDF 留空读全部，最多 80 页。Notion 请先在接口设置保存只读密钥。|Pour cette tâche seulement. Vide lit tout, 80 pages au plus. Notion demande une clé de lecture dans Comptes.
仅确认派单后联网。Claude 搜索公开文献，Gemini 汇报，Muse 记录。请勿填私人信息。|En ligne seulement après votre accord. Claude cherche des articles publics. Pas de données privées.
先填任务，再选资料。这里会展示按任务关键词筛选的原文和出处。|Écrivez la tâche, puis choisissez les sources. Les extraits et leur origine s'affichent ici.
全文仅给指定人，最多 5 万字。任务修改后会重新选段。关闭窗口清空未提交资料。|Le texte complet va à une personne, 50 000 caractères max. Fermer efface les sources non envoyées.
检查仅确认本地状态，API 权限以实际调用为准。|Vérifie l'état local. L'accès API se voit à l'usage.
授权过程在官方登录窗口完成|Connexion dans la fenêtre officielle
通过官方接口协作，独立于桌面聊天。Muse 必需，Gemini 可选。小屋不会自动绑定或购买套餐。|API officielles, à part des discussions de bureau. Muse est requis, Gemini facultatif. Rien n'est acheté.
还没有团队记录。|Aucun historique d'équipe.
检查失败，请重新配置|Échec de la vérification. Refaites le réglage
需要登录 Claude Code|Connectez-vous à Claude Code
请使用 Claude 订阅登录|Connectez-vous avec un forfait Claude
需要使用 ChatGPT 登录|Connectez-vous avec ChatGPT
登录检查失败|Échec de la vérification de connexion
请暂停并交接，重置后继续|Mettez en pause et passez le relais jusqu'à la remise à zéro
每周额度已用完|Quota hebdomadaire épuisé
请暂停并交接|pause et relais
Muse 写好了这周的小屋周报|Muse a fini le bilan de la semaine
Muse 写好了上周的小屋周报|Muse a fini le bilan de la semaine passée
今天的存档没备份成功，点开看原因|La sauvegarde du jour a échoué. Voir pourquoi
一幅拼图拼完了，点开看看|Un puzzle est fini. Venez voir
有新书上架，点开看看|Un nouveau livre sur l'étagère
今晚有新一集|Nouvel épisode ce soir
最后一分钟|dernière minute
Muse 贴了今天的早报|Muse a affiché les nouvelles du matin
查看小屋生活日志|Ouvrir le journal de vie
他们正在聚会，稍后再碰杯吧|Ils sont en rencontre. Réessayez plus tard
陪读中，到点了再碰杯|Étude en cours. Réessayez à la fin
两杯咖啡，沙发上见！|Deux cafés, rendez-vous sur le canapé !
咖啡机有人用，稍等一会儿|La cafetière est prise. Un instant
等 Claude 和 Codex 都空闲时再碰杯|Réessayez quand Claude et Codex seront libres
陪读中，到点了再一起玩|Étude en cours. Jouez à la fin
这个位置有人了，换个活动吧|Cette place est prise. Essayez autre chose
正在忙，空闲后再来吧|Occupé. Réessayez plus tard
正在工作，空闲后再来吧|Au travail. Réessayez plus tard
请在原窗口确认或拒绝|Acceptez ou refusez dans la fenêtre d'origine
这是预览，稍后回到实际状态|Aperçu. L'état réel revient bientôt
快上课了，先核对一下课表。|Cours bientôt. Regardez l'horaire.
上课时间，小屋放轻动作，陪你看书。|C'est l'heure du cours. Le cottage reste calme.
今天有学习安排，看看书和便签。|Jour d'étude. Relisez vos livres et vos notes.
窗外有些冷或在下雨，来杯热咖啡吧。|Froid ou pluie dehors. Un café chaud ?
天气暖和，给绿植浇点水。|Il fait doux. Arrosez les plantes.
夜深了，去窗边看看河上的灯。|Il est tard. Regardez les lumières sur la rivière.
课间留点空，喝杯咖啡，陪猫玩一会儿。|Faites une pause, prenez un café, jouez avec le chat.
天气每 15 分钟更新|Météo actualisée toutes les 15 minutes
获取失败，5 分钟后重试|Échec, nouvel essai dans 5 minutes
导入方法见《更新小屋日程》|pour importer, voir 更新小屋日程.md
房间里的家具和墙上的东西都能点，右键小人有更多。工作和待确认优先。|Cliquez sur les meubles et les murs. Clic droit sur un résident pour plus. Le travail d'abord.
打开小屋对话   ›|Ouvrir la discussion   ›
选好人，点活动就开始。三人及以上还可以预约。|Choisissez qui, puis une activité. À trois ou plus, on peut aussi prévoir.
再点一位伙伴，或选「四人一起」。|Choisissez une autre personne, ou Tous les 4.
也可以先约好，约十分钟后再聚。|Ou prévoyez-le pour dans dix minutes environ.
选好搭档和活动，就能看到他们的对话。|Choisissez qui et quoi, la discussion s'affiche ici.
空闲时也会随机开始。|Elles commencent aussi toutes seules.
要不要叫上大家？|On invite tout le monde ?
聚会进行中，真实工作和待确认随时优先。|Rencontre en cours. Le travail et les accords passent d'abord.
按需生成，聊完释放显存。只记小屋对白。|Généré à la demande, puis la mémoire GPU est libérée.
原创台词模式，不运行模型。|Dialogues fournis. Aucun modèle ne tourne.
正在本机生成对白，稍等几秒…|Écriture du dialogue sur ce PC…
记忆、约定或日志保存失败，请检查磁盘。|Souvenirs, projets ou journal non enregistrés. Vérifiez le disque.
本次未能保存，检查目录权限。|Non enregistré. Vérifiez les droits du dossier.
今天还没有聚会记录。|Aucune rencontre aujourd'hui.
聚会结束后，会在这里留下每个人的原话。|Chaque rencontre laisse ici sa conversation.
新记录标明发起方式，旧记录只显示参与者。|Les nouvelles entrées disent qui a commencé.
日志保存失败，请检查磁盘。|Journal non enregistré. Vérifiez le disque.
记录来自小屋里的对话。|D'une discussion au cottage.
这段对话提前结束，未写入角色记忆。|Cette discussion a fini trop tôt pour être retenue.
上方保留当初的邀请和答复。|L'invitation et la réponse d'origine restent ci-dessus.
离线的小人可以来客串，卡片仍显示真实状态。|Les résidents hors ligne peuvent venir. Leur fiche reste exacte.
只邀请在线且空闲的小人。|Invite seulement ceux qui sont en ligne et libres.
优先用 4B，显存或内存不够时改用 1.7B。|4B en priorité, 1.7B si la mémoire manque.
固定用小模型，更省资源，对白会差一些。|Toujours le petit modèle. Plus léger, dialogue plus simple.
用 4B，显存或内存不够时仍会改用 1.7B。|Utilise 4B, et 1.7B si la mémoire manque.
只用原创台词，不运行模型。|Dialogues fournis seulement. Aucun modèle.
自动聚会已关，最小化后也不会自己开始。|Rencontres coupées, même en réduit.
不会自己开始，约定也要手动赴约。|Rien ne démarre seul. Lancez les projets à la main.
本地模型已关，后台使用原创台词。|Modèle local coupé. Dialogues fournis.
条件够才用 4B，每十分钟最多一次，其余用原创台词。|4B une fois par dix minutes, sinon dialogues fournis.
用 1.7B，每十分钟最多一次，其余用原创台词。|1.7B une fois par dix minutes, sinon dialogues fournis.
聚会和赴约照常，只用原创台词，不加载模型。|Les rencontres continuent avec les dialogues fournis.
最小化后暂停活动，恢复窗口时优先补约。|Pause en réduit. Les projets manqués passent d'abord ensuite.
节能避让（电池、全屏、显卡忙）始终有效。|S'efface sur batterie, en plein écran ou GPU occupé.
到点自动相聚，忙完再赴约。点「现在去」可提前开场。|Ils se retrouvent à l'heure ou après le travail. Lancer avance le départ.
自动聚会已关。点「现在去」仍可手动赴约。|Rencontres coupées. Lancer fonctionne encore.
等他们说好一起做一件事。|En attente d'un projet commun.
只安排小屋里的活动，不会写入你的日历。|Activités du cottage seulement. Votre agenda ne change pas.
约定保存失败，请检查磁盘。|Projets non enregistrés. Vérifiez le disque.
先等当前活动、提醒或课程结束，约定会保留。|Attendez la fin de l'activité ou du cours. Le projet est gardé.
等一次完整的 AI 聚会，留下第一则回忆。|La première rencontre complète laisse un souvenir ici.
已固定，点一下恢复自动收回|Fixé. Cliquez pour replier seul
到点了，点开手动赴约|maintenant, ouvrez pour lancer
到点了，等他们有空|maintenant, on attend qu'ils soient libres
已有待交接任务|Tâche inachevée
新任务将替换未完成的交接。仍要新建吗？|Une nouvelle tâche remplace le relais inachevé. Commencer quand même ?
确认本次协作|Confirmer cette tâche
确认使用付费额度|Confirmer les crédits payants
任务中提到了 Gemini|La tâche mentionne Gemini
Muse 费用提醒|Avis de budget de Muse
删除记录|Effacer la trace
选择本单 PDF|Choisir un PDF pour cette tâche
移除密钥|Retirer la clé
取消这次约定？|Annuler ce projet ?
保留原来的对话和记忆，取消这一次赴约。|La discussion et les souvenirs restent. Seul ce projet est annulé.
清空这本记忆？|Effacer ces souvenirs ?
保存失败|Non enregistré
未清空记忆。请检查磁盘。|Souvenirs non effacés. Vérifiez le disque.
记下了，以后不聊这个 · 撤回|Noté, sujet écarté · Annuler
记下了，这几句不再说 · 撤回|Noté, répliques écartées · Annuler
没存上，过一会儿再试 · 撤回|Non enregistré, réessayez · Annuler
缓存是反复读取的上下文，所以合计会很大。Claude 的数已经算上帮手。|Le cache est du contexte relu, les totaux paraissent donc élevés. Claude inclut les assistants.
这一单还没有用量。每做完一步记一次，以前的旧任务没有记。|Pas encore d'usage pour cette tâche. Chaque étape finie ajoute une entrée.
数字都是 token，AI 按它计字。输入是读的，输出是写的。|Les chiffres sont des jetons, l'unité de texte des IA. Entrée : ce qu'elle lit. Sortie : ce qu'elle écrit.
复用是读过的内容再用一遍，便宜很多。新读是头一次读。|Réutilisé : texte déjà lu, bien moins cher. Nouveau : lu pour la première fois.
写着 — 的，是对方没把数字给全。|Un tiret (—) signifie que le service n'a pas donné ce chiffre.
Codex 和 Claude 用的是订阅，从这里看不出一单占了额度的百分之几。|Codex et Claude utilisent vos forfaits, la part du quota prise par la tâche n'est donc pas visible ici.
Gemini 和 Muse 按量收费，这里按 1 美元 = £0.80 估算。Gemini 有免费额度，实际可能不收钱。|Gemini et Muse facturent à l'usage, estimé ici à $1 = £0.80. Gemini a un palier gratuit, le coût réel peut donc être nul.
预留是对方没给用量，先按最多的算，不等于已经扣了。费用不清楚是连最多多少也没法算。|Réservé : l'usage n'est pas arrivé et le maximum est compté, sans être forcément facturé. À préciser : même le maximum est inconnu.
""") | lines("""
一|Lu
二|Ma
三|Me
四|Je
五|Ve
六|Sa
日|Di
你|Vous
在忙|au travail
不在|absent
在等你处理请求|vous attend
配色|Thème
枫糖|Érable
潮汐|Marée
莓果|Baies
松林|Pin
绿萝|Pothos
书柜|Étagère
暖灯|Lampe
鱼缸|Bocal
花瓶|Vase
茶几|Table
留白|Vide
6 个安全摆位|6 places
自主生活|Leurs idées
保存失败，原布置已保留|Non enregistré. L'ancien décor est gardé.
已保存，大小窗都已换装|Enregistré. Les deux fenêtres sont à jour.
拖动绿框交换摆件，或先选下方物件再点绿框。|Faites glisser un cadre vert pour échanger, ou choisissez un objet puis un cadre.
当前布置|Décor actuel
预览中  /  未保存|Aperçu  /  non enregistré
窗边放鱼缸会喂鱼，放花草会浇水。|Près de la fenêtre, les poissons sont nourris et les plantes arrosées.
四位伙伴  /  六段关系|Quatre amis  /  six liens
每对取最近 40 场完整活动|Les 40 dernières rencontres de chaque duo
熟悉|Proximité
默契|Complicité
信任|Confiance
最近一起做了什么|La dernière fois
等第一次碰面|Pas encore vus
知心好友|Amis proches
默契搭档|Bonne équipe
老朋友|Vieux amis
刚认识|Nouveaux amis
初见|À peine connus
保存失败，会在下次聚会重试。|Non enregistré. Nouvel essai après la prochaine rencontre.
聊天增进熟悉，游戏和拼图培养默契，守约和为伙伴做准备增加信任。|Parler rapproche, jeux et puzzles créent la complicité, projets tenus et petits services la confiance.
奇遇正在上演，等它结束再试。|Une découverte est en cours. Réessayez après.
已有聚会，等这场结束再试。|Une rencontre est en cours. Réessayez après.
你发起的活动|Lancé par vous
空闲时主动准备|Leurs propres idées
各自活动中|Chacun fait ce qu'il veut
主动准备已暂停，仍然可以手动发起。|Leurs idées sont en pause. Vous pouvez en lancer une ci-dessous.
有提醒、预览或额度限制，暂缓发起活动。|En pause : alerte, aperçu ou quota.
空闲时的想法|Idée
先留些时间给日常聊天和约定。|On garde du temps pour discuter et pour les projets.
两人以上有空才能开始。中途忙起来会停下，完成后才会记入关系。|Il faut deux résidents libres ou plus. Le travail interrompt. Seules les rencontres finies comptent.
合拼河岸拼图|Puzzle du fleuve
筹备电影夜|Soirée film
给伙伴送咖啡|Un café pour un ami
沿用原来的聚会间隔和模型设置，不额外启动推理。|Suit vos réglages de rencontres et de modèle. Aucun calcul en plus.
最近完成|Derniers finis
生活日志  ›|Journal  ›
完成一次主动准备后，记录会出现在这里。|Les rencontres finies apparaissent ici.
咖啡时间|Pause café
河岸拼图|Puzzle du fleuve
沙发影院|Ciné canapé
忙完来杯热的|Une boisson chaude après le travail
先从四个角拼起|Les coins d'abord
天黑后更想看电影|Mieux à la nuit tombée
从咖啡机到沙发|De la machine à café au canapé
从唱片柜到沙发|Des disques au canapé
磨豆冲泡|Moudre le café
把咖啡送到沙发|Servir le café
去唱片柜|Aller à l'étagère
取出拼图盒|Sortir le puzzle
把拼图带到桌边|L'apporter à la table
拼出码头|Assembler le quai
挑选影片|Choisir un film
带回放映碟|Apporter le disque
有人刚忙完，送杯咖啡|Quelqu'un vient de finir, un café s'impose
天黑了，放一场电影|Il fait nuit, place au film
天凉或刚起床，喝点热的|Il fait froid ou on se lève : une boisson chaude
一起动手拼出窗外的河岸|Assembler la rive vue de la fenêtre
给伙伴留一杯咖啡|Garder un café pour un ami
在沙发上看一场电影|Voir un film sur le canapé
奇遇图鉴  ›|Découvertes  ›
图鉴|Collection
额度已用完，暂停奇遇|Quota épuisé, découvertes en pause
等这段聊天结束后再来吧|Réessayez après cette discussion
先退出动作预览，再来一次|Quittez d'abord l'aperçu
陪读中，到点了再来|Étude en cours. Réessayez à la fin
你正坐在客厅，起身后再来|Vous êtes au salon. Levez-vous d'abord
等处理完待确认事项再来吧|Traitez d'abord la demande en attente
回到当前奇遇|Retour à l'histoire en cours
随机选个结局|Fin au hasard
选个结局|Choisir une fin
尚未遇见|Pas encore vue
稀有|Rare
关上图鉴也会自动继续|Elle continue si vous fermez ceci
静静看一会儿，故事会自己继续。|Regardez. L'histoire avance toute seule.
结局未解锁|Fin verrouillée
码头边的小故事|Petites histoires du quai
故事会在窗景旁出现。点下面的邮票看线索和已经遇见的结局。|Elles apparaissent à la fenêtre. Cliquez sur un timbre pour voir indices et fins.
不会响铃、弹窗，也不会打断正在工作的角色。|Ni son ni fenêtre surgissante, et personne n'est dérangé au travail.
有工作提醒或正在预览，奇遇已暂停。|En pause : alerte de travail ou aperçu.
课堂期间不自动开启新故事。|Pas de nouvelle histoire pendant les cours.
陪读中或你正坐在客厅，奇遇先等等。|En attente pendant l'étude ou au salon.
最近记录|Récent
保存在这台电脑上|Gardé sur ce PC
本次保存失败，请检查文件权限|Non enregistré. Vérifiez les droits
未遇见|Pas vue
稀有奇遇|Rareté
第一段故事结束后，会在这里留下纪念。|Votre première histoire finie sera gardée ici.
剧情|Récit
混合|Mixte
安静|Calme
互动|Interactif
全部自动上演|Toutes avancent seules
大多自动上演，偶尔请你挑结局|Le plus souvent seules, parfois à vous de choisir
每次都能选，不操作也会继续|Vous pouvez toujours choisir, ou regarder
频率|Rythme
仅手动触发|À la main
约 15–25 分钟|Toutes les 15–25 min
约 5–10 分钟|Toutes les 5–10 min
约 1–3 分钟|Toutes les 1–3 min
仅在小屋可见时计时。点窗景仍可打开日程，按 Esc 收起图鉴。|Compte seulement si le cottage est visible. La fenêtre ouvre toujours l'agenda. Échap ferme.
看团队成品和验收清单，也能自己放书|Résultats, contrôles et vos livres
把书拆成问答卡，到该复习那天提醒你|Des cartes tirées de vos livres, à revoir
每晚一集短剧，看简介，也能重温|Un court épisode chaque soir, à revoir
你的小人进屋坐下，和他们说话|Asseyez-vous et parlez avec eux
看拼到第几块了，也能叫他们来拼|Voir le puzzle, ou les faire avancer
选 15 到 45 分钟，他们陪你看书|15 à 45 minutes, ils lisent avec vous
每天浇一次水，长满了能采来泡茶|À arroser, puis à cueillir pour le thé
每次合照留一张，配一句当时的话|Chaque photo, avec une phrase
贴张便条，小人看到会走过去回|Laissez un mot, on viendra répondre
周日晚上，Muse 写好这周的小结|Le résumé de Muse, le dimanche soir
存档每天自动打包，也能马上备份|Copie chaque jour, ou tout de suite
一起拼的拼图|Puzzle
窗台的薄荷|Menthe
都看过了|Tout est vu
没看过|Nouveau
‹ 上一页|‹ Préc.
下一页 ›|Suiv. ›
每天第一次打开小屋时自动留一份|Une copie par jour, à l'ouverture
正在备份…|Copie en cours…
还没有备份。|Pas encore de copie.
关掉再打开小屋，或点下面的「立即备份」。|Rouvrez le cottage, ou choisissez « Sauver » ci-dessous.
包含记忆、日程和书架。新备份排除密钥、用量历史和任务交接。|Souvenirs, agenda, livres. Sans clés, historique d'usage ni reprises.
打开存档文件夹|Dossier de données
清理旧交接|Vider les reprises
退回旧版本…|Revenir…
要恢复时：先关掉小屋，把某一份里的文件解压到存档文件夹，覆盖同名的就行。|Pour restaurer : fermez le cottage, décompressez une copie dans le dossier de données et remplacez les fichiers.
备份里大多是明文，请勿公开。书架加了密，只有这台电脑上你的账户能打开。旧版备份可能还留着加密的任务交接。|Presque tout est en texte lisible, gardez ces copies pour vous. Les livres sont chiffrés pour votre compte sur ce PC. D'anciennes copies peuvent contenir une reprise chiffrée.
对新版不满意，可以点「退回旧版本」，会再问你一次，现在这版也会先留好。|La nouvelle version ne vous plaît pas ? Choisissez « Revenir ». On vous demande d'abord, et cette version est gardée.
从所有旧版小屋备份中移除协作交接副本？|Retirer les reprises de toutes les anciennes copies ?
这会永久移除各份备份中的 last.bin，可能涉及不同任务。当前任务、书架和其他备份内容不变。|Cela supprime last.bin de chaque copie pour toujours et peut toucher plusieurs tâches. La tâche en cours, les livres et le reste des copies ne changent pas.
正在清理旧交接…|Nettoyage des anciennes reprises…
清理中断，请检查备份。已完成的清理不会撤销。|Nettoyage interrompu. Vérifiez les copies. Ce qui est déjà vidé le reste.
清理未完成，请核对备份。|Nettoyage non terminé. Vérifiez les copies.
打不开文件夹。|Impossible d'ouvrir le dossier.
打开退回工具？|Ouvrir l'outil de retour ?
会弹出一个小窗口，让你选全部退回，还是只退程序、保留新的记忆。选了才会动。|Une petite fenêtre permet de tout ramener, ou seulement le programme en gardant les souvenirs récents. Rien ne change avant votre choix.
打不开退回工具。|Impossible d'ouvrir l'outil de retour.
备份文件夹是链接|le dossier de copie est un lien
备份过大或含重名条目|la copie est trop grande ou contient des doublons
写出来的备份和存档对不上|la copie ne correspond pas aux données
没有写入权限|pas de droit d'écriture
磁盘满了|le disque est plein
等一下就有人来看|Quelqu'un va venir le lire
大家都在忙，便条先留着|Tous sont occupés. Le mot attendra
先写点什么，再贴上去。|Écrivez d'abord quelque chose.
没存上，过一会儿再试一次。|Non enregistré. Réessayez plus tard.
刚才没存上，正在重试。|Non enregistré, nouvel essai.
刚才没存上，正在重试|Non enregistré, nouvel essai
写一句，他们空了就来看|Écrivez une ligne, ils la liront une fois libres
小人会走到秘书室看便条，再回你一两句。|Quelqu'un ira au bureau, le lira et répondra.
板上还空着|Rien pour l'instant
随便写点什么，今天过得怎么样也行。|Écrivez ce que vous voulez, même juste votre journée.
‹ 较新|‹ Récents
较早 ›|Anciens ›
早报|Matin
确定撕掉|Arracher
本地聊天关着|La discussion locale est coupée
没找到本地模型|Aucun modèle local trouvé
电脑在用电池|Sur batterie
有程序在全屏|Un programme est en plein écran
内存不够|Pas assez de mémoire
显卡正忙|Le GPU est occupé
这句没写好|Cette phrase était ratée
小屋最小化了|Le cottage est réduit
本地模型没回应|Le modèle local n'a pas répondu
大家先散了，各自回去看书|Tout le monde va lire
陪读结束|Étude finie
还不到一分钟，这次没记。|Moins d'une minute, non compté.
到点任务栏会闪一下|La barre des tâches clignote à la fin
到点会响一次|Un son à la fin
再来一段|Encore
开始以后，小人各自回书房看书，不聚会也不打扰你。|Une fois lancé, chacun lit dans sa chambre. Pas de rencontre, pas d'interruption.
看多久|Durée
日程里暂时没有课和任务，自己写就行|Ni cours ni tâche. Écrivez le vôtre
标题藏起来了，自己写就行|Titres masqués. Écrivez le vôtre
自己写|Le vôtre
大家都回书房看书了。关掉这个窗口也照样计时。|Tout le monde lit. Le temps court même si vous fermez cette fenêtre.
确定结束|Arrêter
接着看|Continuer
黑|Noir
深棕|Brun
栗|Châtain
亚麻|Blond
灰|Gris
酒红|Bordeaux
鹅黄|Jaune
藏青|Marine
奶白|Crème
松绿|Vert
粉|Rose
先写一句再说。|Écrivez d'abord une ligne.
你已经起身了，想回来随时坐下|Vous vous êtes levé. Revenez quand vous voulez
先自己坐会儿，看看河景|Vous seul pour l'instant. Profitez du fleuve
再坐一会儿|Se rasseoir
想说什么都行|Dites ce que vous voulez
叫名字就由那位来答，不叫就看谁先接话。|Donnez un nom, ou laissez répondre qui veut.
‹ 更早|‹ Anciens
更新 ›|Récents ›
说|Dire
一起做|Ensemble
看一集连载|Voir un épisode
关掉窗口也算起身。说过的话会留着，下次还能翻到。|Fermer la fenêtre, c'est se lever. Vos paroles sont gardées.
话先记着，看完书再聊。|C'est noté. On en parle après l'étude.
没人空着，话先记下了。他们来了会接。|Personne n'est libre. Ils répondront en arrivant.
他们正玩着，想说什么照样说。|Ils jouent. Vous pouvez quand même parler.
回车就能说。十分钟没动静，大家会散。|Entrée pour parler. Après dix minutes de silence, tout le monde s'en va.
选了就换上，下次坐下还是这一身。|Visible tout de suite, et gardé.
陪读中，大家在看书|Étude, tout le monde lit
陪读中，到点了再一起玩。|Étude en cours. On jouera après.
他们正在聚会，散了再来。|Ils sont en rencontre. Réessayez plus tard.
得有两位空着才行，等他们忙完吧。|Il faut d'abord que deux d'entre eux soient libres.
主人想一起|Vous voulez participer
刚插下的小枝|une bouture
冒新芽了|premières pousses
小苗|un jeune plant
长开了|elle s'étale
满满一盆|un pot bien plein
可以采了|prête à cueillir
伦敦的夜|Londres la nuit
窗边的猫|Le chat à la fenêtre
泰晤士河上的渡船|Le bac sur la Tamise
屋顶花园|Jardin sur le toit
雪天的轻轨|Le DLR sous la neige
格林尼治的傍晚|Greenwich au crépuscule
最后几块拼上才看清，栏杆边站着四个人。|Les dernières pièces montrent quatre personnes à la rambarde.
最后几块是一只知更鸟，猫一直盯着它。|Les dernières pièces forment un rouge-gorge. Le chat le guettait.
最后几块里探出一只海豹。|Un phoque apparaît dans les dernières pièces.
花箱底下睡着一只狐狸。|Un renard dormait sous la jardinière.
高架桥底下堆了一个雪人。|Il y avait un bonhomme de neige sous le viaduc.
山坡上有一只小鹿。|Il y avait un petit cerf sur la colline.
先等他们这一场聚完。|Attendez la fin de cette rencontre.
大家正在陪读，读完再来。|Étude en cours. Réessayez à la fin.
他们一起做的，都留在这儿|Tout ce qu'ils ont fait ensemble
这就去准备。|On se prépare.
这就去站好。|On prend place.
主人请大家拼图|Vous avez proposé un puzzle
拼一会儿|Avancer
拼完了|Fini
正在拼|En cours
还没拼到|Pas encore
还没开始。下次他们一起拼图，就从四个角拼起。|Pas commencé. La prochaine fois, ils commenceront par les coins.
回到茶几上|Puzzle en cours
长成了。下次他们喝咖啡，会先采一把泡茶。|Bien poussée. Au prochain café, ils en cueilleront pour le thé.
今天浇过了|Déjà arrosée
浇水|Arroser
摘了薄荷，泡一壶茶|De la menthe pour une théière
采来泡茶|Cueillir
最近一周谁浇了水|Arrosée par
长到「可以采了」，他们就会采一把泡茶，剪回小苗再长。|Une fois prête, ils en cueillent pour le thé et elle repousse.
小人浇花的时候会顺手给它浇一点。几天没人管会蔫，不会死。|Ils l'arrosent avec les autres plantes. Elle peut faner, mais ne meurt jamais.
今天已经浇过了。|Déjà arrosée aujourd'hui.
浇好了。|C'est arrosé.
拍一张|Prendre une photo
还没有合照。他们拍了，就会贴在这里。|Pas encore de photo. Les nouvelles viendront ici.
‹ 新一点|‹ Récentes
早一点 ›|Anciennes ›
抽问题|quiz
这次的记录没存上，请检查磁盘空间。|Non enregistré. Vérifiez l'espace disque.
这本书删了，这一轮先停。|Ce livre est effacé, la série s'arrête.
练过的卡会隔 1、3、7、14、30 天再来问一次。|Les cartes reviennent après 1, 3, 7, 14 et 30 jours.
今天该复习|À revoir
开始|Lancer
去挑|Choisir
挑一本书|Choisir un livre
把书里的「词：解释」和问答拆成卡，马上能练。免费。|Fait des cartes avec les définitions et questions d'un livre. Gratuit.
只练常错|Cartes ratées
还没有常错的卡。|Aucune carte ratée.
想要更难的题|Plus difficile
请 Claude 看着书出题，Codex 再逐题追问。最多 2 次请求，会用套餐额度，每次都先问你，你同意才开始。|Claude écrit des questions sur un livre, Codex relance. 2 demandes au plus sur votre quota. On vous demande toujours avant.
去出题|Préparer
卡片和记录只加密存在这台电脑上。|Cartes et résultats chiffrés, sur ce PC seulement.
书架还空着。团队做完一单会自动上架，也可以自己放一份笔记或课件。|Pas encore de livre. Les tâches d'équipe finies viendront ici, ou ajoutez vos notes et supports.
去书架放一本|Ajouter un livre
没拆出现成的卡|aucune carte prête
请 Claude 出题|Demander à Claude
练习|Réviser
‹ 回首页|‹ Accueil
回首页|Accueil
「请 Claude 出题」会用团队额度，另外确认。其余都免费。|« Demander à Claude » utilise votre quota et demande avant. Le reste est gratuit.
《这本书》|Ce livre
没有拆出现成的卡。|Aucune carte prête trouvée.
免费拆卡只认两种写法。一种是加粗的词后面跟着解释，另一种是先写「问：」、下一行写「答：」。这本书里没有。|Les cartes gratuites demandent l'un de ces formats : un terme en gras suivi de son sens, ou une ligne en 问： puis une en 答：. Ce livre n'a ni l'un ni l'autre.
可以请 Claude 看着这本书出题，Codex 再追问。最多 2 次请求，会用套餐额度，先确认再开始。|Claude peut écrire des questions sur ce livre et Codex relancer. 2 demandes au plus sur votre quota, après votre accord.
请 Claude 出题、Codex 追问|Demander à Claude et Codex
换一本|Autre livre
再来一次|Encore
新卡|Nouvelle carte
先在心里答一遍。|Répondez d'abord de tête.
出处|Source
Codex 追问|Relance de Codex
Codex 提醒|Remarque de Codex
明天再问|encore demain
这轮末尾再来一次|encore dans cette série
按 1、2、3 自评。|Notez avec 1, 2 ou 3.
空格看答案。|Espace montre la réponse.
这一轮练完了|Série finie
再练没记住的|Cartes ratées
再来一轮|Autre série
模糊|Pas sûr
记得|Je sais
忘了|Oublié
以前的抽问记录打不开，已经另存，从今天重新记。|L'ancien suivi du quiz ne s'ouvre pas. Il est mis de côté, un nouveau commence aujourd'hui.
抽问暂时打不开。|Le quiz ne s'ouvre pas pour le moment.
协作|Équipe
文献|Littérature
辩论|Débat
自己放的|À vous
没有名字|Sans titre
主笔稿|Brouillon
修订稿|Version revue
检索结果|Résultats trouvés
附注|Notes
这本是你自己放进来的，没有协作过程。|Vous l'avez ajouté vous-même, il n'y a donc pas d'étapes.
用到的资料|Sources utilisées
还没有内容，先粘贴或选一个文件。|Rien à garder. Collez un texte ou choisissez un fichier.
文件超过 4 MB，请拆开再放。|Le fichier dépasse 4 Mo. Découpez-le d'abord.
认不出这个文件的文字，请另存为 UTF-8 再试。|Texte illisible. Enregistrez le fichier en UTF-8 et réessayez.
PDF 读取失败，请检查文件。|PDF illisible. Vérifiez le fichier.
成果|Résultat
这份还没存进书架，关掉就没了。要关吗？|Ce texte n'est pas encore dans les livres et sera perdu. Fermer quand même ?
这本书已经不在书架上了。|Ce livre n'est plus sur l'étagère.
新|Neuf
没有找到。换个词试试。|Rien trouvé. Essayez un autre mot.
团队协作每做完一单，会自动收进这里：最终成品、每一步原文、用量和费用都在。|Chaque tâche d'équipe finie est gardée ici : résultat, étapes, usage et coût.
也可以点「放一本书」，把笔记或课件放进来，拿去抽问。|« Ajouter » accepte aussi vos notes ou supports, pour vous interroger ensuite.
只加密存在这台电脑的当前账户里。换电脑前请先导出。|Chiffré pour votre compte sur ce PC. Exportez avant de changer d'ordinateur.
改好了|Renommé
没有用量记录|aucun usage noté
用量和费用|Usage
粘贴文字，或选 .txt、.md、.pdf。不派单，不联网。|Collez un texte, ou un fichier .txt, .md ou .pdf. Rien n'est envoyé.
书名|Titre
选文件…|Fichier…
PDF 页码|Pages
如 2-8，空着读全部，最多 80 页|ex. 2-8. Vide : tout, 80 au plus
已复制这一页。|Page copiée.
导出这本书|Exporter ce livre
没有导出。|Non exporté.
写不进那个位置，换个文件夹再试。|Impossible d'écrire ici. Essayez un autre dossier.
成品|résultat
每一步原文|toutes les étapes
书名不能空着。|Le titre ne peut pas être vide.
没存上，请检查文件夹权限。|Non enregistré. Vérifiez les droits du dossier.
这次没存下来，请检查文件夹权限。|Non enregistré. Vérifiez les droits du dossier.
删了找不回来。它的抽问卡和练习记录也一起删。|C'est définitif. Ses cartes et résultats de quiz sont effacés aussi.
要留一份的话，先点「导出 .md」。|Pour en garder une copie, exportez d'abord.
没删掉，请检查文件夹权限。|Non effacé. Vérifiez les droits du dossier.
所有文件|Tous les fichiers
笔记和课件|Notes et supports
选一份文件|Choisir un fichier
框里已经有内容，换成这个文件吗？|Remplacer le texte présent par ce fichier ?
正在这台电脑上读 PDF，扫描页会慢一点…|Lecture du PDF sur ce PC. Les scans sont plus longs…
打不开这个文件。|Impossible d'ouvrir ce fichier.
已停止读取。|Lecture arrêtée.
没存上，请检查磁盘空间和文件夹权限。|Non enregistré. Vérifiez l'espace disque et les droits.
放好了。可以拿去抽问。|Ajouté. Vous pouvez vous interroger dessus.
先等他们聚完这一场。|Attendez la fin de cette rencontre.
大家正在陪读，读完再看。|Étude en cours. Regardez après.
开场啦，回客厅看。|Ça commence. Rendez-vous au salon.
每晚一集，傍晚五点以后开演|Un épisode par soir, après 17 h
已演完|terminé
还没开始|pas commencé
换成这部|Choisir celle-ci
客厅里正聚着，等这一场结束再放。|Le salon est occupé. Attendez la fin de la rencontre.
演完才算这一集，中途停了下次重来。|Un épisode compte une fois fini. S'il s'arrête, il reprend au début la prochaine fois.
五部都演完了，下一个晚上接着重温。|Les cinq sont finies. Les rediffusions reprennent demain soir.
五部都演完了，每晚挑一集很久没看的。|Les cinq sont finies. Chaque soir, un ancien épisode.
他们有空就会自己开演，也可以现在就放。|Ils le lancent quand ils sont libres, ou lancez-le maintenant.
傍晚五点以后他们会自己开演，也可以现在就放。|Ils le lancent après 17 h, ou lancez-le maintenant.
停着|en pause
在演|en cours
没看|à voir
演完|fini
未放映|Pas encore diffusé
看过，那天的记录没留下来。|Vu, mais rien n'a été noté ce jour-là.
重温|Revoir
太空旅途|Voyage spatial
海边谜案|Mystère en mer
雪夜冒险|Aventure des neiges
海底奇遇|Conte sous-marin
街角喜剧|Comédie de quartier
最慢的一艘货船上，老船长和新来的机修工小满，运着一只不许打开的箱子。|Sur le cargo le plus lent qui soit, un vieux capitaine et un nouveau mécanicien transportent une caisse que nul ne doit ouvrir.
阿岚接手一座旧灯塔。每晚两点十分，海上总有一盏灯跟她打招呼。|Une nouvelle gardienne reprend un vieux phare. Chaque nuit à deux heures dix, une lumière en mer la salue.
末班车开往山顶的雪线站。列车员小樵数来数去，车尾多出了一节。|Le dernier train monte vers les neiges. Le contrôleur compte toujours un wagon de trop.
漂流瓶都会寄到海底邮局。见习邮差小贝收到一封信，地址只写着「最深处」。|Les bouteilles à la mer arrivent dans une poste sous-marine. Une lettre porte pour seule adresse « le plus profond ».
阿圆的面包店夜夜失窃。小偷每次只拿一样，还要留下一张评语。|Une boulangerie est volée chaque nuit. Le voleur ne prend qu'une chose et laisse un avis.
窝在沙发上聊天|Causerie au canapé
这周就记到这儿。|C'est tout pour cette semaine.
写好了，放进柜子里。|Écrit et rangé.
下周日晚上再写一份。|Un autre dimanche soir prochain.
好，这一页归档。|Voilà, page classée.
短剧|Épisodes
这周还没有记录。小人们聚过一场，这里就会开始写。|Rien cette semaine. Le bilan commence après la première rencontre.
‹ 上一周|‹ Précédente
下一周 ›|Suivante ›
已复制|Copié
草稿，周日 18:00 定稿|Brouillon, fini dimanche à 18:00
听到的几句|Entendu
还记下了|Aussi noté
下周|Semaine prochaine
还在写，周日晚上定稿。|En cours d'écriture. Fini dimanche soir.
没露面|pas vu
每天用量|Par jour
上周的周报写好了，在文件柜里。|Le bilan de la semaine dernière est dans le classeur.
上周的小屋周报好了，点文件柜就能看！|Le bilan de la semaine dernière est prêt. Cliquez sur le classeur !
明天就有一个截止，今天先看它。|Une échéance tombe demain, regardez-la aujourd'hui.
最近的截止是明天，留点时间给它！|La prochaine échéance est demain. Gardez-lui du temps !
窗台的薄荷长满了，能摘了。|La menthe de la fenêtre est prête à cueillir.
薄荷今天可以摘了，能泡茶！|La menthe est prête aujourd'hui. C'est l'heure du thé !
小屋刚打开，等几秒再试。|Le cottage vient d'ouvrir. Réessayez dans quelques secondes.
Codex 每周额度用完了，等重置后再聚。|Quota hebdo de Codex épuisé. Les rencontres attendent la remise à zéro.
正在预览动作，等它结束再试。|Un aperçu est en cours. Réessayez après.
团队正在干活，做完再试。|L'équipe travaille. Réessayez après.
先等他们聊完，或点「结束这段」。|Attendez qu'ils finissent, ou choisissez « Finir ».
本地模型已关闭|Modèle local coupé
记下了，以后不聊这个|Noté, sujet écarté
记下了，这几句不再说|Noté, phrases écartées
没存上，过一会儿再试|Non enregistré, réessayez
撤回|Reprendre
准备完成|Préparé
临时散场，稍后再约|Interrompu, à replanifier
保留原来的搭档，有空时优先补约。|Les mêmes, en priorité dès qu'ils sont libres.
已错过，自动聚会关闭时可手动补约。|Manqué. Lancez-le à la main tant que les rencontres sont coupées.
每人保留最近 80 则。新记忆摘自完整对话和赴约现场。|80 chacun au plus, tirés des discussions finies et des projets tenus.
智能模式优先 4B，资源紧张时改用 1.7B 或原创台词。|Auto préfère 4B, puis 1.7B ou les dialogues fournis.
有待处理提醒，稍后再聚。|Quelque chose vous attend d'abord.
这份约定已经结束。|Ce projet est déjà terminé.
这个活动暂不可用。|Impossible pour le moment.
请选择一种准备活动。|Choisissez une activité préparée.
有课或正在喝咖啡，稍后再试。|Cours ou pause café. Réessayez plus tard.
先给快到时间的约定留座。|Un projet va commencer. Il passe d'abord.
暂时约不了这个活动。|Impossible à prévoir pour le moment.
请选择三人或四人。|Choisissez trois ou quatre personnes.
等原来的搭档都有空再赴约。|Attendez que les mêmes soient libres.
等四人都有空再聚，离线角色需要开启客串。|Les quatre doivent être libres. Hors ligne, il faut activer Invités.
等三人都有空再聚，离线角色需要开启客串。|Les trois doivent être libres. Hors ligne, il faut activer Invités.
这对搭档暂时没空，换一组试试。|Ces deux-là sont pris. Essayez un autre duo.
等有两位小人能参加时再聚。|Il faut d'abord deux résidents libres.
请选择不同的搭档。|Choisissez deux personnes différentes.
串门需要一位访客和一位主人。|Une visite demande un invité et un hôte.
先让他们喝完咖啡。|Laissez-les finir leur café.
大家已约好啦，点「约定」就能查看或提前赴约。|C'est prévu. Ouvrez « Projet » pour voir ou lancer plus tôt.
Claude 额度|Quota de Claude
只存在这台电脑上|Reste sur ce PC
Claude 不在电脑上留额度记录，要照官方页面填一次。打开 Claude 的「设置 → 用量」，或在 Claude Code 里输入 /usage。|Claude ne garde aucun quota sur votre PC, recopiez-le une fois. Ouvrez « Paramètres → Utilisation » dans Claude, ou tapez /usage dans Claude Code.
已用|Utilisé
几点重置|Remise à
周几重置|Remise le
小时|h
分|min
没在用就空着。右边填还有多久重置。|Laissez vide si inutilisé. À droite, le temps avant la remise à zéro.
之后按这台电脑上的用量往后估，写成「约」。网页和手机上用掉的算不进来，差得多了就再填一次。|Ensuite, c'est estimé d'après l'usage sur ce PC et marqué ~. Le web et le téléphone ne comptent pas. Si l'écart grandit, saisissez à nouveau.
每周已用填 0 到 100 的数。|Pour la semaine, entrez un nombre de 0 à 100.
选周几，再写几点重置，比如 16:00。|Choisissez le jour et entrez l'heure, par exemple 16:00.
5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。|Pour 5 heures, entrez l'usage et le temps restant. Laissez les trois vides si inutilisé.
没存上，请检查存档文件夹。|Non enregistré. Vérifiez le dossier de données.
记下了，卡片已经更新。|Enregistré. La carte est à jour.
温柔细心，先问清楚再帮忙，会注意到小细节，偶尔轻声打趣。|Doux et soigneux. Demande d'abord, aide ensuite. Remarque les détails et plaisante tout bas.
务实，话少，说做就做，一本正经地开玩笑，输了嘴硬，不说技术术语。|Pratique, parle peu, agit vite. Plaisante sans sourire et n'admet jamais une défaite.
好奇，爱顺着别人的话往下想，偶尔问一个出人意料的小问题。|De nature curieuse. Prolonge les idées des autres et pose parfois une question inattendue.
活泼俏皮的插画师，点子多，爱拉着大家试新鲜事。|Dessine avec entrain, déborde d'idées et pousse tout le monde à essayer du neuf.
""")

ACTS = {k: tuple(v.split("|")) for k, v in table("""
冲咖啡|Fait du café|faire du café;喝咖啡|Prend un café|prendre un café;陪猫玩|Joue avec le chat|voir le chat;浇花|Arrose les plantes|arroser les plantes;喂鱼|Nourrit les poissons|nourrir les poissons;伸懒腰|S'étire|s'étirer;听唱片|Écoute un disque|passer un disque;翻书|Feuillette|feuilleter;看日程|Consulte l'agenda|voir l'agenda;看河景|Regarde la rivière|voir la rivière;观星|Regarde les étoiles|voir les étoiles;写便签|Écrit un mot|écrire un mot;歇一会儿|Se repose|se reposer;看便条|Lit les mots|lire les mots;陪你坐坐|Vous tient compagnie|vous tenir compagnie;看书|Lit|lire
看电影|Regarde un film|voir un film;拼图|Fait un puzzle|faire un puzzle;写卡片|Écrit des cartes|écrire des cartes;玩游戏|Joue|jouer;拍合照|Prend une photo|prendre une photo;串门|En visite|en visite;聊天|Discute|discuter;招待客人|Reçoit|recevoir;走到咖啡机|Va au café|chercher du café;磨豆冲泡|Moud le café|moudre le café;把咖啡送到沙发|Sert le café|servir le café;一起喝咖啡|Prend un café|prendre un café;去唱片柜|Aux disques|voir les disques;取出拼图盒|Sort le puzzle|chercher le puzzle;把拼图带到桌边|Apporte le puzzle|apporter le puzzle;拼出码头|Fait le puzzle|faire le puzzle;走到唱片柜|Aux disques|voir les disques;挑选影片|Choisit un film|choisir un film;带回放映碟|Apporte le film|apporter le film
写文件|Écrit des fichiers|écrire des fichiers;翻资料|Lit des fichiers|lire des fichiers;运行命令|Lance une commande|lancer une commande;上网查资料|Cherche sur le web|chercher sur le web;安排帮手|Guide ses assistants|guider ses assistants;思考|Réfléchit|réfléchir;写回复|Rédige une réponse|répondre;用工具|Utilise un outil|utiliser un outil;等帮手完成|Attend ses assistants|attendre;协调帮手|Dirige ses assistants|diriger ses assistants;操作电脑|Utilise le PC|utiliser le PC;等待任务|Attend une tâche|attendre
""").items()}

RULES = {
    "Claude revision {1}": "Révision {1} de Claude",
    "revision {1}": "révision {1}",
    "Revision no. {1}": "Correction n° {1}",
    "{1} on this PC · {t2}": "{1} sur ce PC · {t2}",
    "Claude finished. Issues {1} → {2}.": "Claude a terminé. Problèmes {1} → {2}.",
    "The check did not improve or found new problems ({1} → {2}). Original kept.": "Le contrôle n'est pas meilleur ou révèle de nouveaux problèmes ({1} → {2}). Original conservé.",
    "{t1} Nothing was sent.": "{t1} Rien n'a été envoyé.",
    "{t1} This revision could not be saved. Copy the result first.": "{t1} Impossible d'enregistrer cette révision. Copiez d'abord le résultat.",
    "Muse's £{1} monthly budget is used up. Paused until next month, London time.": "Le budget mensuel de £{1} de Muse est épuisé. Pause jusqu'au mois prochain, heure de Londres.",
    "Life in {t1}": "La vie à {t1}",
    "{t1} time only": "Heure de {t1} uniquement",
    "{t1} · Preview": "{t1} · Aperçu",
    "Updated {1}": "Actualisé {1}",
    "{1} memory": "{1} de mémoire",
    "Claude quota estimated, checked {d1}": "Quota Claude estimé, vérifié {d1}",
    "Claude quota estimated": "Quota Claude estimé",
    "Waiting for {1} · {t2}. You can stop at any time.": "En attente de {1} · {t2}. Arrêt possible à tout moment.",
    "Up to {n1:request|requests} · Codex max {2} · {t3}": "{n1:appel|appels} max · Codex max {2} · {t3}",
    "Up to {n1:request|requests} · Codex max {2}": "{n1:appel|appels} max · Codex max {2}",
    "{t1} ≤ {2} words": "{t1} ≤ {2} mots",
    "{t1} ≤ {2} chars": "{t1} ≤ {2} car.",
    "{t1} ≥ {2} words": "{t1} ≥ {2} mots",
    "{t1} ≥ {2} chars": "{t1} ≥ {2} car.",
    "2,400 chars": "2400 car.",
    "Revision  {t1}": "Retouche  {t1}",
    "Search off": "Sans recherche",
    "Search on": "Avec recherche",
    "Uses {n1:selected source|selected sources}, not the bookshelf.": "Utilise {n1:source choisie|sources choisies}, pas l'étagère.",
    "{1} argues against. Both open separately.": "{1} est contre. Ouvertures séparées.",
    "{l1} not ready. Nothing was sent. Set it up, then start again.": "{l1} : pas prêt. Rien n'est envoyé. Faites le réglage, puis relancez.",
    "Muse hit the {1}-token output limit, paused. Resume costs again.": "Muse a atteint la limite de {1} jetons, pause. Reprendre coûte à nouveau.",
    "Muse has used 80% of the monthly budget. {t1}": "Muse a utilisé 80 % du budget mensuel. {t1}",
    "Muse's monthly budget is used up, paused. {t1}": "Le budget mensuel de Muse est épuisé, pause. {t1}",
    "Cannot find the {1} command-line program.": "Programme en ligne de commande {1} introuvable.",
    "{1} returned an incomplete result, paused.": "{1} a rendu un résultat incomplet, pause.",
    "{1} timed out, paused.": "{1} a mis trop de temps, pause.",
    "{1} hit a usage limit. Check the quota.": "{1} a atteint une limite d'usage. Vérifiez le quota.",
    "{1} failed (exit code {2}). Check sign-in, version and quota.": "{1} a échoué (code {2}). Vérifiez la connexion, la version et le quota.",
    "{1} returned error {2}. Check the key, access and billing.": "{1} a renvoyé l'erreur {2}. Vérifiez la clé, l'accès et le paiement.",
    "{1}'s reply was incomplete, stopped.": "Réponse de {1} incomplète, arrêt.",
    "{1} request failed. Check the network, sign-in and API version.": "Échec de la demande à {1}. Vérifiez le réseau, la connexion et la version de l'API.",
    "Remove the {1} key from this PC?": "Retirer la clé {1} de ce PC ?",
    "Clears only {1}'s long-term memories. Everyone else's and the last 20 chats stay.": "Efface seulement les souvenirs de {1}. Ceux des autres et les 20 dernières discussions restent.",
    "{1} key removed.": "Clé {1} retirée.",
    "{1} key encrypted and saved.": "Clé {1} chiffrée et enregistrée.",
    "{1}Checks: {t2}.": "{1}Contrôles : {t2}.",
    "Local chat failed {1} times. See error.log": "La discussion locale a échoué {1} fois. Voir error.log",
    "Failed {1} times. See why": "{1} échecs. Voir pourquoi",
    "About every {1} minutes, never during class.": "Toutes les {1} minutes environ, jamais en cours.",
    "Built-in lines   ·   premiere": "Dialogues fournis   ·   première",
    "Built-in lines": "Dialogues fournis",
    "page {1} / {2}": "page {1} / {2}",
    "Peak {1}:00": "Pic {1}:00",
    "Peak {1}": "Pic {1}",
    "Replies: Claude {1}, Codex {2}": "Réponses : Claude {1}, Codex {2}",
    "{t1} tokens": "{t1} jetons",
    "used on {n1:day|days}": "utilisé {n1:jour|jours}",
    "total {t1}": "total {t1}",
    "{1} {t2} quota has reset": "{1} : quota remis à zéro ({t2})",
    "{t1} quota has reset": "Quota remis à zéro ({t1})",
    "0% left this week": "Reste 0 % cette semaine",
    "Approve or decline in the original window   {t1}": "Acceptez ou refusez dans la fenêtre d'origine   {t1}",
    "Go to {1} to respond": "Allez dans {1} pour répondre",
    "{1} saw your note and will reply later": "{1} a vu votre mot et répondra plus tard",
    "{1} left a note: {t2}": "{1} a laissé un mot : {t2}",
    "{1} left a note": "{1} a laissé un mot",
    "{1} replied: {2}": "{1} a répondu : {2}",
    "{1} replied": "{1} a répondu",
    "Muse posted today's briefing: {t1}": "Les nouvelles du matin de Muse : {t1}",
    "{n1:card|cards} to review today": "{n1:carte|cartes} à revoir aujourd'hui",
    "New book: {1}": "Nouveau livre : {1}",
    "Rerun tonight: Ep {1}": "Rediffusion ce soir : ép. {1}",
    "Tonight: Ep {1}": "Ce soir : ép. {1}",
    "Ep {1}": "Ép. {1}",
    "{t1}, Ep {2}": "{t1}, ép. {2}",
    "{1} min left": "reste {1} min",
    "{1} minutes done. Rest for {2}": "{1} minutes faites. Repos de {2}",
    "Your last focus session finished: {1} min": "Votre dernière étude est finie : {1} min",
    "in {1} min": "dans {1} min",
    "Start {1} min": "Lancer {1} min",
    "{1} min": "{1} min",
    "{1}h {2}m": "{1} h {2} min",
    "{1}h": "{1} h",
    "{n1:day|days}": "{n1:jour|jours}",
    "{n1:helper|helpers}": "{n1:assistant|assistants}",
    "{1}:00": "{1}:00",
    "at {1}": "à {1}",
    "until {1}": "jusqu'à {1}",
    "since {1}": "depuis {1}",
    "until {d1}": "jusqu'au {d1}",
    "Out ~{r1}": "Fin ~{r1}",
    "Resets {r1}": "Reprise {r1}",
    "{n1:cost|costs} unclear": "{n1:coût|coûts} à préciser",
    "up to {1} more held": "jusqu'à {1} de plus réservé",
    "up to {1} held": "jusqu'à {1} réservé",
    "{t1} paused": "{t1} en pause",
    "{t1} held": "{t1} réservé",
    "month {t1}": "mois {t1}",
    "{1}% left": "reste {1} %",
    "wind {1}": "vent {1}",
    "Sunrise {1}": "Lever {1}",
    "Sunset {1}": "Coucher {1}",
    "{1} reading": "relevé de {1}",
    "{n1:item|items}": "{n1:élément|éléments}",
    "{n1:source|sources}": "{n1:source|sources}",
    "{1} to come": "{1} à venir",
    "{n1:step|steps} done": "{n1:étape faite|étapes faites}",
    "{n1:task|tasks} back": "{n1:tâche|tâches} avant",
    "Plans  {1}": "Projets  {1}",
    "Agreed {1}": "Convenu {1}",
    "due {1}": "prévu {1}",
    "done {1}": "fait {1}",
    "Done {1}": "Fait {1}",
    "{t1} (preview)": "{t1} (aperçu)",
    "Meetups {t1}": "Rencontres {t1}",
    "Guests {t1}": "Invités {t1}",
    "Model {t1}": "Modèle {t1}",
    "Minimized {t1}": "Réduit {t1}",
    "Off to visit {1}…": "En visite chez {1}…",
    "{t1}, meeting up…": "{t1}, on se retrouve…",
    "Finding a seat for {t1} again…": "Cherche une place pour revoir {t1}…",
    "Finding a seat for {t1}…": "Cherche une place pour {t1}…",
    "Guest · {a1}": "Invité · {a1}",
    "Guest · {t1}": "Invité · {t1}",
    "Waiting for {1}": "Attend {1}",
    "Writing {1}": "Écrit {1}",
    "Reading {1}": "Lit {1}",
    "Helper: {t1}": "Assistant : {t1}",
    "Now: {k1}": "Là : {k1}",
    "Off to {g1}": "Va {g1}",
    "{l1} waiting for you": "{l1} vous attendent",
    "{1} is waiting for you": "{1} vous attend",
    "{n1:call|calls} in total": "{n1:appel|appels} au total",
    "{n1:call|calls}": "{n1:appel|appels}",
    "in {1}": "entrée {1}",
    "out {1}": "sortie {1}",
    "{1} s": "{1} s",
    "reused {1}": "réutilisé {1}",
    "new {1}": "nouveau {1}",
    "kept {1} for reuse": "garde {1} à réutiliser",
    "Selected: {t1}. Click a green frame, or the item again to cancel.": "Choisi : {t1}. Cliquez sur un cadre vert, ou à nouveau sur l'objet pour annuler.",
    "Own ideas  {t1}": "Leurs idées  {t1}",
    "Meetups: {t1}     Minimized: {t2}     Gives way before class and plans": "Rencontres : {t1}     Réduit : {t2}     Cours et projets passent d'abord",
    "Met {1} / {2}    ·    Collected {3} / {4} endings": "Vues {1} / {2}    ·    {3} / {4} fins trouvées",
    "{1} still to see": "encore {1} à voir",
    "Latest: {1}, {2}": "Dernière : {1}, {2}",
    "{n1:copy|copies}, {2}. Keeps two weeks of daily copies and the first of each month.": "{n1:copie|copies}, {2}. On garde deux semaines, et la première de chaque mois.",
    "Backup failed, trying again in ten minutes: {t1}": "Échec de la copie, nouvel essai dans dix minutes : {t1}",
    "Backup failed: {t1}": "Échec de la copie : {t1}",
    "Cleared old handovers from {n1:backup|backups}.": "Anciennes reprises retirées de {n1:copie|copies}.",
    "{1} characters at most. The rest was left out.": "{1} caractères au plus. Le reste n'a pas été gardé.",
    "{1} is walking over": "{1} arrive",
    "{1} is reading it": "{1} lit le mot",
    "{1} is thinking…": "{1} réfléchit…",
    "{1} saw it and will reply later ({t2})": "{1} a vu le mot et répondra plus tard ({t2})",
    "{1} saw it and will reply later": "{1} a vu le mot et répondra plus tard",
    "{1} will come and read it soon": "{1} viendra bientôt le lire",
    "{1} is at a meetup and will come after": "{1} est en rencontre et viendra après",
    "{1} is busy. The note will wait": "{1} travaille. Le mot attendra",
    "{1} is waiting for you. The note will wait": "{1} vous attend. Le mot attendra",
    "{1} is away and will read it later": "{1} est absent et le lira plus tard",
    "{n1:note|notes}": "{n1:mot|mots}",
    "To {t1}": "Pour {t1}",
    "From {1}": "De {1}",
    "Muse's briefing": "Le matin de Muse",
    "{1} min, and it counts.": "{1} min, et ça compte.",
    "{1} minutes done. Rest for {2} first.": "{1} minutes faites. D'abord {2} de pause.",
    "{1} min in all, ends {2}": "{1} min en tout, fin à {2}",
    "{t1} · {2} min left": "{t1} · encore {2} min",
    "With you: {l1}": "Avec vous : {l1}",
    "{1} went back to work.": "{1} est reparti travailler.",
    "{1} went home.": "{1} est rentré.",
    "{1} is not here, still busy.": "{1} n'est pas là, encore du travail.",
    "{1} is not here. Someone else will answer.": "{1} n'est pas là. Quelqu'un d'autre répondra.",
    "{t1}. That was a ready-made reply.": "{t1}. C'était une réponse toute faite.",
    "{t1} is finished and hangs in the lounge.": "{t1} est fini et accroché au salon.",
    "Picked some mint for tea. Pots so far: {1}.": "Menthe cueillie pour le thé. Théières : {1}.",
    "No. {1} · {t2}": "N° {1} · {t2}",
    "No. {1}": "N° {1}",
    "{1} / {2} pieces": "{1} / {2} pièces",
    "Finished {d1} after {n2:session|sessions}.": "Fini {d1} après {n2:séance|séances}.",
    "Last time: {d1}. {l2} added {n3:piece|pieces}.": "La dernière fois : {d1}. {l2} : {n3:pièce posée|pièces posées}.",
    "Day {1} on the sill, picked {2}×": "Jour {1} à la fenêtre, cueillie {2}×",
    "Day {1} on the sill": "Jour {1} à la fenêtre",
    "No water for {n1:day|days}, so it is drooping. Water will bring it back.": "{n1:jour|jours} sans eau, elle fane. Un arrosage la remettra d'aplomb.",
    "With daily water it changes in about {n1:day|days}. It grows faster on days you water it.": "Arrosée chaque jour, elle change dans environ {n1:jour|jours}. Elle pousse plus vite quand vous l'arrosez.",
    "Last picked {d1}, tea by {l2}. It was cut back and grows again.": "Dernière cueillette : {d1}, thé par {l2}. Taillée, elle repousse.",
    "{n1:photo|photos} · page {2} / {3} · keeps 60": "{n1:photo|photos} · page {2} / {3} · 60 au plus",
    "{1} practiced": "{1} révisées",
    "{n1:card|cards} due, {2} per round.": "{n1:carte|cartes} à revoir, {2} par série.",
    "{n1:card|cards} due.": "{n1:carte|cartes} à revoir.",
    "None due today. Next: {d1}, {n2:card|cards}.": "Rien aujourd'hui. Ensuite : {d1}, {n2:carte|cartes}.",
    "{n1:card|cards} forgotten before.": "{n1:carte|cartes} déjà oubliées.",
    "{n1:book|books}, {2} cannot be opened": "{n1:livre|livres}, {2} illisibles",
    "{n1:book|books}": "{n1:livre|livres}",
    "{n1:card|cards}, {2} practiced": "{n1:carte|cartes}, {2} révisées",
    "{n1:card|cards}": "{n1:carte|cartes}",
    "Card {1} of {2}": "Carte {1} sur {2}",
    "forgotten {1}×": "oubliée {1}×",
    "again in {n1:day|days}": "encore dans {n1:jour|jours}",
    "{1} more": "encore {1}",
    "What does {q1} mean?": "Que veut dire {q1} ?",
    "You got all {1} this round.": "Les {1} de cette série sont sues.",
    "This round: {n1:card|cards}, {2} remembered.": "Cette série : {n1:carte|cartes}, {2} sues.",
    "Forgot {q1} and others again, {2} in all. I will ask again tomorrow.": "{q1} et d'autres encore oubliées, {2} en tout. Je redemanderai demain.",
    "Forgot {q1} and others, {2} in all. I will ask again tomorrow.": "{q1} et d'autres oubliées, {2} en tout. Je redemanderai demain.",
    "Forgot {q1} again. I will ask tomorrow.": "{q1} encore oublié. Je redemanderai demain.",
    "Forgot {q1}. I will ask tomorrow.": "{q1} oublié. Je redemanderai demain.",
    "Unsure on {1}. I will ask again tomorrow.": "Pas sûr pour {1}. Je redemanderai demain.",
    "Unsure on {1} more, also for tomorrow.": "Pas sûr pour {1} de plus, pour demain aussi.",
    "{1} left whenever you like.": "Il en reste {1}, quand vous voulez.",
    "{n1:step|steps}": "{n1:étape|étapes}",
    "{n1:character|characters}": "{n1:caractère|caractères}",
    "This has {1} characters, over 300,000. Split it first.": "Il y a {1} caractères, plus de 300 000. Découpez d'abord.",
    "Exported {t1}: {2}": "Exporté, {t1} : {2}",
    "Delete “{1}”?": "Effacer « {1} » ?",
    "“{1}” deleted.": "« {1} » effacé.",
    "Read {1} characters. Check them, then choose Save.": "{1} caractères lus. Vérifiez, puis « Garder ».",
    "Note: {t1}": "Remarque : {t1}",
    "Switched. It starts at Ep 1.": "C'est changé. On commence à l'ép. 1.",
    "Switched. It goes on from last time.": "C'est changé. On reprend où on en était.",
    "up to Ep {1}": "jusqu'à l'ép. {1}",
    "Play Ep {1} now": "Lancer l'ép. {1}",
    "Replay Ep {1}": "Revoir l'ép. {1}",
    "Back to {t1}": "Retour à {t1}",
    "Replaying {t1}": "On revoit : {t1}",
    "Now showing: {t1}": "En ce moment : {t1}",
    "Shown today: {t1}": "Vu aujourd'hui : {t1}",
    "Tonight: {t1}": "Ce soir : {t1}",
    "Tonight, again: {t1}": "Ce soir, à revoir : {t1}",
    "Next evening: {t1}.": "Le prochain soir : {t1}.",
    "{n1:meetup|meetups} this week, {3} of them on {d2}.": "{n1:rencontre|rencontres} cette semaine, dont {3} {d2}.",
    "{n1:meetup|meetups} this week.": "{n1:rencontre|rencontres} cette semaine.",
    "A quiet week with {n1:meetup|meetups}.": "Une semaine calme, {n1:rencontre|rencontres}.",
    "{n1:meetup|meetups} in all this week.": "En tout {n1:rencontre|rencontres} cette semaine.",
    "Most often: {t1}, {n2:time|times}.": "Le plus souvent : {t1}, {2} fois.",
    "Top of the list: {t1}, {n2:time|times}.": "En tête : {t1}, {2} fois.",
    "The favorite: {t1}, {n2:time|times}.": "Le favori : {t1}, {2} fois.",
    "Most time together: {l1}, {n2:time|times}.": "Le plus ensemble : {l1}, {2} fois.",
    "Most often together: {l1}, {n2:time|times}.": "Le duo le plus fréquent : {l1}, {2} fois.",
    "{l1} met {n2:time|times}, more than any other pair.": "{l1} se sont vus {2} fois, plus que tout autre duo.",
    "Seen together most: {l1}, {n2:time|times}.": "Vus ensemble le plus souvent : {l1}, {2} fois.",
    "{l1} came most, to {n2:meetup|meetups}.": "{l1} : présence record, {n2:rencontre|rencontres}.",
    "Most present: {l1}, at {n2:meetup|meetups}.": "Le plus présent : {l1}, à {n2:rencontre|rencontres}.",
    "{l1} came to the most, {2} in all.": "{l1} est venu le plus, {2} en tout.",
    "The quietest was {l1}, with {n2:line|lines}.": "Le plus discret : {l1}, avec {n2:phrase|phrases}.",
    "{l1} said the least, {n2:line|lines}.": "{l1} a le moins parlé, {n2:phrase|phrases}.",
    "{l1} was quiet, with {n2:line|lines} this week.": "{l1} a peu parlé, {n2:phrase|phrases} cette semaine.",
    "{1}: {n2:meetup|meetups}, {n3:line|lines}": "{1} : {n2:rencontre|rencontres}, {n3:phrase|phrases}",
    "{n1:meetup|meetups}, {n2:line|lines}": "{1} renc., {n2:phrase|phrases}",
    "Weekly report · {2} {1}": "Bilan de la semaine · {2} {1}",
    "Next week: {t1}": "Semaine prochaine : {t1}",
    "{n1:class|classes}, first {d2}: {3}": "{1} cours, le premier {d2} : {3}",
    "{n1:class|classes}, first {d2}": "{1} cours, le premier {d2}",
    "Due {d1}: {2}": "À rendre {d1} : {2}",
    "Due {d1}": "À rendre {d1}",
    "{1} this week, latest: {2}": "{1} cette semaine, le dernier : {2}",
    "latest: {1}": "le dernier : {1}",
    "Finished {t1}": "{t1} fini",
    "{t1}, up to Ep {2}": "{t1}, jusqu'à l'ép. {2}",
    "{n1:session|sessions}, {t2} at {3} / {4} pieces": "{n1:séance|séances}, {t2} à {3} / {4} pièces",
    "Picked {1}× for tea, growing again": "Cueillie {1}× pour le thé, elle repousse",
    "Day {1}, {t2}": "Jour {1}, {t2}",
    "{n1:new photo|new photos} in the album": "{n1:nouvelle photo|nouvelles photos} dans l'album",
    "Read with you for {t1}": "{t1} de lecture avec vous",
    "{n1:card|cards} practiced, {2} remembered": "{n1:carte révisée|cartes révisées}, {2} sues",
    "{n1:new book|new books}: {q2}": "{n1:nouveau livre|nouveaux livres} : {q2}",
    "{n1:new book|new books}": "{n1:nouveau livre|nouveaux livres}",
    "{1} from you": "{1} de vous",
    "Today: {t1} at {2}.": "Aujourd'hui : {t1} à {2}.",
    "Today: {t1}, first at {2}.": "Aujourd'hui : {t1}, le premier à {2}.",
    "Still to come: {t1}, {t2}.": "Encore aujourd'hui : {t1}, {t2}.",
    "next at {1}": "ensuite à {1}",
    "first at {1}": "le premier à {1}",
    "Today: {t1}, no time given.": "Aujourd'hui : {t1}, sans heure.",
    "{n1:class|classes} and {n2:other thing|other things}": "{1} cours et {n2:autre chose|autres choses}",
    "{n1:class|classes}": "{1} cours",
    "{n1:thing|things} to do": "{n1:chose|choses} à faire",
    "{n1:day|days} until the next deadline.": "Prochaine échéance dans {n1:jour|jours}.",
    "A deadline is due in {n1:day|days}.": "Une échéance tombe dans {n1:jour|jours}.",
    "A deadline is due today{1}.": "Une échéance tombe aujourd'hui{1}.",
    "{n1:quiz card|quiz cards} to review today.": "{n1:carte de quiz|cartes de quiz} à revoir aujourd'hui.",
    "Last night: {t1}.": "Hier soir : {t1}.",
    "Last night: {t1}, the final one.": "Hier soir : {t1}, le dernier.",
    "The {t1} puzzle was finished yesterday.": "Le puzzle {t1} a été fini hier.",
    "The {t1} puzzle was finished yesterday. Take a look!": "Le puzzle {t1} a été fini hier. Allez voir !",
    "{1} is waiting for you. Try again after that.": "{1} vous attend. Réessayez ensuite.",
}

PHRASES = {
    "They act out what is really going on": "Ils jouent ce qui se passe vraiment",
    "Enable activity to see them work. Hover over a monitor for half a second to see a pixel close-up.": "Activez le suivi pour les voir travailler. Survolez un écran une demi-seconde pour l’agrandir.",
    "They have characters and memories": "Ils ont du caractère et de la mémoire",
    "They visit each other, watch films, make plans, and remember what they did together.": "Ils se rendent visite, regardent des films, prennent rendez-vous et se souviennent de ce qu'ils ont fait ensemble.",
    "Your saves stay on your PC": "Vos données restent sur votre PC",
    "No account, no ads, no tracking. Folded up, it is a small bar in the corner of your screen.": "Pas de compte, pas de publicité, pas de suivi. Replié, c'est une petite barre dans un coin de l'écran.",
    "Status": "État",
    "The corner says working, waiting for you or idle, and for how long.": "Dans le coin : au travail, en attente de vous ou libre, et depuis combien de temps.",
    "Quota": "Quota",
    "One bar for 5 hours, one for the week: what is left, when it resets, and whether it will last.": "Une barre pour 5 heures, une pour la semaine : ce qui reste, la remise à zéro, et si cela suffira.",
    "Alerts": "Alertes",
    "The taskbar flashes when one is waiting for you. For a sound, look in More.": "La barre des tâches clignote quand l'un d'eux vous attend. Pour un son, voyez dans Plus.",
    "Writer": "Rédaction",
    "Careful and kind. While you use Claude, this one is busy in the study.": "Attentif et doux. Quand vous utilisez Claude, il travaille dans le bureau.",
    "Reviewer": "Relecture",
    "Few words, dry jokes. Does whatever your Codex is doing.": "Peu de mots, humour pince-sans-rire. Fait ce que fait votre Codex.",
    "Secretary": "Secrétariat",
    "Looks after the calendar, the work plan and the reports. Draws, and hands out nicknames.": "S'occupe de l'agenda, de la répartition du travail et des rapports. Dessine et donne des surnoms.",
    "On request": "À la demande",
    "Loves the stars and has the smallest room. Looks things up only when you ask.": "Aime les étoiles, a la plus petite chambre. Ne cherche des informations que si vous le demandez.",
    "Sit in the lounge": "S'asseoir au salon",
    "Click the small sofa and say something. They answer. You can change your hair and clothes too.": "Cliquez sur le petit canapé et parlez : ils répondent. Vous pouvez aussi changer de coiffure et de tenue.",
    "Watch a series": "Regarder une série",
    "{series} pixel series, one episode a night.": "{series} séries en pixels, un épisode par soir.",
    "Puzzles and mint": "Puzzles et menthe",
    "Finish a puzzle bit by bit, water the mint every day, keep photos in an album.": "Avancez le puzzle petit à petit, arrosez la menthe chaque jour, gardez les photos dans un album.",
    "Leave a note": "Laisser un mot",
    "Write on the board. Whoever sees it walks over and replies.": "Écrivez sur le tableau. Celui qui le voit s'approche et répond.",
    "Small surprises": "Petites surprises",
    "{tales} little stories turn up on their own, each with two endings.": "{tales} petites histoires surviennent d'elles-mêmes, chacune avec deux fins.",
    "Decorate": "Décorer",
    "Change colours and furniture, and pick from {cities} cities outside the window.": "Changez les couleurs et les meubles, et choisissez parmi {cities} villes à la fenêtre.",
    "Team tasks": "Tâches d'équipe",
    "Describe a job. Muse plans it, Claude and Codex write and check. Nothing starts until you confirm.": "Décrivez un travail. Muse le répartit, Claude et Codex rédigent et relisent. Rien ne part sans votre accord.",
    "Focus timer": "Concentration",
    "Pick 15, 25 or 45 minutes. They read too, and tell you when time is up.": "Choisissez 15, 25 ou 45 minutes. Ils lisent aussi et vous préviennent à la fin.",
    "Books and quizzes": "Livres et révisions",
    "Keep finished work, search all of it, and quiz yourself before an exam.": "Gardez les travaux finis, cherchez dans tout le texte et révisez avant un examen.",
    "Calendar and weather": "Agenda et météo",
    "The banner shows the time, the weather and what is next. In the morning Muse pins up a short brief.": "Le bandeau montre l'heure, la météo et la suite. Le matin, Muse affiche un court résumé.",
    "Weekly report": "Bilan de la semaine",
    "On Sunday evening Muse writes up your week.": "Le dimanche soir, Muse résume votre semaine.",
    "Backups": "Sauvegardes",
    "Saves are packed up every day, and you can back up any time.": "Vos données sont archivées chaque jour, et vous pouvez sauvegarder à tout moment.",
    "Things to do together": "À faire ensemble",
    "Help while you work": "De l'aide pendant le travail",
    "See at a glance whether Claude and Codex are busy, waiting for you or free, and how much quota is left. Four pixel residents live here and keep you company.": "Voyez d'un coup d'œil si Claude et Codex travaillent, vous attendent ou sont libres, et combien de quota il reste. Quatre habitants en pixels vivent ici et vous tiennent compagnie.",
    "Claude keeps no quota record on your PC. Copy the numbers from its usage page once and the cottage estimates from there.": "Claude ne garde pas le quota sur votre PC. Copiez une fois les chiffres de sa page d'usage, le cottage estime ensuite.",
    "Example": "Exemple",
    "Meet the four residents": "Les quatre habitants",
    "They are made-up characters and normally speak built-in lines, in Chinese, at no cost. With an NVIDIA graphics card you can add a local model so they think up their own.": "Ce sont des personnages fictifs. Ils disent en général des répliques fournies, en chinois et sans frais. Avec une carte graphique NVIDIA, vous pouvez ajouter un modèle local pour qu'ils improvisent.",
    "Coming later: a room of your own, friendship levels, gifts, and sleeping, eating and bathing.": "Bientôt : votre propre chambre, l'amitié, des cadeaux, et dormir, manger, prendre un bain.",
    "Team tasks use your own accounts and quota and may cost money. You see what is sent before you confirm. Everything else is free.": "Les tâches d'équipe utilisent vos comptes et votre quota, et peuvent coûter de l'argent. Vous voyez ce qui est envoyé avant de confirmer. Le reste est gratuit.",
    "Choose, then step inside": "Choisissez, puis entrez",
    "No account needed. You can leave all three off and change them later.": "Aucun compte requis. Vous pouvez tout laisser décoché et changer plus tard.",
    "Clear all": "Tout décocher",
    "Next": "Suivant",
    "Status and quota at a glance": "État et quota d'un coup d'œil",
    "Turn on usage reading and each gets a card. The numbers come from records on this PC, so there is nothing to sign in to.": "Activez la lecture de l'usage et chacun a sa carte. Les chiffres viennent des journaux de ce PC, sans connexion.",
    "Found folders for {names}. Usage depends on the available records.": "Dossiers de {names} trouvés. L’affichage dépend des données disponibles.",
    "No Claude or Codex folders found. You can still enter.": "Aucun dossier Claude ou Codex. Vous pouvez quand même entrer.",
    "Show me around": "Faites-moi visiter",
    "Close": "Fermer",
    "Skip intro": "Passer l'intro",
    " and ": " et ",
    "These three start off. Tick what you want. Saves stay on this device. Team tasks send selected content only after you confirm each job.": "Ces trois options sont désactivées au départ. Cochez celles que vous voulez. Les données restent sur cet appareil. L'équipe n'envoie le contenu choisi qu'après votre accord à chaque tâche.",
    "Live weather: sends the fixed coordinates of your city to Open-Meteo": "Météo en direct : envoie à Open-Meteo les coordonnées fixes de votre ville",
    "Activity and usage: reads Claude, Codex and Muse records on this PC. Team tasks need it": "Activité et usage : lit les données de Claude, Codex et Muse sur ce PC. Nécessaire pour l'équipe",
    "Approval alerts: reads desktop approval windows, never clicks": "Alertes d'approbation : lit les fenêtres d'approbation, ne clique jamais",
    "Approval alerts: build the ApprovalWatch helper first": "Alertes d'approbation : compilez d'abord l'outil ApprovalWatch",
    "City and time zone": "Ville et fuseau horaire",
    "Muse monthly budget £": "Budget mensuel de Muse £",
    "Ask Claude for 1 revision to fix {n} issue(s).": "Demander à Claude 1 révision pour corriger {n} problème(s).",
    "Sends the task, current text, issue list and any source labels or links needed, {n} characters in all. No attachments, no web search, no other members.": "Envoie la tâche, le texte actuel, la liste des problèmes et les sources ou liens utiles, {n} caractères en tout. Sans pièces jointes, sans recherche web, sans autre membre.",
    "This uses your Claude quota, even if the revision is not adopted. It is checked on this PC, the original is kept, and nothing is retried.": "Cela consomme votre quota Claude, même si la révision n'est pas adoptée. Contrôle sur ce PC, original conservé, aucun nouvel essai.",
    "Go ahead with this one revision?": "Lancer cette unique révision ?",
    "The result of the last request is unknown. Asking again may be charged twice.": "Le résultat de la dernière requête est inconnu. Une nouvelle demande peut être facturée deux fois.",
    "busy or low VRAM": "occupé ou VRAM insuffisante",
    "unavailable": "indisponible",
    "found": "trouvé",
    "missing": "absent",
    "Built-in lines": "Dialogues fournis",
    "Battery": "Batterie",
    "Full screen": "Plein écran",
    "Low RAM": "RAM insuffisante",
    "Now   ": "Actuel   ",
    "Welcome to AI Cottage": "Bienvenue à AI Cottage",
    "Start with built-in dialogue, no account required. Stories and dialogue are in Chinese.": "Commencez avec les dialogues fournis, sans compte. Les histoires et les dialogues sont en chinois.",
    "The view, clock and holidays follow your city. Change it any time.": "La vue, l'heure et les fêtes suivent votre ville. Vous pouvez la changer à tout moment.",
    "Enter the cottage": "Entrer dans le cottage",
    "Change these later in More → Language · Setup. Local dialogue and the Muse budget are there too.": "Modifiable plus tard dans Plus → Langue / Language · Setup. Le dialogue local et le budget de Muse y sont aussi.",
    "Local dialogue · optional": "Dialogue local · facultatif",
    "Built-in lines always work. For Qwen, place a trusted CUDA build of llama-completion.exe and its DLLs in the runtime folder. Requires NVIDIA CUDA.": "Les dialogues fournis marchent toujours. Pour Qwen, placez une version CUDA fiable de llama-completion.exe et ses DLL dans le dossier du moteur. NVIDIA CUDA requis.",
    "Cancel": "Annuler",
    "Settings": "Réglages",
    "Save": "Enregistrer",
    "Local dialogue →": "Dialogue local →",
    "Your city sets the view, time, weather and holidays. It is guessed from this PC's time zone and you can change it any time. My city uses this PC's time and has no weather.": "La ville détermine la vue, l'heure, la météo et les fêtes. Elle est choisie selon le fuseau horaire de ce PC et se change à tout moment. Ma ville suit l'heure de ce PC, sans météo.",
    "Check GPU": "Vérifier le GPU",
    "Runtime folder": "Dossier du moteur",
    "llama.cpp ↗": "llama.cpp ↗",
    "Download from Hugging Face": "Télécharger de Hugging Face",
    "Import GGUF": "Importer GGUF",
    "Use local Qwen3 when resources allow": "Utiliser Qwen3 en local si possible",
    "Back": "Retour",
    "Save & enter": "Enregistrer et entrer",
    "Cannot open folder": "Dossier impossible à ouvrir",
    "Download {size} GB from Hugging Face?": "Télécharger {size} Go depuis Hugging Face ?",
    "Verified · ": "Vérifié · ",
    "File exists. No changes.": "Le fichier existe. Rien n'a changé.",
    "Cancelled": "Annulé",
    "Wrong model or failed checksum": "Mauvais modèle ou contrôle échoué",
    "Check disk space, file and network": "Vérifiez l'espace, le fichier et le réseau",
    "Checking…": "Vérification…",
    "Cannot write settings.": "Réglages impossibles à enregistrer.",
    "The task and the earlier replies it needs will go to these services, {n} requests at most.": "La tâche et les réponses utiles déjà reçues iront à ces services, en {n} demandes au plus.",
    "Literature search · Gemini reports, Muse records.": "Recherche d'articles · Gemini rapporte, Muse note.",
    "Claude may use WebSearch, possibly several requests, with only these public keywords:": "Claude peut utiliser WebSearch, peut-être en plusieurs demandes, avec ces seuls mots-clés publics :",
    "{n} source(s) attached, sent by step: {steps}": "{n} source(s) jointe(s), envoyées par étape : {steps}",
    "{who} {n} chars": "{who} {n} caractères",
    "Earlier replies may quote them, so others can see parts. Sources are kept encrypted on this PC with the latest handover.": "Les réponses précédentes peuvent les citer, d'autres en verront donc des parties. Les sources sont gardées chiffrées sur ce PC avec le dernier relais.",
    "The last reply hit its length limit. This step allows {limit} tokens, up to about £{cost} of output, plus input.": "La dernière réponse a atteint sa limite. Cette étape permet {limit} jetons, soit £{cost} environ au plus en sortie, plus l'entrée.",
    "at least {n}": "au moins {n}",
    "at most {n}": "au plus {n}",
    "characters": "caractères",
    "words": "mots",
    "You asked for {size}. One step writes about {n}, so only the key parts fit. Split long texts.": "Vous avez demandé {size}. Une étape écrit environ {n}, seul l'essentiel tient donc. Découpez les longs textes.",
    "Length of the final summary · {size}": "Longueur du bilan final · {size}",
    "Length of the final report · {size}": "Longueur du rapport final · {size}",
    "Order · {steps}": "Ordre · {steps}",
    "one revision if needed": "une retouche si besoin",
    "no extra revision": "sans retouche en plus",
    "Muse expects to use {model}.": "Muse prévoit d'utiliser {model}.",
    "Muse expects to use {model}, or Spark if reviewers disagree.": "Muse prévoit d'utiliser {model}, ou Spark en cas de désaccord.",
    "This month · {sum}": "Ce mois · {sum}",
    "Results are written in {language}.": "Le résultat est rédigé dans cette langue : {language}.",
    "Codex and Claude Code use your plan quota. Meta and Google APIs may charge separately. A request limit is not a cost limit.": "Codex et Claude Code utilisent le quota de votre forfait. Les API de Meta et Google peuvent être facturées à part. Une limite de demandes n'est pas une limite de coût.",
    "Continues from \"{step}\". Steps sent without a reply may be charged again.": "Reprend à « {step} ». Les étapes envoyées sans réponse peuvent être facturées à nouveau.",
    "Results go to Books. Only the latest unfinished handover is kept, plus usage for the last 30 tasks.": "Le résultat va dans Livres. Seul le dernier relais inachevé est gardé, avec l'usage des 30 dernières tâches.",
    "Closing the Team window stops further steps. Turn on team mode for this task only?": "Fermer la fenêtre Équipe arrête les étapes suivantes. Activer l'équipe pour cette tâche seulement ?",
    "The Codex 5-hour plan quota is used up.\n\nAllow only the remaining Codex requests in this task to use paid credits? {n} at most.\nThe cottage cannot check your balance or the charge. OpenAI decides whether credits apply and what they cost. Nothing is purchased.\n\nChoose No to send nothing. Resuming asks again, and a used-up weekly quota still pauses the task.": "Le quota de 5 heures du forfait Codex est épuisé.\n\nAutoriser les crédits payants pour les seules demandes Codex restantes de cette tâche ? {n} au plus.\nLe cottage ne peut voir ni votre solde ni le montant. OpenAI décide si les crédits s'appliquent et à quel prix. Rien n'est acheté.\n\nChoisissez Non pour ne rien envoyer. La question revient à chaque reprise, et un quota hebdomadaire épuisé arrête toujours la tâche.",
    "With these settings the task skips Gemini. Ask it for evidence?": "Avec ces réglages, la tâche se fait sans Gemini. Lui demander des preuves ?",
    "With these settings the task skips Gemini. Make it required?": "Avec ces réglages, la tâche se fait sans Gemini. Le rendre obligatoire ?",
    "Yes   ·   Consult once, Google API charges may apply\nNo   ·   Keep the current roles\nCancel   ·   Back to editing, nothing is sent": "Oui   ·   Un avis, l'API Google peut être facturée\nNon   ·   Garder les rôles actuels\nAnnuler   ·   Revenir au texte, rien n'est envoyé",
}


class Pack(Base):
    words, acts, rules, phrases = WORDS, ACTS, RULES, PHRASES
    days, tomorrow = {"今天": "auj.", "明天": "demain", "后天": "dans 2 j", "昨天": "hier"}, "dem."
    date = lambda self, month, day: f"{day} {'janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.'.split()[month - 1]}"
    units = (1e9, " Md"), (1e6, " M"), (1e3, " k")
    week = "lun. mar. mer. jeu. ven. sam. dim.".split()
    marks = "«\u00a0", "\u00a0»"
    comma, font, speech = ", ", "Microsoft YaHei UI", "法文"
