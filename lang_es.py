"""Español. Corrections are welcome: no native speaker has reviewed this file yet.

words  中文|Español      short labels, several per line
lines  中文|Español      whole sentences, one per line
acts   中文|doing now|about to do
rules  English pattern -> Español. Keep every {1} {t2} {n1:one|many} slot, in any order.
phrases  English -> Español. Keep every {name} slot.
Anything missing falls back to English."""
from translations import Pack as Base, lines, table

WORDS = table("""
小窗|Mini;更多|Más;河湾生活|Vida;团队|Equipo;码头手账|Agenda;小屋对话|Charla;今天|Hoy;30 天|30 días;会话|Sesiones;明细|Detalles
Claude 书房|Claude;Codex 书房|Codex;河湾客厅|Salón;秘书室|Oficina;辅助间|Anexo;观星手记|Diario estelar;当前状态|Estado;最近动态|Último;今日估费|Hoy;本月|Mes;今日回复|Respuestas;今日待确认|Solicitudes
在休息|Descansando;在工作|Trabajando;睡着了|Durmiendo;未打开|Sin conexión;未运行|Sin conexión;空闲|Libre;等你回复|Esperando;等你确认|Aprobación;工作中|Ocupado;桌面端未运行|App cerrada;任务记录暂不可用|Sin actividad;没花钱|£0;小屋里|Actividad;上次聚会|Último evento;还没聚过|Sin eventos;共同记忆|Recuerdos;待赴约|Planes
今日用量|Hoy;近 7 天|7 días;5 小时|5 h;每周|Semana;剩余|resta;还没有额度数据|Sin datos de cuota;在 Codex 里跑一次任务后会出现|Ejecuta antes una tarea en Codex;这台电脑上没有找到 Codex|Codex no detectado;还没有用量|Sin uso;今天还没有用过|Sin uso hoy;最近 30 天没有记录|Sin registros en 30 días;大窗置顶|Siempre visible;提示音|Sonido
奇遇图鉴|Hallazgos;来个随机事件|Evento al azar;小屋生活日志|Diario de vida;小屋里的东西|Explorar;小屋导览|Guía;便条板 · 给小人留言|Dejar una nota;便条板|Notas;坐进客厅|Unirse;陪读|Estudio;成果书架|Libros;考前抽问|Test;共同作品|Proyectos;连载剧场|Teatro;小屋周报|Semanal;存档备份|Copia
冲咖啡|Hacer café;喝咖啡|Café;陪猫玩|Jugar con el gato;浇花|Regar;喂鱼|Dar de comer;伸懒腰|Estirarse;听唱片|Poner un disco;翻书|Hojear libros;看日程|Agenda;看河景|Ver el río;观星|Ver estrellas;写便签|Escribir nota;歇一会儿|Descansar;看便条|Leer notas;陪你坐坐|Acompañarte;看书|Leer;Claude 和 Codex 碰杯|Café con Claude y Codex
预览|Vista previa;跟随实际状态|Seguir la actividad real;写文件|Escribir archivos;翻资料|Leer archivos;运行命令|Ejecutar comando;上网查资料|Buscar en la web;思考|Pensar;去沙发休息|Relajarse;去睡觉|Dormir;带两个帮手|Dos ayudantes;前台使用|En uso;去露台观星|Ver estrellas;处理任务|Trabajando;撰写回复|Respondiendo;整理便笺|Ordenar notas
聊天|Charla;奇遇|Hallar;手账|Plan;生活|Vida;大窗|Grande;展开小窗|Ampliar;收成悬浮条|Plegar en barra;打开大窗|Vista completa;固定展开，不自动收回|Mantener abierta;悬浮条也显示聚会台词|Mostrar diálogos en la barra;不透明|Opaca;悬浮条透明度|Opacidad de la barra;最小化|Minimizar;关闭小屋|Salir
天气已关闭|Tiempo desactivado;天气暂不可用|Tiempo no disponible;天气更新中|Actualizando tiempo;尚未导入日程|Sin agenda importada;快照内暂无后续安排|Sin próximos eventos;查看课表与任务   ›|Tareas y calendario   ›;更新天气|Actualizar;关闭天气|Quitar;开启天气|Activar;学习任务|Tareas;课程日程|Calendario;待核对|Revisar;隐藏标题|Ocultar;显示标题|Mostrar;本周总览 ↗|Semana ↗;打开日历 ↗|Calendario ↗;上一页|Anterior;下一页|Siguiente;打开|Abrir;快照内没有这类安排。|No hay entradas en esta sección.
团队协作|Equipo;○  协作已关闭|○  Apagado;●  本次已开启|●  Activo;新任务|Nueva;资料与检索|Fuentes;协作记录|Historial;接口设置|Cuentas;普通任务|Tarea;辩论夜|Debate;协作模式|Modo;智能省额度|Ahorrar;标准|Normal;选择主笔|Autor;自动|Auto;按需参与|Si hace falta;强制参与|Siempre;关闭|No;开启本次协作|Revisar tarea;流程与回复|Pasos;用量与费用|Uso;成果验收|Controles;分工与汇报|Coordina;协作与复核|Revisa;主笔|Escribe;本单休息|No participa;自动优先 Claude，按当前额度调整。|Se prefiere Claude, según la cuota.;已手选主笔，本单不自动切换。|Autor elegido a mano.;正方|A favor;反方|En contra;总结|Resumen;四人协作|Los cuatro
检查接口|Comprobar;打开登录|Entrar;申请密钥|Obtener;保存|Guardar;移除|Quitar;待检查|Sin comprobar;未配置 API 密钥|Sin clave;复制全部|Copiar todo;复制本次汇报|Copiar informe;打开书架|Libros;上一步|Atrás;确认续接|Reanudar;停止派单|Detener;复制修订要求|Copiar cambios;仅选资料|Selección
聚会设置|Ajustes;等待故事开始|Esperando una historia;上一段|Anterior;下一段|Siguiente;看现场|En vivo;生活日志|Diario;角色记忆|Memoria;返回对话|Atrás;自动聚会|Encuentros;离线客串|Invitados;对白模型|Modelo de charla;最小化后|Minimizada;改动立刻生效|Se aplica al momento;热闹|Mucho;日常|Normal;偶尔|Poco;开|Sí;关|No;智能|Auto;节能|Ahorro;轻量|Ligero;暂停|Pausa;现场|En vivo;闲聊|Charla;串门|Visita;打游戏|Juego;看电影|Cine;拍合照|Foto;都行|Todo;小屋约定|Planes;现在去|Empezar;取消|Cancelar;清空本页|Vaciar
贴上去|Pegar;大家|Todos;写给|Para;撕掉|Arrancar;换装|Estilo;好了|Listo;起身|Irse;发型|Pelo;发色|Color;上衣|Ropa;配饰|Extra;短发|Corto;长发|Largo;丸子头|Moño;卷发|Rizos;无|Nada;眼镜|Gafas;围巾|Bufanda;帽子|Gorro;发言|Enviar;拼图|Puzle;薄荷|Menta;相册|Fotos;放一本书|Añadir libro;搜全文|Buscar;复制|Copiar;正文|Texto;导出 .md|Exportar;改名|Renombrar;删除|Borrar;拿去抽问|Test;存进书架|Guardar;提前结束|Terminar;选多久|Duración;看什么|Materia;这次看|Estudio;本周|Semana;看答案（空格）|Ver (Espacio);先到这里|Terminar;立即备份|Copiar ya;打开文件夹|Carpeta;保存并应用|Aplicar;撤销|Deshacer;恢复默认|Restablecer;伙伴关系|Vínculos;布置小屋|Decorar;活动|Eventos;返回|Atrás;关窗|Cerrar
周|Sem.;秘书|Aux.;辅助|Nido;河湾小屋|AI Cottage;Codex 权限审批|Aprobación de Codex;自动审核已结束|Revisión automática lista;离线|Sin conexión;前台|En uso;后台|En segundo plano;前台使用中|En uso;后台运行|En segundo plano;暂无额度|Sin cuota;暂无额度数据|Sin datos de cuota;暂无记录|Nada;待处理|Esperando;待命|Listo;在待命|Listo;待核实|Sin verificar;状态待核实|Sin verificar;自动审核|Revisión auto;自动审核中|Revisión auto;时间未定|Sin hora;待更新|Actualizando;手账 ›|Plan ›;日程手账|Agenda;现在没有会话|Sin sesiones;刚刚|ahora mismo;剩余额度|cuota restante;Codex 周额度用完|Cuota semanal de Codex agotada;本次启动暂无记录|Nada desde el inicio;云端状态未知|Estado de la nube desconocido;更新|actualizado;小屋|Cabaña;本地聊天|Charla local;动态|Novedad;约定|Plan;聚会|Encuentro;交接|En pausa;AI 小屋|AI Cottage;伦敦时间|Hora de Londres
已连接|Conectado;连接中|Conectando;已断开|Desconectado;未登录|Sin sesión;连接未知|Desconocido;心跳过期|Sin señal;正在处理|Trabajando;正在回复|Respondiendo;等你处理|Te necesita;任务完成|Hecho;回复结束|Respondido;任务失败|Falló;任务取消|Cancelado;确认已结束|Aprobado;在等你确认|Pide aprobación;在等你回复|Te espera;等你回答|Pide respuesta
晴|Despejado;少云|Casi despejado;多云|Parcial nublado;阴|Cubierto;有雾|Niebla;有雪|Nieve;雷雨|Tormenta;毛毛雨|Llovizna;阵雨|Chubascos;有雨|Lluvia;天气未知|Tiempo desconocido;缓存|en caché;更新中…|Actualizando…;开课周|Inicio de curso;截止周|Semana de entregas;假期|Vacaciones;平时|Curso
课程|Clase;日程|Evento;学习|Estudio;截止|Entrega;复习|Repaso;明天|Mañana;后天|En 2 días;昨天|Ayer;未定日期|Sin fecha;已隐藏标题|Título oculto;尚未读取日程|Agenda sin leer;未导入|sin importar;快照|instantánea;读取失败|Falló la lectura;进行中|Ahora;马上开始|empieza ya;点开看看   ›|Ver   ›
剧场|Teatro;周报|Semanal;导览|Guía;备份|Copia;便条|Nota;书架|Libros;抽问|Test;慢船去火星|El barco lento a Marte;灯塔守夜人|La guardiana del faro;雪线上的列车|El tren de la nieve;海底邮局|El correo submarino;面包店与怪盗|El panadero y el ladrón
已重置，等新数据|Reiniciada, esperando datos;用了才开始计时|Empieza con el primer uso;已经用完|Agotada;够用到重置|Buen ritmo;最近 30 天明细|Últimos 30 días;日期|Fecha;新输入|Entrada nueva;输出|Salida;合计|Total;回复次数|Respuestas
小屋对话与聚会|Charla y encuentros;按次开启|por tarea;布置小屋与伙伴关系|Decoración y vínculos;奇遇图鉴与频率|Hallazgos y frecuencia;天气与日程|tiempo y agenda
沙发闲聊|Charla en el sofá;双人游戏|Juego de dos;沙发电影|Noche de cine;一起喝咖啡|Café juntos;一起拼图|Puzle juntos;一起写卡片|Escribir tarjetas;三人游戏|Juego de tres;三人闲聊|Charla de tres;三人电影夜|Cine para tres;三人合照|Foto de tres;四人游戏|Juego de cuatro;四人闲聊|Charla de cuatro;四人电影夜|Cine para cuatro;全家福|Foto de grupo;赴约|Plan cumplido
谁来|Quién;做什么|Qué;随机|Al azar;四人一起|Los cuatro;结束这段|Acabar charla;约看电影|Plan de cine;约打游戏|Plan de juego;回看|Repetir;提前散场|acabó antes;正在构思|escribiendo;原创台词|Diálogos incluidos;小屋原创台词|Diálogos incluidos;本机生成|escrito en este PC;不喜欢这段|No me gusta;首映|estreno;模型|Modelo;今天还没有|Hoy nada;前一天|Antes;后一天|Después;查看约定|Planes;当天记录|Este día;三人及以上|Tres o más;后台完成|En segundo plano;兑现约定|Planes cumplidos;展开|Abrir;清空这本|Borrar;约好了|Planeado;已兑现|Cumplido;中断|Cortado;待补约|Por reprogramar;已取消|Cancelado;已补约|Cumplido tarde;补约排队|En cola;约定变更|Plan cambiado;手动|Manual;旧记录|Entrada antigua;后台自动|Auto, en segundo plano;后台手动|Manual, en segundo plano;补约中|Ahora juntos;与|con;邀请|invitó a;赴约中|Ahora juntos;等空闲|Esperando;看电影、喝咖啡、拼图、写卡片、打游戏或拍合照|Cine, café, puzles, cartas, juegos o fotos;写卡片|Tarjetas;游戏|Juego;合照|Foto
证据|Pruebas;正方反驳|Rép. a favor;反方反驳|Rép. en contra;分工|Plan;独立补充|Consulta;起草|Borrador;复核|Revisión;修订|Cambios;汇报|Informe;补充意见|Consulta;主笔派单|Borrador;协作答复|Revisión;回派修订|Cambios;管理汇报|Informe;文献检索|Búsqueda;成果汇报|Informe;秘书记录|Registro;记录|Registro;正方开场|Apertura a favor;反方开场|Apertura en contra;补充证据|Pruebas;辩论总结|Resumen;出题|Preguntas;追问|Otras más;开场|abre;反驳|replica;完成|Hecho;等待|En cola;跳过|Omitido;按需|Opcional;待续接|En pausa;停止|Parado;失败|Falló
已咨询|Consultado;文献检索兼主笔|Busca y escribe;记录成果|Anota;汇总与汇报|Informa;查文献|Busca;按需回派|Cambios si hacen falta;文献汇报|Artículos;文献流程不回派|Sin cambios;写辩题|Una afirmación;写重点，不改也行|Enfoque opcional;不联网|sin red;抽哪本书|Libro;也可以用资料|O un archivo;去选 PDF 或 Notion|Elegir PDF o Notion;补证据|Pruebas;补证据一次|Una ronda de pruebas;不参加|No participa;省额度|Ahorro de cuota;标准模式|Normal;检查协作接口|Comprobando servicios;团队汇报已到|Informe del equipo listo;团队暂停|Equipo en pausa;待交接|por traspasar;本单|Esta tarea;走订阅，没用收费接口|solo planes, sin API de pago;费用不清楚|coste desconocido
待交付|Sin terminar;需修改|Requiere cambios;规则通过|Cumple las reglas;本机核对|Comprobado en este PC;不追加调用|sin más llamadas;不改原文|texto sin cambios;更早一单|Anterior;较新一单|Más nueva;复制验收|Copiar controles;复制用量|Copiar uso;删除本机记录|Borrar registro;去抽问|Test;复制本单汇报|Copiar informe;复制本单总结|Copiar resumen;复制本单题目|Copiar preguntas
本机 PDF|PDF local;页面|Página;数据库|Base de datos;数据源|Fuente de datos;中文|Chino;英文|Inglés;页码（如 2-8）|Páginas, ej. 2-8;扫描页 OCR|OCR;选择 PDF|Elegir PDF;读取链接或 ID|Leer enlace o ID;公开检索词|Palabras clave;加入文献检索|Añadir búsqueda;关闭文献检索|Quitar búsqueda;资料预览|Vista;智能摘录|Extractos;全文|completo;清空资料|Vaciar;停止读取|Detener;回到任务|Tarea;登录和密钥|Acceso y claves;订阅登录|acceso con plan;仅勾选 Read content|Solo Read content;已登录|Con sesión;已保存|Guardada;未联网验证|sin verificar en línea;密钥|clave;未知|desconocido;账本异常|Error de cuentas;已暂停|en pausa;本月预算用完|Presupuesto agotado;存档文件夹|Datos
语言 / Language · Setup|Idioma / Language · Setup;等显卡空一点，再接着聊…|Esperando a la GPU…;正在想下一句…|Pensando la respuesta…;进门啦，找个位置坐坐。|Entrando a buscar sitio.;正在沙发边碰头…|Quedando junto al sofá…;去客厅拿手柄…|Buscando los mandos…;正在准备合照…|Preparando la foto…;去沙发上找位置，电影要开场啦…|Buscando sitio. La película va a empezar…
固定展开|Mantener abierta;故事正在上演…|Historia en curso…;已收藏|Guardado;走到咖啡机|Hacia la cafetera;走到唱片柜|Hacia los discos
任务|Tarea;没有调用|sin uso;每一步|Cada paso;没写完，到了长度上限|cortado por el límite de longitud;Codex 和 Claude 合计|Codex y Claude juntos;伦敦|Londres
""") | lines("""
一键返工|Corregir
返工|Revisión
验收返工|Corrección
复制返工稿|Copiar revisión
确认 Claude 返工|Confirmar revisión de Claude
本机验收免费|Revisión local gratis
返工需确认|corregir pide confirmación
原稿|Original
修改前|Antes
采用稿|Adoptado
曼彻斯特|Mánchester
北京|Pekín
上海|Shanghái
香港|Hong Kong
新加坡|Singapur
东京|Tokio
巴黎|París
柏林|Berlín
马德里|Madrid
广州|Cantón
台北|Taipéi
首尔|Seúl
悉尼|Sídney
纽约|Nueva York
多伦多|Toronto
旧金山|San Francisco
我的城市|Mi ciudad
可以先试试|Prueba esto
未启用|Desactivado
用量读取未开启|Lectura de uso desactivada
去设置打开 →|Activar en Ajustes →
这里没有天气|Aquí no hay tiempo
点小沙发，坐进客厅聊天|Pulsa el sofá pequeño y siéntate
我是 Muse，这里的秘书，带你走一圈。这两张卡片写着 Claude 和 Codex 的状态、剩余额度和重置时间。点一下卡片。|Soy Muse y llevo la secretaría. Te enseño la casa. Estas dos tarjetas muestran qué hacen Claude y Codex, cuánta cuota queda y cuándo se renueva. Pulsa una tarjeta.
我是 Muse，这里的秘书，带你走一圈。在用 Claude 或 Codex 的话，点「去设置打开」，卡片上就会写状态和额度。不用就按「下一步」。|Soy Muse y llevo la secretaría. Te enseño la casa. Si usas Claude o Codex, pulsa Activar en Ajustes y las tarjetas mostrarán su estado y su cuota. Si no, pulsa Siguiente.
点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。|Pulsa este sofá pequeño para sentarte en el salón. Puedes hablar con todos o proponerles un café o un puzle.
点「河湾生活」，给小屋换配色和摆设，也能看他们四个的关系。|Pulsa Vida para cambiar los colores y los objetos, y para ver cómo se llevan los cuatro.
干活时点「小窗」，小屋会收成一条，放在屏幕角上。|Mientras trabajas, pulsa Mini. La cabaña se reduce a una barra en la esquina de la pantalla.
其他能玩的都在「更多」里。先看「小屋导览」，每样东西在哪、能干什么，都写在上面。|Todo lo demás está en Más. Empieza por la Guía: dice dónde está cada cosa y para qué sirve.
哪边在等你，状态会变红，小人头上冒感叹号，任务栏也会闪。额度剩不到两成，横条变红。|Cuando uno te espera, su estado se pone rojo, sale una exclamación sobre el personaje y la barra de tareas parpadea. La barra de cuota se pone roja si queda menos del 20 %.
以后想改，点「更多 → 语言 / Language · Setup」。|Para cambiarlo más tarde, ve a Más → Idioma / Language · Setup.
你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。|Ya estás en el sofá. Escribe algo en la ventana que se ha abierto y te responderán. Cierra la ventana para levantarte.
点一种配色看效果，拖绿框能换摆设的位置。满意了点「保存并应用」。|Pulsa unos colores para verlos, o arrastra un marco verde para mover un objeto. Pulsa Aplicar para guardarlo.
收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。|Listo. Pulsa la barra para abrirla; se pliega sola al apartar el ratón. Pulsa Grande para volver y seguimos.
图上的数字对着下面的清单，点一下就能打开。带路到这里，想再看就点「更多 → 重看引导」。|Los números del dibujo son los de la lista de abajo. Pulsa cualquiera para abrirlo. Aquí termina la visita. Para repetirla, ve a Más → Ver de nuevo la visita.
跳过引导|Omitir visita
回大窗|Volver a Grande
打开导览|Abrir la Guía
重看引导|Ver de nuevo la visita
填 Claude 额度|Anotar cuota de Claude
照官方用量页填一次就有|Cópialo de la página de uso
去填写 →|Anotarlo →
小屋里能玩什么，点这里看看|Mira qué puedes hacer aquí
下一步|Siguiente
知道了|Entendido
点猫，它会醒来|Pulsa el gato y despertará
点拼图，看大家一起拼|Pulsa el puzle para verlo
「河湾生活」里能布置小屋|Decora la casa en Vida
「小屋对话」里看聊天记录|Lee lo que hablan en Charla
点小人，看 TA 在做什么|Pulsa a alguien y verás qué hace
小屋时间|Hora de la casa
最近一次采用的修改（− 删除，+ 新增）|Últimos cambios adoptados (− quitado, + añadido)
为保护额度，派单前请在「更多 → 语言 / Language · Setup」启用本机用量读取。|Para proteger tu cuota, activa la lectura de uso en Más → Language · Setup antes de empezar.
最后以平台账单为准。只有 Muse 算进所设月预算。|Lo que vale es la factura del proveedor. Solo Muse cuenta en tu presupuesto mensual.
删除本机这份任务、交接和全部用量明细？书架、服务端和月预算账本不变。旧备份可能留有加密副本，可在「存档备份」中另行清理旧交接。|¿Borrar de este PC esta tarea, su traspaso y todos los datos de uso? Los libros, los registros del proveedor y el presupuesto no cambian. Las copias antiguas pueden conservar una versión cifrada, que puedes borrar en la ventana de copias.
无法保存返工状态，未派单。|No se pudo guardar el estado de la revisión. No se envió nada.
正在检查 Claude 登录，尚未发送返工请求…|Comprobando tu sesión de Claude. Aún no se envió nada…
Claude 尚未就绪，请在接口设置检查登录。未派单。|Claude no está listo. Revisa la sesión en Cuentas. No se envió nada.
任务已变化，取消返工。|La tarea cambió y se canceló la revisión.
已确认，登录检查未完成，未派单。|Confirmado, pero no terminó la comprobación de sesión. No se envió nada.
已进入发送阶段，结果未知，请核对用量后再决定是否重试。|El envío había empezado y no se conoce el resultado. Revisa tu uso antes de reintentar.
退出时已中止。未派单。|Detenido al salir. No se envió nada.
退出时已中止。结果未知，已发送请求可能计费。|Detenido al salir. No se conoce el resultado y la petición puede cobrarse.
仅已交付且有明确错误的成品可以返工。|Solo se puede corregir un trabajo terminado con errores claros.
返工格式或行号有误，保留原稿，未重试。|La revisión tenía un formato o número de línea erróneo. Se conserva el original, sin reintentos.
当前成品无需返工。|Este trabajo no necesita correcciones.
没有可采用的修改，保留原稿，未重试。|No hay cambios aprovechables. Se conserva el original, sin reintentos.
返工稿丢失链接或引入检索以外的链接，保留原稿。|La revisión perdió enlaces o añadió otros ajenos a la búsqueda. Se conserva el original.
返工稿删去了待核实提示，保留原稿。|La revisión quitó un aviso de verificación. Se conserva el original.
返工稿丢失可核对的出处，保留原稿。|La revisión perdió una fuente comprobable. Se conserva el original.
返工稿改动了已有题面，保留原题和复习进度。|La revisión cambió preguntas existentes. Se conservan las originales y tu progreso.
自动优先 Claude，按当前额度调整。|Se prefiere Claude, según la cuota.
Codex 低于 10%，本单跳过普通复核。|Codex está por debajo del 10 %. Se omite la revisión.
普通任务跳过咨询，选四人请点强制参与。|Tarea sencilla, sin consulta. Elige Siempre para los cuatro.
只用公开关键词搜索，不带任务和附件。|Busca solo palabras públicas, sin tarea ni archivos.
一步最多写约 800 字，长文请分段来。|Un paso escribe unos 800 caracteres. Divide los textos largos.
任务超过 2400 字，请缩短。|Más de 2400 caracteres. Acórtalo.
写一个说法，正方支持，反方反对。写「A 还是 B」，正方主张 A，反方主张 B。|Escribe una afirmación para debatir, o «A o B» para dar una opción a cada lado.
Claude 看书出题，Codex 逐题追问。最多 8 题，收到就进卡片盒。|Claude escribe hasta 8 preguntas y Codex añade otras. Van a tu caja de test.
不发送给 Google，最省额度。|Nada va a Google. Cuota mínima.
仅复杂任务由 Muse 按需咨询。|Muse consulta solo en tareas complejas.
由 Muse 决定，最多咨询一次。|Muse decide. Una consulta como máximo.
必问一次，失败暂停，不自动重试。|Una consulta. Se detiene si falla.
Claude 查文献，Gemini 汇报，Muse 记录|Claude busca, Gemini informa, Muse anota
开场后补一次证据，可能产生 Google 费用。|Añade pruebas una vez. Google puede cobrar.
书架还空着。|Aún no hay libros.
选了资料就优先用资料。|Las fuentes elegidas van primero.
协作完成或遇到错误后自动关闭，不会自行重试。|El equipo se apaga tras cada tarea o error. Nunca reintenta por su cuenta.
密钥只在本机加密保存，请勿粘贴到任务里。检查接口不会发起推理。|Las claves se cifran en este PC. No las pegues en una tarea. Comprobar no llama a ningún modelo.
Muse 上次没写完就到了长度上限，已暂停。点「确认续接」会重做这一步，再花一次钱。|Muse llegó al límite de longitud y se detuvo. Reanudar repite este paso y vuelve a costar.
正在检查登录与密钥，尚未发送任务…|Comprobando acceso y claves. Aún no se ha enviado nada…
正在检查登录状态…|Comprobando el acceso…
检查结束，未向模型派单。|Comprobación terminada. No se llamó a ningún modelo.
正在打开登录入口…|Abriendo el acceso…
请自行在官方窗口完成登录，再点「检查接口」。|Termina de entrar en la ventana oficial y pulsa Comprobar.
辩论结束，Muse 已总结。|Debate terminado. Muse lo ha resumido.
题出好了，点「去抽问」就能练。|Preguntas listas. Pulsa Test para practicar.
Gemini 已汇报，Muse 已记录。|Gemini ha informado y Muse lo ha anotado.
Muse 已汇报。本次协作已关闭。|Muse ha informado. El equipo vuelve a estar apagado.
抽问卡保存失败，题目仍在协作记录里。|No se guardaron las tarjetas. Las preguntas siguen en Historial.
书架保存失败，这一单仍在协作记录里。|No se guardó en Libros. La tarea sigue en Historial.
未授权使用付费额度，未派单。可以等 5 小时额度重置后再开启。|Créditos de pago no aprobados, nada enviado. Puedes esperar al reinicio de las 5 horas.
无法读取上次交接。请检查 Windows 账户，或在记录页清除。|No se puede leer el último traspaso. Revisa la cuenta de Windows o bórralo en Historial.
无法保存加密交接，未发送任务。|No se puede guardar el traspaso cifrado. No se envió nada.
加密保存失败，已停止。请在关闭前复制当前结果。|Falló el guardado cifrado, detenido. Copia el resultado antes de cerrar.
Codex 5 小时额度已用完，已暂停。点「确认续接」选择付费额度，或等重置。|La cuota de 5 horas de Codex se agotó, en pausa. Reanuda para elegir créditos de pago o espera al reinicio.
已停止。已发送的请求可能仍会计费。|Detenido. Lo ya enviado puede cobrarse.
已停止读取，未添加本次资料。|Lectura detenida. No se añadió esta fuente.
操作未完成，请检查接口和网络。|Sin terminar. Revisa el servicio y la red.
用量保存失败，已停止。|No se pudo guardar el uso, detenido.
这一步没做成，已停下，后面的步骤不会再派。|Este paso falló. No se enviarán los siguientes.
已停止|Detenido
已复制。|Copiado.
记录已删除。|Registro borrado.
删除失败，请检查文件权限。|No se borró. Revisa los permisos del archivo.
已读取，尚未发给模型。请检查下方预览。|Leído, sin enviar a ningún modelo. Revisa el texto de abajo.
正在本机提取 PDF…|Leyendo el PDF en este PC…
正在只读访问选定的 Notion 资料…|Leyendo la fuente de Notion elegida…
请填写 1 到 240 字的公开检索词。|Escribe de 1 a 240 caracteres de palabras clave públicas.
写入失败，请检查本机目录权限。|No se pudo escribir. Revisa los permisos de la carpeta.
团队正在忙，等这一单结束再来。|El equipo está ocupado. Inténtalo al terminar.
先挑一本书，或者在「资料与检索」里选一份资料。|Elige antes un libro, o un archivo en Fuentes.
全文接收人未参与写作或复核，请重新选择资料范围。|Quien recibe el texto completo no tiene paso en esta tarea. Elige de nuevo el alcance.
正在读取额度，请稍后。|Leyendo la cuota. Espera.
Codex 周额度已用完，请重置后交接。|La cuota semanal de Codex se agotó. Sigue tras el reinicio.
Codex 额度已用完，请重置后交接。|La cuota de Codex se agotó. Sigue tras el reinicio.
Claude 剩余额度估计为零，已暂停。请核对额度或等重置。|La cuota de Claude se estima en cero, en pausa. Compruébala o espera al reinicio.
双方偏低，请确认是否继续|ambas bajas, confirma para seguir
调用 Codex 需确认付费|Codex requiere aprobar el pago
请输入 1 到 2400 字的任务。|Escribe una tarea de 1 a 2400 caracteres.
文献检索需要公开关键词和 Gemini 汇报授权。|La búsqueda necesita palabras clave públicas y permiso para que Gemini informe.
资料过长，请缩小范围或改用智能摘录。|Las fuentes son muy largas. Redúcelas o usa extractos.
回复为空、过长或顺序异常，未继续派单。|Respuesta vacía, muy larga o fuera de orden. Detenido aquí.
汇报缺少来源或出现检索以外的链接，已暂停。请对照 Claude 的检索记录。|El informe no cita fuentes o enlaza fuera de la búsqueda, en pausa. Compáralo con las notas de Claude.
没认出一道完整的题，已暂停。续接会重新出题并计费。|No hay ninguna pregunta completa, en pausa. Reanudar crea otras y vuelve a costar.
Windows 无法保护或解锁记录，请检查当前账户。|Windows no puede cifrar o abrir el registro. Revisa la cuenta actual.
本地记录异常，请检查。|El registro local está dañado. Revísalo.
请填写完整的 API 密钥，不含空格或换行。|Escribe la clave API completa, sin espacios ni saltos.
已停止，未继续派单。|Detenido. No se envió nada más.
Claude 检索未返回完整结果，已暂停。|La búsqueda de Claude quedó incompleta, en pausa.
未核对到 Claude 搜索返回的引用链接，已暂停。请检查搜索权限或关键词。|No hay enlaces citados en la búsqueda de Claude, en pausa. Revisa el acceso o las palabras clave.
缺少官方 API 密钥。|Falta la clave API oficial.
回复超出容量，已停止。|Respuesta demasiado grande, detenido.
缺少费用预留。|No se reservó presupuesto.
回复超过 2400 字，已停止转发。|La respuesta supera 2400 caracteres. No se pasó al siguiente.
Muse 账本写入失败，已暂停。|No se pudo escribir el libro de cuentas de Muse, en pausa.
Muse 账本异常，已暂停。|El libro de cuentas de Muse está dañado, en pausa.
Muse 剩余预算不足以预留本次费用，已暂停。|El presupuesto restante de Muse no cubre este paso, en pausa.
PDF 超过 64 MB，请先拆分。|El PDF supera 64 MB. Divídelo antes.
页码请填 3 或 3-12，留空表示全部。|Escribe páginas como 3 o 3-12. En blanco, todas.
请检查页码范围。|Revisa el rango de páginas.
PDF 处理超时，请减少页数。|El PDF tardó demasiado. Usa menos páginas.
PDF 读取失败，请检查文件或减少页数。|No se puede leer el PDF. Revisa el archivo o usa menos páginas.
没有可用文字 请检查 OCR 设置。|No hay texto. Revisa el ajuste de OCR.
资料过大，请缩小范围。|La fuente es muy grande. Redúcela.
请粘贴 Notion 页面或数据库的链接或 ID。|Pega un enlace o ID de página o base de datos de Notion.
请在接口设置中保存 Notion 只读连接密钥。|Guarda antes una clave de solo lectura de Notion en Cuentas.
Notion 内容层级过多，请选择更小的页面。|Esta página de Notion tiene demasiados niveles. Elige una menor.
数据库含多个数据源或没有可读源，请选「数据源」并填指定源 ID。|La base tiene varias fuentes o ninguna legible. Elige Fuente de datos y escribe su ID.
未找到可读文字，请检查类型和授权。|No hay texto legible. Revisa el tipo y el acceso.
内容超过 50 万字，请缩小资料范围。|Más de 500 000 caracteres. Reduce la fuente.
只在本单读取。PDF 留空读全部，最多 80 页。Notion 请先在接口设置保存只读密钥。|Solo para esta tarea. En blanco lee todo, hasta 80 páginas. Notion pide una clave de lectura en Cuentas.
仅确认派单后联网。Claude 搜索公开文献，Gemini 汇报，Muse 记录。请勿填私人信息。|Se conecta solo tras tu confirmación. Claude busca artículos públicos. No pongas datos privados.
先填任务，再选资料。这里会展示按任务关键词筛选的原文和出处。|Escribe la tarea y elige las fuentes. Aquí aparecen los extractos y su origen.
全文仅给指定人，最多 5 万字。任务修改后会重新选段。关闭窗口清空未提交资料。|El texto completo va a una persona, 50 000 caracteres máx. Al cerrar se borra lo no enviado.
检查仅确认本地状态，API 权限以实际调用为准。|Solo mira el estado local. El acceso API se ve al usarlo.
授权过程在官方登录窗口完成|El acceso se hace en la ventana oficial
通过官方接口协作，独立于桌面聊天。Muse 必需，Gemini 可选。小屋不会自动绑定或购买套餐。|Usa API oficiales, aparte de los chats de escritorio. Muse es obligatorio, Gemini opcional. No se compra nada.
还没有团队记录。|Aún no hay historial del equipo.
检查失败，请重新配置|Falló la comprobación. Configúralo de nuevo
需要登录 Claude Code|Entra en Claude Code
请使用 Claude 订阅登录|Entra con un plan de Claude
需要使用 ChatGPT 登录|Entra con ChatGPT
登录检查失败|Falló la comprobación de acceso
请暂停并交接，重置后继续|Pausa y traspasa hasta el reinicio
每周额度已用完|Cuota semanal agotada
请暂停并交接|pausa y traspasa
Muse 写好了这周的小屋周报|Muse terminó el informe de esta semana
Muse 写好了上周的小屋周报|Muse terminó el informe de la semana pasada
今天的存档没备份成功，点开看原因|La copia de hoy falló. Ver por qué
一幅拼图拼完了，点开看看|Hay un puzle terminado. Échale un vistazo
有新书上架，点开看看|Hay un libro nuevo en el estante
今晚有新一集|Nuevo episodio esta noche
最后一分钟|último minuto
Muse 贴了今天的早报|Muse publicó el boletín de hoy
查看小屋生活日志|Abrir el diario de vida
他们正在聚会，稍后再碰杯吧|Están en un encuentro. Prueba luego
陪读中，到点了再碰杯|Sesión de estudio en curso. Prueba al terminar
两杯咖啡，沙发上见！|Dos cafés, ¡nos vemos en el sofá!
咖啡机有人用，稍等一会儿|La cafetera está ocupada. Un momento
等 Claude 和 Codex 都空闲时再碰杯|Prueba cuando Claude y Codex estén libres
陪读中，到点了再一起玩|Sesión de estudio en curso. Juega al terminar
这个位置有人了，换个活动吧|Ese sitio está ocupado. Prueba otra cosa
正在忙，空闲后再来吧|Ocupado ahora. Prueba luego
正在工作，空闲后再来吧|Trabajando ahora. Prueba luego
请在原窗口确认或拒绝|Aprueba o rechaza en la ventana original
这是预览，稍后回到实际状态|Vista previa. Pronto vuelve el estado real
快上课了，先核对一下课表。|Pronto hay clase. Mira el horario.
上课时间，小屋放轻动作，陪你看书。|Hora de clase. La cabaña guarda silencio.
今天有学习安排，看看书和便签。|Día de estudio. Repasa libros y notas.
窗外有些冷或在下雨，来杯热咖啡吧。|Frío o lluvia fuera. Hora de un café caliente.
天气暖和，给绿植浇点水。|Hoy hace calor. Riega las plantas.
夜深了，去窗边看看河上的灯。|Es tarde. Mira las luces del río.
课间留点空，喝杯咖啡，陪猫玩一会儿。|Haz una pausa, toma un café, juega con el gato.
天气每 15 分钟更新|El tiempo se actualiza cada 15 minutos
获取失败，5 分钟后重试|Falló, se reintenta en 5 minutos
导入方法见《更新小屋日程》|para importar, ver 更新小屋日程.md
房间里的家具和墙上的东西都能点，右键小人有更多。工作和待确认优先。|Haz clic en muebles y paredes. Clic derecho en alguien para más. El trabajo va primero.
打开小屋对话   ›|Abrir charla   ›
选好人，点活动就开始。三人及以上还可以预约。|Elige personas y una actividad. Con tres o más también puedes planear.
再点一位伙伴，或选「四人一起」。|Elige a alguien más, o Los cuatro.
也可以先约好，约十分钟后再聚。|O planéalo para dentro de unos diez minutos.
选好搭档和活动，就能看到他们的对话。|Elige quién y qué, y su charla aparece aquí.
空闲时也会随机开始。|También empiezan por sí solas.
要不要叫上大家？|¿Invitamos a todos?
聚会进行中，真实工作和待确认随时优先。|Encuentro en curso. El trabajo y las aprobaciones van primero.
按需生成，聊完释放显存。只记小屋对白。|Se genera cuando hace falta y luego libera la GPU.
原创台词模式，不运行模型。|Diálogos incluidos. No se ejecuta ningún modelo.
正在本机生成对白，稍等几秒…|Escribiendo el diálogo en este PC…
记忆、约定或日志保存失败，请检查磁盘。|No se guardaron recuerdos, planes o diario. Revisa el disco.
本次未能保存，检查目录权限。|No se guardó. Revisa los permisos de la carpeta.
今天还没有聚会记录。|Hoy no ha habido encuentros.
聚会结束后，会在这里留下每个人的原话。|Cada encuentro deja aquí su conversación.
新记录标明发起方式，旧记录只显示参与者。|Las entradas nuevas muestran quién empezó.
日志保存失败，请检查磁盘。|No se guardó el diario. Revisa el disco.
记录来自小屋里的对话。|De una charla en la cabaña.
这段对话提前结束，未写入角色记忆。|Esta charla acabó antes y no se recordó.
上方保留当初的邀请和答复。|La invitación y la respuesta originales siguen arriba.
离线的小人可以来客串，卡片仍显示真实状态。|Pueden venir residentes sin conexión. Su ficha muestra el estado real.
只邀请在线且空闲的小人。|Invita solo a quien está conectado y libre.
优先用 4B，显存或内存不够时改用 1.7B。|Prefiere 4B, y 1.7B si falta memoria.
固定用小模型，更省资源，对白会差一些。|Siempre el modelo pequeño. Más ligero, diálogo más simple.
用 4B，显存或内存不够时仍会改用 1.7B。|Usa 4B, y 1.7B si falta memoria.
只用原创台词，不运行模型。|Solo diálogos incluidos. Sin modelo.
自动聚会已关，最小化后也不会自己开始。|Encuentros apagados, también al minimizar.
不会自己开始，约定也要手动赴约。|Nada empieza solo. Inicia los planes a mano.
本地模型已关，后台使用原创台词。|Modelo local apagado. Usa diálogos incluidos.
条件够才用 4B，每十分钟最多一次，其余用原创台词。|4B una vez cada diez minutos; si no, diálogos incluidos.
用 1.7B，每十分钟最多一次，其余用原创台词。|1.7B una vez cada diez minutos; si no, diálogos incluidos.
聚会和赴约照常，只用原创台词，不加载模型。|Los encuentros siguen con diálogos incluidos. Sin modelo.
最小化后暂停活动，恢复窗口时优先补约。|Pausa al minimizar. Después van primero los planes perdidos.
节能避让（电池、全屏、显卡忙）始终有效。|Siempre cede con batería, pantalla completa o GPU ocupada.
到点自动相聚，忙完再赴约。点「现在去」可提前开场。|Quedan a la hora o tras el trabajo. Empezar lo adelanta.
自动聚会已关。点「现在去」仍可手动赴约。|Encuentros apagados. Empezar sigue funcionando.
等他们说好一起做一件事。|Esperando a que planeen algo.
只安排小屋里的活动，不会写入你的日历。|Solo actividades de la cabaña. Tu calendario no cambia.
约定保存失败，请检查磁盘。|No se guardaron los planes. Revisa el disco.
先等当前活动、提醒或课程结束，约定会保留。|Espera a que acabe la actividad o la clase. El plan se conserva.
等一次完整的 AI 聚会，留下第一则回忆。|El primer encuentro completo deja aquí un recuerdo.
已固定，点一下恢复自动收回|Fijada. Clic para plegar sola
到点了，点开手动赴约|ahora, abre para empezar
到点了，等他们有空|ahora, esperando a que estén libres
已有待交接任务|Tarea sin terminar
新任务将替换未完成的交接。仍要新建吗？|Una tarea nueva sustituye el traspaso pendiente. ¿Empezar igualmente?
确认本次协作|Confirmar esta tarea
确认使用付费额度|Confirmar créditos de pago
任务中提到了 Gemini|La tarea menciona a Gemini
Muse 费用提醒|Aviso de presupuesto de Muse
删除记录|Borrar registro
选择本单 PDF|Elige un PDF para esta tarea
移除密钥|Quitar clave
取消这次约定？|¿Cancelar este plan?
保留原来的对话和记忆，取消这一次赴约。|La charla y los recuerdos se quedan. Solo se cancela este plan.
清空这本记忆？|¿Borrar estos recuerdos?
保存失败|No se guardó
未清空记忆。请检查磁盘。|No se borraron los recuerdos. Revisa el disco.
记下了，以后不聊这个 · 撤回|Anotado, tema descartado · Deshacer
记下了，这几句不再说 · 撤回|Anotado, frases descartadas · Deshacer
没存上，过一会儿再试 · 撤回|No se guardó, prueba luego · Deshacer
缓存是反复读取的上下文，所以合计会很大。Claude 的数已经算上帮手。|La caché es contexto releído, por eso los totales parecen altos. Claude incluye ayudantes.
这一单还没有用量。每做完一步记一次，以前的旧任务没有记。|Esta tarea aún no tiene uso. Cada paso terminado añade una entrada.
数字都是 token，AI 按它计字。输入是读的，输出是写的。|Las cifras son tokens, la unidad con que la IA cuenta texto. Entrada es lo que lee, salida lo que escribe.
复用是读过的内容再用一遍，便宜很多。新读是头一次读。|Reutilizado es texto ya leído, mucho más barato. Nuevo es lo leído por primera vez.
写着 — 的，是对方没把数字给全。|Una raya (—) indica que el servicio no dio esa cifra.
Codex 和 Claude 用的是订阅，从这里看不出一单占了额度的百分之几。|Codex y Claude usan tus planes, así que aquí no se ve qué parte de la cuota gastó la tarea.
Gemini 和 Muse 按量收费，这里按 1 美元 = £0.80 估算。Gemini 有免费额度，实际可能不收钱。|Gemini y Muse cobran por uso, calculado aquí a $1 = £0.80. Gemini tiene un nivel gratuito, así que el coste real puede ser cero.
预留是对方没给用量，先按最多的算，不等于已经扣了。费用不清楚是连最多多少也没法算。|Reservado significa que no llegó el uso y se cuenta el máximo; puede no haberse cobrado. Sin aclarar significa que ni el máximo se conoce.
""") | lines("""
一|Lu
二|Ma
三|Mi
四|Ju
五|Vi
六|Sá
日|Do
你|Tú
在忙|con trabajo
不在|fuera
在等你处理请求|te espera
配色|Tema
枫糖|Arce
潮汐|Marea
莓果|Baya
松林|Pino
绿萝|Poto
书柜|Estante
暖灯|Lámpara
鱼缸|Pecera
花瓶|Jarrón
茶几|Mesa
留白|Vacío
6 个安全摆位|6 sitios
自主生活|Sus ideas
保存失败，原布置已保留|No se guardó. Sigue el diseño anterior.
已保存，大小窗都已换装|Guardado. Las dos ventanas están al día.
拖动绿框交换摆件，或先选下方物件再点绿框。|Arrastra un marco verde para cambiar, o elige un objeto y pulsa un marco.
当前布置|Diseño actual
预览中  /  未保存|Vista previa  /  sin guardar
窗边放鱼缸会喂鱼，放花草会浇水。|Junto a la ventana, dan de comer a los peces y riegan las plantas.
四位伙伴  /  六段关系|Cuatro amigos  /  seis vínculos
每对取最近 40 场完整活动|Últimos 40 encuentros completos por pareja
熟悉|Cercanía
默契|Equipo
信任|Confianza
最近一起做了什么|La última vez juntos
等第一次碰面|Aún no se han visto
知心好友|Amigos íntimos
默契搭档|Gran equipo
老朋友|Viejos amigos
刚认识|Nuevos amigos
初见|Recién conocidos
保存失败，会在下次聚会重试。|No se guardó. Se reintentará tras el próximo encuentro.
聊天增进熟悉，游戏和拼图培养默契，守约和为伙伴做准备增加信任。|Charlar da cercanía, juegos y puzles dan equipo, planes cumplidos y favores dan confianza.
奇遇正在上演，等它结束再试。|Hay un hallazgo en marcha. Prueba al terminar.
已有聚会，等这场结束再试。|Hay un encuentro en marcha. Prueba al terminar.
你发起的活动|Lo empezaste tú
空闲时主动准备|Sus propias ideas
各自活动中|Cada cual está a lo suyo
主动准备已暂停，仍然可以手动发起。|Sus ideas están en pausa. Aún puedes empezar una abajo.
有提醒、预览或额度限制，暂缓发起活动。|En espera por un aviso, una vista previa o el cupo.
空闲时的想法|Idea
先留些时间给日常聊天和约定。|Dejando tiempo para charlas y planes.
两人以上有空才能开始。中途忙起来会停下，完成后才会记入关系。|Hacen falta dos o más libres. El trabajo lo detiene. Solo cuentan los encuentros completos.
合拼河岸拼图|Puzle del río
筹备电影夜|Noche de cine
给伙伴送咖啡|Café para alguien
沿用原来的聚会间隔和模型设置，不额外启动推理。|Usa tus ajustes de encuentros y modelo. No ejecuta nada extra.
最近完成|Últimos completos
生活日志  ›|Diario  ›
完成一次主动准备后，记录会出现在这里。|Los encuentros completos aparecen aquí.
咖啡时间|Hora del café
河岸拼图|Puzle del río
沙发影院|Cine en el sofá
忙完来杯热的|Algo caliente tras el trabajo
先从四个角拼起|Primero las esquinas
天黑后更想看电影|Mejor de noche
从咖啡机到沙发|De la cafetera al sofá
从唱片柜到沙发|De los discos al sofá
磨豆冲泡|Moler el café
把咖啡送到沙发|Servir el café
去唱片柜|Ir al estante
取出拼图盒|Sacar el puzle
把拼图带到桌边|Llevarlo a la mesa
拼出码头|Montar el muelle
挑选影片|Elegir película
带回放映碟|Traer el disco
有人刚忙完，送杯咖啡|Alguien acaba de terminar, toca café
天黑了，放一场电影|Ya es de noche, toca película
天凉或刚起床，喝点热的|Hace frío o acaban de despertar, algo caliente
一起动手拼出窗外的河岸|Montar la orilla que se ve por la ventana
给伙伴留一杯咖啡|Guardar un café para alguien
在沙发上看一场电影|Ver una película en el sofá
奇遇图鉴  ›|Hallazgos  ›
图鉴|Colección
额度已用完，暂停奇遇|Cupo agotado, hallazgos en pausa
等这段聊天结束后再来吧|Prueba después de esta charla
先退出动作预览，再来一次|Sal primero de la vista previa
陪读中，到点了再来|Hora de estudio. Prueba al terminar
你正坐在客厅，起身后再来|Estás en el salón. Levántate primero
等处理完待确认事项再来吧|Atiende primero la solicitud pendiente
回到当前奇遇|Volver a la historia actual
随机选个结局|Final al azar
选个结局|Elige un final
尚未遇见|Aún sin ver
稀有|Raro
关上图鉴也会自动继续|Sigue aunque cierres esto
静静看一会儿，故事会自己继续。|Solo mira. La historia avanza sola.
结局未解锁|Final bloqueado
码头边的小故事|Pequeñas historias del muelle
故事会在窗景旁出现。点下面的邮票看线索和已经遇见的结局。|Aparecen junto a la ventana. Pulsa un sello para ver pistas y finales.
不会响铃、弹窗，也不会打断正在工作的角色。|Sin sonidos ni avisos, y sin molestar a quien trabaja.
有工作提醒或正在预览，奇遇已暂停。|En pausa por un aviso de trabajo o una vista previa.
课堂期间不自动开启新故事。|Sin historias nuevas durante las clases.
陪读中或你正坐在客厅，奇遇先等等。|En espera mientras estudias o estás en el salón.
最近记录|Recientes
保存在这台电脑上|Guardado en este PC
本次保存失败，请检查文件权限|No se guardó. Revisa los permisos
未遇见|Sin ver
稀有奇遇|Hallazgo raro
第一段故事结束后，会在这里留下纪念。|Tu primera historia completa se guardará aquí.
剧情|Historia
混合|Mixto
安静|Tranquilo
互动|Interactivo
全部自动上演|Todas avanzan solas
大多自动上演，偶尔请你挑结局|Casi siempre solas, a veces eliges tú
每次都能选，不操作也会继续|Siempre puedes elegir, o solo mirar
频率|Ritmo
仅手动触发|Solo a mano
约 15–25 分钟|Cada 15–25 min
约 5–10 分钟|Cada 5–10 min
约 1–3 分钟|Cada 1–3 min
仅在小屋可见时计时。点窗景仍可打开日程，按 Esc 收起图鉴。|Solo cuenta con la cabaña a la vista. La ventana sigue abriendo la agenda. Esc cierra esto.
看团队成品和验收清单，也能自己放书|Resultados del equipo, controles y tus libros
把书拆成问答卡，到该复习那天提醒你|Hace tarjetas con tus libros y te avisa de repasar
每晚一集短剧，看简介，也能重温|Un episodio corto cada noche, y repeticiones
你的小人进屋坐下，和他们说话|Siéntate y habla con ellos
看拼到第几块了，也能叫他们来拼|Mira el puzle o pídeles que sigan
选 15 到 45 分钟，他们陪你看书|De 15 a 45 minutos, leen contigo
每天浇一次水，长满了能采来泡茶|Riégala a diario y luego haz té
每次合照留一张，配一句当时的话|Cada foto de grupo, con una frase de ese día
贴张便条，小人看到会走过去回|Deja una nota y alguien vendrá a responder
周日晚上，Muse 写好这周的小结|Muse resume la semana el domingo por la noche
存档每天自动打包，也能马上备份|Copia diaria de tus datos, o hazla ahora
一起拼的拼图|Puzle
窗台的薄荷|Menta
都看过了|Todo visto
没看过|Nuevo
‹ 上一页|‹ Anterior
下一页 ›|Siguiente ›
每天第一次打开小屋时自动留一份|Una copia al día, al abrir
正在备份…|Copiando…
还没有备份。|Aún no hay copias.
关掉再打开小屋，或点下面的「立即备份」。|Vuelve a abrir la cabaña o pulsa «Copiar ya».
包含记忆、日程和书架。新备份排除密钥、用量历史和任务交接。|Recuerdos, agenda y libros. Sin claves, historial de uso ni traspasos.
打开存档文件夹|Carpeta de datos
清理旧交接|Borrar traspasos
退回旧版本…|Volver atrás…
要恢复时：先关掉小屋，把某一份里的文件解压到存档文件夹，覆盖同名的就行。|Para restaurar: cierra la cabaña, descomprime una copia en la carpeta de datos y reemplaza los archivos.
备份里大多是明文，请勿公开。书架加了密，只有这台电脑上你的账户能打开。旧版备份可能还留着加密的任务交接。|Casi todo es texto legible, así que no lo compartas. Los libros están cifrados para tu cuenta en este PC. Las copias antiguas aún pueden tener un traspaso cifrado.
对新版不满意，可以点「退回旧版本」，会再问你一次，现在这版也会先留好。|¿No te gusta la versión nueva? Elige «Volver atrás». Pregunta antes y guarda una copia de esta versión.
从所有旧版小屋备份中移除协作交接副本？|¿Quitar los traspasos de todas las copias antiguas?
这会永久移除各份备份中的 last.bin，可能涉及不同任务。当前任务、书架和其他备份内容不变。|Esto borra last.bin de cada copia para siempre y puede afectar a varias tareas. La tarea actual, los libros y el resto de las copias no cambian.
正在清理旧交接…|Borrando traspasos antiguos…
清理中断，请检查备份。已完成的清理不会撤销。|Se interrumpió. Revisa las copias. Lo ya borrado sigue borrado.
清理未完成，请核对备份。|No se completó. Revisa las copias.
打不开文件夹。|No se puede abrir la carpeta.
打开退回工具？|¿Abrir la herramienta para volver atrás?
会弹出一个小窗口，让你选全部退回，还是只退程序、保留新的记忆。选了才会动。|Una ventana pequeña permite volver atrás del todo, o solo el programa y conservar los recuerdos nuevos. Nada cambia hasta que elijas.
打不开退回工具。|No se puede abrir la herramienta.
备份文件夹是链接|la carpeta de copias es un enlace
备份过大或含重名条目|la copia es demasiado grande o tiene entradas repetidas
写出来的备份和存档对不上|la copia no coincide con los datos
没有写入权限|sin permiso de escritura
磁盘满了|el disco está lleno
等一下就有人来看|Alguien vendrá pronto a leerla
大家都在忙，便条先留着|Todos tienen trabajo. La nota esperará
先写点什么，再贴上去。|Escribe algo primero.
没存上，过一会儿再试一次。|No se guardó. Prueba más tarde.
刚才没存上，正在重试。|No se guardó, reintentando.
刚才没存上，正在重试|No se guardó, reintentando
写一句，他们空了就来看|Escribe algo. Lo leerán cuando puedan
小人会走到秘书室看便条，再回你一两句。|Alguien irá a la oficina, la leerá y te contestará.
板上还空着|Aún no hay nada
随便写点什么，今天过得怎么样也行。|Escribe lo que sea, aunque solo sea cómo te fue el día.
‹ 较新|‹ Nuevas
较早 ›|Antiguas ›
早报|Mañana
确定撕掉|Arrancar
本地聊天关着|La charla local está apagada
没找到本地模型|No hay modelo local
电脑在用电池|Con batería
有程序在全屏|Hay un programa a pantalla completa
内存不够|Falta memoria
显卡正忙|La GPU está ocupada
这句没写好|Esa frase salió mal
小屋最小化了|La cabaña está minimizada
本地模型没回应|El modelo local no respondió
大家先散了，各自回去看书|Todos se van a leer
陪读结束|Estudio terminado
还不到一分钟，这次没记。|Menos de un minuto, no cuenta.
到点任务栏会闪一下|Al acabar parpadea la barra de tareas
到点会响一次|Al acabar suena un aviso
再来一段|Otra vez
开始以后，小人各自回书房看书，不聚会也不打扰你。|Al empezar, cada cual lee en su cuarto. Sin encuentros ni interrupciones.
看多久|Tiempo
日程里暂时没有课和任务，自己写就行|No hay clases ni tareas. Escribe la tuya
标题藏起来了，自己写就行|Títulos ocultos. Escribe el tuyo
自己写|Otra cosa
大家都回书房看书了。关掉这个窗口也照样计时。|Todos están leyendo. El tiempo sigue aunque cierres esta ventana.
确定结束|Terminar
接着看|Seguir
黑|Negro
深棕|Marrón
栗|Castaño
亚麻|Rubio
灰|Gris
酒红|Vino
鹅黄|Amarillo
藏青|Marino
奶白|Crema
松绿|Verde
粉|Rosa
先写一句再说。|Escribe una línea primero.
你已经起身了，想回来随时坐下|Te has levantado. Vuelve cuando quieras
先自己坐会儿，看看河景|De momento solo tú. Disfruta del río
再坐一会儿|Volver a sentarse
想说什么都行|Di lo que quieras
叫名字就由那位来答，不叫就看谁先接话。|Usa un nombre para preguntar a alguien, o deja que conteste cualquiera.
‹ 更早|‹ Antiguos
更新 ›|Nuevos ›
说|Decir
一起做|Juntos
看一集连载|Ver un episodio
关掉窗口也算起身。说过的话会留着，下次还能翻到。|Cerrar la ventana es levantarse. Lo que digas se guarda.
话先记着，看完书再聊。|Anotado. Hablamos después del estudio.
没人空着，话先记下了。他们来了会接。|Nadie está libre. Contestarán al llegar.
他们正玩着，想说什么照样说。|Están jugando. Puedes hablar igual.
回车就能说。十分钟没动静，大家会散。|Pulsa Intro para hablar. Tras diez minutos en silencio, todos se van.
选了就换上，下次坐下还是这一身。|Se ve al momento y se guarda.
陪读中，大家在看书|Hora de estudio, todos leen
陪读中，到点了再一起玩。|Hora de estudio. Luego jugáis.
他们正在聚会，散了再来。|Están en un encuentro. Prueba más tarde.
得有两位空着才行，等他们忙完吧。|Antes tienen que estar libres dos de ellos.
主人想一起|Quieres unirte
刚插下的小枝|un esqueje
冒新芽了|primeros brotes
小苗|una plantita
长开了|se extiende
满满一盆|maceta llena
可以采了|lista para cortar
伦敦的夜|Londres de noche
窗边的猫|El gato en la ventana
泰晤士河上的渡船|El ferri del Támesis
屋顶花园|Jardín en la azotea
雪天的轻轨|El DLR en la nieve
格林尼治的傍晚|Greenwich al atardecer
最后几块拼上才看清，栏杆边站着四个人。|Las últimas piezas mostraron a cuatro personas en la barandilla.
最后几块是一只知更鸟，猫一直盯着它。|Las últimas piezas eran un petirrojo. El gato no le quitaba ojo.
最后几块里探出一只海豹。|En las últimas piezas asomó una foca.
花箱底下睡着一只狐狸。|Había un zorro dormido bajo la jardinera.
高架桥底下堆了一个雪人。|Había un muñeco de nieve bajo el viaducto.
山坡上有一只小鹿。|Había un cervatillo en la colina.
先等他们这一场聚完。|Espera a que acabe este encuentro.
大家正在陪读，读完再来。|Hora de estudio. Prueba al terminar.
他们一起做的，都留在这儿|Todo lo que han hecho juntos
这就去准备。|Preparándose.
这就去站好。|Colocándose.
主人请大家拼图|Pediste un puzle
拼一会儿|Hacer un rato
拼完了|Terminado
正在拼|En curso
还没拼到|Aún no
还没开始。下次他们一起拼图，就从四个角拼起。|Sin empezar. La próxima vez comenzarán por las esquinas.
回到茶几上|Puzle actual
长成了。下次他们喝咖啡，会先采一把泡茶。|Ya creció. En el próximo café cortarán un poco para té.
今天浇过了|Ya regada hoy
浇水|Regar
摘了薄荷，泡一壶茶|Cortaron menta para una tetera
采来泡茶|Cortar para té
最近一周谁浇了水|Esta semana la regaron
长到「可以采了」，他们就会采一把泡茶，剪回小苗再长。|Cuando esté lista, cortan un poco para té y vuelve a crecer.
小人浇花的时候会顺手给它浇一点。几天没人管会蔫，不会死。|La riegan con las demás plantas. Puede ponerse mustia, pero nunca muere.
今天已经浇过了。|Hoy ya está regada.
浇好了。|Regada.
拍一张|Hacer una foto
还没有合照。他们拍了，就会贴在这里。|Aún no hay fotos. Las nuevas aparecerán aquí.
‹ 新一点|‹ Nuevas
早一点 ›|Antiguas ›
抽问题|test
这次的记录没存上，请检查磁盘空间。|No se guardó. Revisa el espacio en disco.
这本书删了，这一轮先停。|Se borró ese libro, la ronda se detiene.
练过的卡会隔 1、3、7、14、30 天再来问一次。|Las tarjetas vuelven a los 1, 3, 7, 14 y 30 días.
今天该复习|Para hoy
开始|Empezar
去挑|Elegir
挑一本书|Elige un libro
把书里的「词：解释」和问答拆成卡，马上能练。免费。|Hace tarjetas con términos y preguntas de un libro. Gratis.
只练常错|Las difíciles
还没有常错的卡。|Aún no hay tarjetas difíciles.
想要更难的题|Preguntas más duras
请 Claude 看着书出题，Codex 再逐题追问。最多 2 次请求，会用套餐额度，每次都先问你，你同意才开始。|Claude escribe preguntas de un libro y Codex añade otras. Hasta 2 solicitudes de tu cupo. Siempre pregunta antes.
去出题|Preparar
卡片和记录只加密存在这台电脑上。|Tarjetas y resultados cifrados, solo en este PC.
书架还空着。团队做完一单会自动上架，也可以自己放一份笔记或课件。|Aún no hay libros. Aquí llegan las tareas de equipo terminadas, o añade tus apuntes o diapositivas.
去书架放一本|Añadir un libro
没拆出现成的卡|sin tarjetas listas
请 Claude 出题|Pedir a Claude
练习|Practicar
‹ 回首页|‹ Inicio
回首页|Inicio
「请 Claude 出题」会用团队额度，另外确认。其余都免费。|«Pedir a Claude» usa tu cupo y pregunta antes. Lo demás es gratis.
《这本书》|Este libro
没有拆出现成的卡。|No hay tarjetas listas.
免费拆卡只认两种写法。一种是加粗的词后面跟着解释，另一种是先写「问：」、下一行写「答：」。这本书里没有。|Las tarjetas gratis necesitan uno de dos formatos: un término en negrita con su significado, o una línea con 问： y la siguiente con 答：. Este libro no tiene ninguno.
可以请 Claude 看着这本书出题，Codex 再追问。最多 2 次请求，会用套餐额度，先确认再开始。|Claude puede escribir preguntas de este libro y Codex añadir otras. Hasta 2 solicitudes de tu cupo, tras tu confirmación.
请 Claude 出题、Codex 追问|Pedir a Claude y Codex
换一本|Otro libro
再来一次|Otra vez
新卡|Nueva
先在心里答一遍。|Responde primero de cabeza.
出处|Fuente
Codex 追问|Codex pregunta
Codex 提醒|Aviso de Codex
明天再问|otra vez mañana
这轮末尾再来一次|otra vez en esta ronda
按 1、2、3 自评。|Puntúa con 1, 2 o 3.
空格看答案。|Espacio muestra la respuesta.
这一轮练完了|Ronda terminada
再练没记住的|Repasar fallos
再来一轮|Otra ronda
模糊|Dudosa
记得|La sé
忘了|Olvidada
以前的抽问记录打不开，已经另存，从今天重新记。|El registro anterior no se puede abrir. Se apartó y hoy empieza uno nuevo.
抽问暂时打不开。|El test no se puede abrir ahora.
协作|Equipo
文献|Bibliografía
辩论|Debate
自己放的|Tuyo
没有名字|Sin título
主笔稿|Borrador
修订稿|Versión revisada
检索结果|Resultados
附注|Notas
这本是你自己放进来的，没有协作过程。|Lo añadiste tú, así que no hay pasos.
用到的资料|Fuentes usadas
还没有内容，先粘贴或选一个文件。|Nada que guardar. Pega texto o elige un archivo.
文件超过 4 MB，请拆开再放。|El archivo pasa de 4 MB. Divídelo primero.
认不出这个文件的文字，请另存为 UTF-8 再试。|No se puede leer el texto. Guárdalo en UTF-8 y prueba otra vez.
PDF 读取失败，请检查文件。|No se puede leer el PDF. Revisa el archivo.
成果|Resultado
这份还没存进书架，关掉就没了。要关吗？|Aún no está guardado en Libros y se perderá. ¿Cerrar igualmente?
这本书已经不在书架上了。|Este libro ya no está en el estante.
新|Nuevo
没有找到。换个词试试。|Nada. Prueba con otra palabra.
团队协作每做完一单，会自动收进这里：最终成品、每一步原文、用量和费用都在。|Cada tarea de equipo terminada se guarda aquí con su resultado, sus pasos, el uso y el coste.
也可以点「放一本书」，把笔记或课件放进来，拿去抽问。|Con «Añadir libro» también puedes meter apuntes o diapositivas y hacerte un test.
只加密存在这台电脑的当前账户里。换电脑前请先导出。|Cifrado para tu cuenta en este PC. Exporta antes de cambiar de ordenador.
改好了|Listo
没有用量记录|sin uso registrado
用量和费用|Uso
粘贴文字，或选 .txt、.md、.pdf。不派单，不联网。|Pega texto o elige un .txt, .md o .pdf. No se envía nada.
书名|Título
选文件…|Archivo…
PDF 页码|Páginas
如 2-8，空着读全部，最多 80 页|p. ej. 2-8. Vacío: todas, hasta 80
已复制这一页。|Página copiada.
导出这本书|Exportar este libro
没有导出。|No se exportó.
写不进那个位置，换个文件夹再试。|No se puede escribir ahí. Prueba otra carpeta.
成品|resultado
每一步原文|todos los pasos
书名不能空着。|El título no puede quedar vacío.
没存上，请检查文件夹权限。|No se guardó. Revisa los permisos de la carpeta.
这次没存下来，请检查文件夹权限。|No se guardó. Revisa los permisos de la carpeta.
删了找不回来。它的抽问卡和练习记录也一起删。|No se puede deshacer. También se borran sus tarjetas y resultados.
要留一份的话，先点「导出 .md」。|Para guardar una copia, exporta primero.
没删掉，请检查文件夹权限。|No se borró. Revisa los permisos de la carpeta.
所有文件|Todos los archivos
笔记和课件|Apuntes y diapositivas
选一份文件|Elige un archivo
框里已经有内容，换成这个文件吗？|¿Cambiar el texto del cuadro por este archivo?
正在这台电脑上读 PDF，扫描页会慢一点…|Leyendo el PDF en este PC. Los escaneos tardan más…
打不开这个文件。|No se puede abrir este archivo.
已停止读取。|Lectura detenida.
没存上，请检查磁盘空间和文件夹权限。|No se guardó. Revisa el disco y los permisos.
放好了。可以拿去抽问。|Añadido. Ya puedes hacerte un test.
先等他们聚完这一场。|Espera a que acabe este encuentro.
大家正在陪读，读完再看。|Hora de estudio. Míralo al terminar.
开场啦，回客厅看。|Ya empieza. Ve al salón.
每晚一集，傍晚五点以后开演|Un episodio por noche, desde las 17 h
已演完|terminada
还没开始|sin empezar
换成这部|Cambiar a esta
客厅里正聚着，等这一场结束再放。|El salón está en uso. Espera a que acabe el encuentro.
演完才算这一集，中途停了下次重来。|Un episodio cuenta al terminar. Si se corta, la próxima vez empieza de nuevo.
五部都演完了，下一个晚上接着重温。|Las cinco han terminado. Mañana por la noche siguen las repeticiones.
五部都演完了，每晚挑一集很久没看的。|Las cinco han terminado. Cada noche se repite un episodio.
他们有空就会自己开演，也可以现在就放。|Lo ponen cuando están libres, o ponlo tú ahora.
傍晚五点以后他们会自己开演，也可以现在就放。|Lo ponen después de las 17 h, o ponlo tú ahora.
停着|en pausa
在演|en curso
没看|sin ver
演完|vista
未放映|Aún sin emitir
看过，那天的记录没留下来。|Visto, pero no queda registro de ese día.
重温|Repetir
太空旅途|Viaje espacial
海边谜案|Misterio en la costa
雪夜冒险|Aventura en la nieve
海底奇遇|Cuento submarino
街角喜剧|Comedia de barrio
最慢的一艘货船上，老船长和新来的机修工小满，运着一只不许打开的箱子。|En el carguero más lento que existe, un viejo capitán y una mecánica nueva llevan una caja que nadie puede abrir.
阿岚接手一座旧灯塔。每晚两点十分，海上总有一盏灯跟她打招呼。|Una nueva farera se hace cargo de un viejo faro. Cada noche a las dos y diez, una luz la saluda desde el mar.
末班车开往山顶的雪线站。列车员小樵数来数去，车尾多出了一节。|El último tren sube hasta la nieve. El revisor siempre cuenta un vagón de más.
漂流瓶都会寄到海底邮局。见习邮差小贝收到一封信，地址只写着「最深处」。|Las botellas del mar acaban en una oficina de correos submarina. Una carta solo dice «lo más hondo».
阿圆的面包店夜夜失窃。小偷每次只拿一样，还要留下一张评语。|Roban en una panadería cada noche. El ladrón se lleva una sola cosa y deja una reseña.
窝在沙发上聊天|Charla en el sofá
这周就记到这儿。|Eso es todo por esta semana.
写好了，放进柜子里。|Escrito y archivado.
下周日晚上再写一份。|Otro el próximo domingo por la noche.
好，这一页归档。|Listo, archivo esta página.
短剧|Episodios
这周还没有记录。小人们聚过一场，这里就会开始写。|Nada esta semana. El resumen empieza tras el primer encuentro.
‹ 上一周|‹ Anterior
下一周 ›|Siguiente ›
已复制|Copiado
草稿，周日 18:00 定稿|Borrador, listo el domingo a las 18:00
听到的几句|Se oyó
还记下了|También anotado
下周|Próxima semana
还在写，周日晚上定稿。|Aún se escribe. Listo el domingo por la noche.
没露面|sin aparecer
每天用量|Por día
上周的周报写好了，在文件柜里。|El resumen de la semana pasada está en el archivador.
上周的小屋周报好了，点文件柜就能看！|Ya está el resumen de la semana pasada. ¡Pulsa el archivador!
明天就有一个截止，今天先看它。|Mañana vence algo, así que míralo hoy.
最近的截止是明天，留点时间给它！|La próxima entrega es mañana. ¡Resérvale tiempo!
窗台的薄荷长满了，能摘了。|La menta de la ventana está lista para cortar.
薄荷今天可以摘了，能泡茶！|La menta está lista hoy. ¡Hora del té!
小屋刚打开，等几秒再试。|La cabaña acaba de abrirse. Prueba en unos segundos.
Codex 每周额度用完了，等重置后再聚。|Cupo semanal de Codex agotado. Los encuentros esperan al reinicio.
正在预览动作，等它结束再试。|Hay una vista previa. Prueba al terminar.
团队正在干活，做完再试。|El equipo está trabajando. Prueba al terminar.
先等他们聊完，或点「结束这段」。|Espera a que acaben, o elige «Acabar charla».
本地模型已关闭|Modelo local apagado
记下了，以后不聊这个|Anotado, tema fuera
记下了，这几句不再说|Anotado, frases fuera
没存上，过一会儿再试|No se guardó, prueba luego
撤回|Deshacer
准备完成|Preparado
临时散场，稍后再约|Interrumpido, se planeará otra vez
保留原来的搭档，有空时优先补约。|Las mismas personas, primero cuando estén libres.
已错过，自动聚会关闭时可手动补约。|Perdido. Empiézalo a mano mientras no haya encuentros.
每人保留最近 80 则。新记忆摘自完整对话和赴约现场。|Hasta 80 cada uno, de charlas completas y planes cumplidos.
智能模式优先 4B，资源紧张时改用 1.7B 或原创台词。|Auto prefiere 4B, luego 1.7B o los diálogos incluidos.
有待处理提醒，稍后再聚。|Hay algo que atender primero.
这份约定已经结束。|Este plan ya terminó.
这个活动暂不可用。|No disponible ahora mismo.
请选择一种准备活动。|Elige una de las actividades preparadas.
有课或正在喝咖啡，稍后再试。|Clase o café. Prueba más tarde.
先给快到时间的约定留座。|Va a empezar un plan. Tiene prioridad.
暂时约不了这个活动。|Ahora no se puede planear.
请选择三人或四人。|Elige a tres o cuatro personas.
等原来的搭档都有空再赴约。|Espera a que las mismas personas estén libres.
等四人都有空再聚，离线角色需要开启客串。|Los cuatro deben estar libres. Sin conexión, activa Invitados.
等三人都有空再聚，离线角色需要开启客串。|Los tres deben estar libres. Sin conexión, activa Invitados.
这对搭档暂时没空，换一组试试。|Esos dos no están libres. Prueba otra pareja.
等有两位小人能参加时再聚。|Antes tiene que haber dos residentes libres.
请选择不同的搭档。|Elige a dos personas distintas.
串门需要一位访客和一位主人。|Una visita necesita invitado y anfitrión.
先让他们喝完咖啡。|Deja que terminen el café.
大家已约好啦，点「约定」就能查看或提前赴约。|Ya está planeado. Mira «Plan» para verlo o empezar antes.
Claude 额度|Cupo de Claude
只存在这台电脑上|Se queda en este PC
Claude 不在电脑上留额度记录，要照官方页面填一次。打开 Claude 的「设置 → 用量」，或在 Claude Code 里输入 /usage。|Claude no guarda el cupo en tu PC, así que cópialo una vez. Abre «Configuración → Uso» en Claude, o escribe /usage en Claude Code.
已用|Usado
几点重置|Reinicio a las
周几重置|Reinicio el
小时|h
分|min
没在用就空着。右边填还有多久重置。|Déjalo vacío si no lo usas. A la derecha, cuánto falta para el reinicio.
之后按这台电脑上的用量往后估，写成「约」。网页和手机上用掉的算不进来，差得多了就再填一次。|Desde aquí se calcula con el uso en este PC y se marca con ~. La web y el móvil no cuentan. Si se desvía, escríbelo otra vez.
每周已用填 0 到 100 的数。|Para la semana, escribe un número de 0 a 100.
选周几，再写几点重置，比如 16:00。|Elige el día y escribe la hora, por ejemplo 16:00.
5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。|Para 5 horas, escribe el uso y el tiempo que queda. Deja los tres vacíos si no lo usas.
没存上，请检查存档文件夹。|No se guardó. Revisa la carpeta de datos.
记下了，卡片已经更新。|Guardado. La ficha está al día.
温柔细心，先问清楚再帮忙，会注意到小细节，偶尔轻声打趣。|Amable y con cuidado. Primero pregunta y luego ayuda. Se fija en los detalles y bromea en voz baja.
务实，话少，说做就做，一本正经地开玩笑，输了嘴硬，不说技术术语。|Va a lo práctico, habla poco y cumple. Bromea muy en serio y nunca admite que perdió.
好奇，爱顺着别人的话往下想，偶尔问一个出人意料的小问题。|Con curiosidad. Sigue las ideas de los demás y a veces hace una pregunta inesperada.
活泼俏皮的插画师，点子多，爱拉着大家试新鲜事。|Ilustra con alegría, tiene muchas ideas y anima a todos a probar cosas nuevas.
""")

ACTS = {k: tuple(v.split("|")) for k, v in table("""
冲咖啡|Haciendo café|a hacer café;喝咖啡|Tomando café|a tomar café;陪猫玩|Jugando con el gato|a ver al gato;浇花|Regando las plantas|a regar las plantas;喂鱼|Dando de comer|a dar de comer;伸懒腰|Estirándose|a estirarse;听唱片|Oyendo un disco|a poner un disco;翻书|Hojeando libros|a hojear libros;看日程|Mirando la agenda|a mirar la agenda;看河景|Mirando el río|a ver el río;观星|Mirando estrellas|a ver estrellas;写便签|Escribiendo una nota|a escribir una nota;歇一会儿|Descansando|a descansar;看便条|Leyendo notas|a leer notas;陪你坐坐|Haciéndote compañía|a hacerte compañía;看书|Leyendo|a leer
看电影|Viendo una película|a ver una película;拼图|Haciendo un puzle|a hacer un puzle;写卡片|Escribiendo tarjetas|a escribir tarjetas;玩游戏|Jugando|a jugar;拍合照|Haciendo una foto|a hacer una foto;串门|De visita|de visita;聊天|Charlando|a charlar;招待客人|Recibiendo visita|a recibir visita;走到咖啡机|Yendo por café|por café;磨豆冲泡|Moliendo café|a moler café;把咖啡送到沙发|Sirviendo café|a servir café;一起喝咖啡|Tomando café|a tomar café;去唱片柜|Junto a los discos|a los discos;取出拼图盒|Sacando el puzle|por el puzle;把拼图带到桌边|Trayendo el puzle|por el puzle;拼出码头|Haciendo el puzle|a hacer el puzle;走到唱片柜|Junto a los discos|a los discos;挑选影片|Eligiendo película|a elegir película;带回放映碟|Trayendo la película|por la película
写文件|Escribiendo archivos|a escribir archivos;翻资料|Leyendo archivos|a leer archivos;运行命令|Ejecutando comando|a ejecutar un comando;上网查资料|Buscando en la web|a buscar en la web;安排帮手|Guiando ayudantes|a guiar ayudantes;思考|Pensando|a pensar;写回复|Escribiendo respuesta|a responder;用工具|Usando herramienta|a usar una herramienta;等帮手完成|Esperando ayudantes|a esperar;协调帮手|Dirigiendo ayudantes|a dirigir ayudantes;操作电脑|Usando el PC|a usar el PC;等待任务|Esperando tarea|a esperar
""").items()}

RULES = {
    "Claude revision {1}": "Revisión {1} de Claude",
    "revision {1}": "revisión {1}",
    "Revision no. {1}": "Corrección n.º {1}",
    "{1} on this PC · {t2}": "{1} en este PC · {t2}",
    "Claude finished. Issues {1} → {2}.": "Claude terminó. Problemas {1} → {2}.",
    "The check did not improve or found new problems ({1} → {2}). Original kept.": "La comprobación no mejoró o halló problemas nuevos ({1} → {2}). Se conserva el original.",
    "{t1} Nothing was sent.": "{t1} No se envió nada.",
    "{t1} This revision could not be saved. Copy the result first.": "{t1} No se pudo guardar esta revisión. Copia antes el resultado.",
    "Muse's £{1} monthly budget is used up. Paused until next month, London time.": "El presupuesto mensual de £{1} de Muse se agotó. En pausa hasta el mes próximo, hora de Londres.",
    "Life in {t1}": "La vida en {t1}",
    "{t1} time only": "Solo hora de {t1}",
    "{t1} · Preview": "{t1} · Vista previa",
    "Updated {1}": "Actualizado {1}",
    "{1} memory": "{1} de memoria",
    "Claude quota estimated, checked {d1}": "Cuota de Claude estimada, comprobada {d1}",
    "Claude quota estimated": "Cuota de Claude estimada",
    "Waiting for {1} · {t2}. You can stop at any time.": "Esperando a {1} · {t2}. Puedes detenerlo cuando quieras.",
    "Up to {n1:request|requests} · Codex max {2} · {t3}": "Hasta {n1:llamada|llamadas} · Codex máx. {2} · {t3}",
    "Up to {n1:request|requests} · Codex max {2}": "Hasta {n1:llamada|llamadas} · Codex máx. {2}",
    "{t1} ≤ {2} words": "{t1} ≤ {2} pal.",
    "{t1} ≤ {2} chars": "{t1} ≤ {2} car.",
    "{t1} ≥ {2} words": "{t1} ≥ {2} pal.",
    "{t1} ≥ {2} chars": "{t1} ≥ {2} car.",
    "2,400 chars": "2400 car.",
    "Revision  {t1}": "Cambios  {t1}",
    "Search off": "Sin búsqueda",
    "Search on": "Con búsqueda",
    "Uses {n1:selected source|selected sources}, not the bookshelf.": "Usa {n1:fuente elegida|fuentes elegidas}, no el estante.",
    "{1} argues against. Both open separately.": "{1} va en contra. Abren por separado.",
    "{l1} not ready. Nothing was sent. Set it up, then start again.": "{l1} no está listo. No se envió nada. Configúralo y empieza de nuevo.",
    "Muse hit the {1}-token output limit, paused. Resume costs again.": "Muse llegó al límite de {1} tokens de salida, en pausa. Reanudar vuelve a costar.",
    "Muse has used 80% of the monthly budget. {t1}": "Muse ha usado el 80 % del presupuesto mensual. {t1}",
    "Muse's monthly budget is used up, paused. {t1}": "El presupuesto mensual de Muse se agotó, en pausa. {t1}",
    "Cannot find the {1} command-line program.": "No se encuentra el programa de línea de comandos de {1}.",
    "{1} returned an incomplete result, paused.": "{1} dio un resultado incompleto, en pausa.",
    "{1} timed out, paused.": "{1} tardó demasiado, en pausa.",
    "{1} hit a usage limit. Check the quota.": "{1} llegó a un límite de uso. Revisa la cuota.",
    "{1} failed (exit code {2}). Check sign-in, version and quota.": "{1} falló (código {2}). Revisa el acceso, la versión y la cuota.",
    "{1} returned error {2}. Check the key, access and billing.": "{1} devolvió el error {2}. Revisa la clave, el acceso y el pago.",
    "{1}'s reply was incomplete, stopped.": "La respuesta de {1} quedó incompleta, detenido.",
    "{1} request failed. Check the network, sign-in and API version.": "Falló la solicitud a {1}. Revisa la red, el acceso y la versión de la API.",
    "Remove the {1} key from this PC?": "¿Quitar la clave de {1} de este PC?",
    "Clears only {1}'s long-term memories. Everyone else's and the last 20 chats stay.": "Borra solo los recuerdos de {1}. Se quedan los de los demás y las últimas 20 charlas.",
    "{1} key removed.": "Clave de {1} quitada.",
    "{1} key encrypted and saved.": "Clave de {1} cifrada y guardada.",
    "{1}Checks: {t2}.": "{1}Controles: {t2}.",
    "Local chat failed {1} times. See error.log": "La charla local falló {1} veces. Ver error.log",
    "Failed {1} times. See why": "Falló {1} veces. Ver por qué",
    "About every {1} minutes, never during class.": "Cada {1} minutos más o menos, nunca en clase.",
    "Built-in lines   ·   premiere": "Diálogos incluidos   ·   estreno",
    "Built-in lines": "Diálogos incluidos",
    "page {1} / {2}": "página {1} / {2}",
    "Peak {1}:00": "Máx. {1}:00",
    "Peak {1}": "Máx. {1}",
    "Replies: Claude {1}, Codex {2}": "Respuestas: Claude {1}, Codex {2}",
    "{t1} tokens": "{t1} tokens",
    "used on {n1:day|days}": "usado {n1:día|días}",
    "total {t1}": "total {t1}",
    "{1} {t2} quota has reset": "{1}: cuota reiniciada ({t2})",
    "{t1} quota has reset": "Cuota reiniciada ({t1})",
    "0% left this week": "Resta 0 % esta semana",
    "Approve or decline in the original window   {t1}": "Aprueba o rechaza en la ventana original   {t1}",
    "Go to {1} to respond": "Ve a {1} para responder",
    "{1} saw your note and will reply later": "{1} vio tu nota y responderá luego",
    "{1} left a note: {t2}": "{1} dejó una nota: {t2}",
    "{1} left a note": "{1} dejó una nota",
    "{1} replied: {2}": "{1} respondió: {2}",
    "{1} replied": "{1} respondió",
    "Muse posted today's briefing: {t1}": "Boletín de hoy de Muse: {t1}",
    "{n1:card|cards} to review today": "{n1:tarjeta|tarjetas} para repasar hoy",
    "New book: {1}": "Libro nuevo: {1}",
    "Rerun tonight: Ep {1}": "Esta noche se repite: ep. {1}",
    "Tonight: Ep {1}": "Esta noche: ep. {1}",
    "Ep {1}": "Ep. {1}",
    "{t1}, Ep {2}": "{t1}, ep. {2}",
    "{1} min left": "quedan {1} min",
    "{1} minutes done. Rest for {2}": "{1} minutos. Descansa {2}",
    "Your last focus session finished: {1} min": "Terminó tu última sesión de estudio: {1} min",
    "in {1} min": "en {1} min",
    "Start {1} min": "Empezar {1} min",
    "{1} min": "{1} min",
    "{1}h {2}m": "{1} h {2} min",
    "{1}h": "{1} h",
    "{n1:day|days}": "{n1:día|días}",
    "{n1:helper|helpers}": "{n1:ayudante|ayudantes}",
    "{1}:00": "{1}:00",
    "at {1}": "a las {1}",
    "until {1}": "hasta {1}",
    "since {1}": "desde {1}",
    "until {d1}": "hasta {d1}",
    "Out ~{r1}": "Fin ~{r1}",
    "Resets {r1}": "Reinicio {r1}",
    "{n1:cost|costs} unclear": "{n1:coste|costes} sin aclarar",
    "up to {1} more held": "hasta {1} más reservado",
    "up to {1} held": "hasta {1} reservado",
    "{t1} paused": "{t1} en pausa",
    "{t1} held": "{t1} reservado",
    "month {t1}": "mes {t1}",
    "{1}% left": "resta {1} %",
    "wind {1}": "viento {1}",
    "Sunrise {1}": "Amanece {1}",
    "Sunset {1}": "Anochece {1}",
    "{1} reading": "dato de {1}",
    "{n1:item|items}": "{n1:entrada|entradas}",
    "{n1:source|sources}": "{n1:fuente|fuentes}",
    "{1} to come": "{1} por venir",
    "{n1:step|steps} done": "{n1:paso listo|pasos listos}",
    "{n1:task|tasks} back": "{n1:tarea|tareas} atrás",
    "Plans  {1}": "Planes  {1}",
    "Agreed {1}": "Acordado {1}",
    "due {1}": "previsto {1}",
    "done {1}": "hecho {1}",
    "Done {1}": "Hecho {1}",
    "{t1} (preview)": "{t1} (vista previa)",
    "Meetups {t1}": "Encuentros {t1}",
    "Guests {t1}": "Invitados {t1}",
    "Model {t1}": "Modelo {t1}",
    "Minimized {t1}": "Minimizada {t1}",
    "Off to visit {1}…": "De visita con {1}…",
    "{t1}, meeting up…": "{t1}, quedando…",
    "Finding a seat for {t1} again…": "Buscando sitio para repetir {t1}…",
    "Finding a seat for {t1}…": "Buscando sitio para {t1}…",
    "Guest · {a1}": "Visita · {a1}",
    "Guest · {t1}": "Visita · {t1}",
    "Waiting for {1}": "Esperando a {1}",
    "Writing {1}": "Escribiendo {1}",
    "Reading {1}": "Leyendo {1}",
    "Helper: {t1}": "Ayudante: {t1}",
    "Now: {k1}": "Ahora: {k1}",
    "Off to {g1}": "Va {g1}",
    "{l1} waiting for you": "{l1} te esperan",
    "{1} is waiting for you": "{1} te espera",
    "{n1:call|calls} in total": "{n1:llamada|llamadas} en total",
    "{n1:call|calls}": "{n1:llamada|llamadas}",
    "in {1}": "entrada {1}",
    "out {1}": "salida {1}",
    "{1} s": "{1} s",
    "reused {1}": "reutilizado {1}",
    "new {1}": "nuevo {1}",
    "kept {1} for reuse": "guarda {1} para reutilizar",
    "Selected: {t1}. Click a green frame, or the item again to cancel.": "Elegido: {t1}. Pulsa un marco verde, o el objeto otra vez para cancelar.",
    "Own ideas  {t1}": "Sus ideas  {t1}",
    "Meetups: {t1}     Minimized: {t2}     Gives way before class and plans": "Encuentros: {t1}     Minimizado: {t2}     Clases y planes van primero",
    "Met {1} / {2}    ·    Collected {3} / {4} endings": "Vistos {1} / {2}    ·    {3} / {4} finales reunidos",
    "{1} still to see": "{1} por ver",
    "Latest: {1}, {2}": "Última: {1}, {2}",
    "{n1:copy|copies}, {2}. Keeps two weeks of daily copies and the first of each month.": "{n1:copia|copias}, {2}. Quedan dos semanas de copias diarias y la primera de cada mes.",
    "Backup failed, trying again in ten minutes: {t1}": "Falló la copia, se reintenta en diez minutos: {t1}",
    "Backup failed: {t1}": "Falló la copia: {t1}",
    "Cleared old handovers from {n1:backup|backups}.": "Traspasos antiguos borrados de {n1:copia|copias}.",
    "{1} characters at most. The rest was left out.": "Máximo {1} caracteres. El resto se quedó fuera.",
    "{1} is walking over": "{1} va para allá",
    "{1} is reading it": "{1} la está leyendo",
    "{1} is thinking…": "{1} está pensando…",
    "{1} saw it and will reply later ({t2})": "{1} la vio y responderá luego ({t2})",
    "{1} saw it and will reply later": "{1} la vio y responderá luego",
    "{1} will come and read it soon": "{1} vendrá pronto a leerla",
    "{1} is at a meetup and will come after": "{1} está en un encuentro y vendrá después",
    "{1} is busy. The note will wait": "{1} tiene trabajo. La nota esperará",
    "{1} is waiting for you. The note will wait": "{1} te espera. La nota esperará",
    "{1} is away and will read it later": "{1} está fuera y la leerá luego",
    "{n1:note|notes}": "{n1:nota|notas}",
    "To {t1}": "Para {t1}",
    "From {1}": "De {1}",
    "Muse's briefing": "La mañana de Muse",
    "{1} min, and it counts.": "{1} min, y cuenta.",
    "{1} minutes done. Rest for {2} first.": "{1} minutos hechos. Primero descansa {2}.",
    "{1} min in all, ends {2}": "{1} min en total, acaba a las {2}",
    "{t1} · {2} min left": "{t1} · quedan {2} min",
    "With you: {l1}": "Contigo: {l1}",
    "{1} went back to work.": "{1} volvió al trabajo.",
    "{1} went home.": "{1} se fue a casa.",
    "{1} is not here, still busy.": "{1} no está aquí, sigue con trabajo.",
    "{1} is not here. Someone else will answer.": "{1} no está aquí. Contestará otra persona.",
    "{t1}. That was a ready-made reply.": "{t1}. Era una respuesta ya escrita.",
    "{t1} is finished and hangs in the lounge.": "{t1} está terminado y cuelga en el salón.",
    "Picked some mint for tea. Pots so far: {1}.": "Cortaron menta para té. Teteras hasta ahora: {1}.",
    "No. {1} · {t2}": "N.º {1} · {t2}",
    "No. {1}": "N.º {1}",
    "{1} / {2} pieces": "{1} / {2} piezas",
    "Finished {d1} after {n2:session|sessions}.": "Terminado {d1} tras {n2:sesión|sesiones}.",
    "Last time: {d1}. {l2} added {n3:piece|pieces}.": "La última vez: {d1}. {l2}: {n3:pieza más|piezas más}.",
    "Day {1} on the sill, picked {2}×": "Día {1} en la ventana, cortada {2}×",
    "Day {1} on the sill": "Día {1} en la ventana",
    "No water for {n1:day|days}, so it is drooping. Water will bring it back.": "{n1:día|días} sin agua, está mustia. Con agua se recupera.",
    "With daily water it changes in about {n1:day|days}. It grows faster on days you water it.": "Regada a diario, cambia en unos {n1:día|días}. Crece más rápido los días que la riegas tú.",
    "Last picked {d1}, tea by {l2}. It was cut back and grows again.": "Último corte: {d1}, té de {l2}. Se podó y vuelve a crecer.",
    "{n1:photo|photos} · page {2} / {3} · keeps 60": "{n1:foto|fotos} · página {2} / {3} · hasta 60",
    "{1} practiced": "{1} repasadas",
    "{n1:card|cards} due, {2} per round.": "{n1:tarjeta|tarjetas} para hoy, {2} por ronda.",
    "{n1:card|cards} due.": "{n1:tarjeta|tarjetas} para hoy.",
    "None due today. Next: {d1}, {n2:card|cards}.": "Nada para hoy. Lo próximo: {d1}, {n2:tarjeta|tarjetas}.",
    "{n1:card|cards} forgotten before.": "{n1:tarjeta olvidada|tarjetas olvidadas} antes.",
    "{n1:book|books}, {2} cannot be opened": "{n1:libro|libros}, {2} no se pueden abrir",
    "{n1:book|books}": "{n1:libro|libros}",
    "{n1:card|cards}, {2} practiced": "{n1:tarjeta|tarjetas}, {2} repasadas",
    "{n1:card|cards}": "{n1:tarjeta|tarjetas}",
    "Card {1} of {2}": "Tarjeta {1} de {2}",
    "forgotten {1}×": "olvidada {1}×",
    "again in {n1:day|days}": "otra vez en {n1:día|días}",
    "{1} more": "quedan {1}",
    "What does {q1} mean?": "¿Qué significa {q1}?",
    "You got all {1} this round.": "Acertaste las {1} de esta ronda.",
    "This round: {n1:card|cards}, {2} remembered.": "Esta ronda: {n1:tarjeta|tarjetas}, {2} recordadas.",
    "Forgot {q1} and others again, {2} in all. I will ask again tomorrow.": "Olvidaste otra vez {q1} y otras, {2} en total. Mañana vuelvo a preguntar.",
    "Forgot {q1} and others, {2} in all. I will ask again tomorrow.": "Olvidaste {q1} y otras, {2} en total. Mañana vuelvo a preguntar.",
    "Forgot {q1} again. I will ask tomorrow.": "Olvidaste otra vez {q1}. Mañana vuelvo a preguntar.",
    "Forgot {q1}. I will ask tomorrow.": "Olvidaste {q1}. Mañana vuelvo a preguntar.",
    "Unsure on {1}. I will ask again tomorrow.": "Dudas en {1}. Mañana vuelvo a preguntar.",
    "Unsure on {1} more, also for tomorrow.": "Dudas en {1} más, también para mañana.",
    "{1} left whenever you like.": "Quedan {1} para cuando quieras.",
    "{n1:step|steps}": "{n1:paso|pasos}",
    "{n1:character|characters}": "{n1:carácter|caracteres}",
    "This has {1} characters, over 300,000. Split it first.": "Tiene {1} caracteres, más de 300 000. Divídelo primero.",
    "Exported {t1}: {2}": "Exportado, {t1}: {2}",
    "Delete “{1}”?": "¿Borrar «{1}»?",
    "“{1}” deleted.": "«{1}» borrado.",
    "Read {1} characters. Check them, then choose Save.": "{1} caracteres leídos. Revísalos y pulsa «Guardar».",
    "Note: {t1}": "Nota: {t1}",
    "Switched. It starts at Ep 1.": "Cambiado. Empieza en el ep. 1.",
    "Switched. It goes on from last time.": "Cambiado. Sigue donde se quedó.",
    "up to Ep {1}": "hasta el ep. {1}",
    "Play Ep {1} now": "Poner el ep. {1}",
    "Replay Ep {1}": "Repetir el ep. {1}",
    "Back to {t1}": "Volver a {t1}",
    "Replaying {t1}": "Repitiendo: {t1}",
    "Now showing: {t1}": "Ahora: {t1}",
    "Shown today: {t1}": "Visto hoy: {t1}",
    "Tonight: {t1}": "Esta noche: {t1}",
    "Tonight, again: {t1}": "Esta noche, otra vez: {t1}",
    "Next evening: {t1}.": "La próxima noche: {t1}.",
    "{n1:meetup|meetups} this week, {3} of them on {d2}.": "{n1:encuentro|encuentros} esta semana, {3} de ellos el {d2}.",
    "{n1:meetup|meetups} this week.": "{n1:encuentro|encuentros} esta semana.",
    "A quiet week with {n1:meetup|meetups}.": "Una semana tranquila, con {n1:encuentro|encuentros}.",
    "{n1:meetup|meetups} in all this week.": "En total, {n1:encuentro|encuentros} esta semana.",
    "Most often: {t1}, {n2:time|times}.": "Lo más frecuente: {t1}, {n2:vez|veces}.",
    "Top of the list: {t1}, {n2:time|times}.": "En cabeza: {t1}, {n2:vez|veces}.",
    "The favorite: {t1}, {n2:time|times}.": "Lo favorito: {t1}, {n2:vez|veces}.",
    "Most time together: {l1}, {n2:time|times}.": "Más tiempo juntos: {l1}, {n2:vez|veces}.",
    "Most often together: {l1}, {n2:time|times}.": "La pareja más frecuente: {l1}, {n2:vez|veces}.",
    "{l1} met {n2:time|times}, more than any other pair.": "{l1} se vieron {n2:vez|veces}, más que nadie.",
    "Seen together most: {l1}, {n2:time|times}.": "Vistos juntos más a menudo: {l1}, {n2:vez|veces}.",
    "{l1} came most, to {n2:meetup|meetups}.": "{l1} vino más que nadie, a {n2:encuentro|encuentros}.",
    "Most present: {l1}, at {n2:meetup|meetups}.": "Más presente: {l1}, en {n2:encuentro|encuentros}.",
    "{l1} came to the most, {2} in all.": "{l1} vino a más encuentros, {2} en total.",
    "The quietest was {l1}, with {n2:line|lines}.": "Quien menos habló: {l1}, con {n2:frase|frases}.",
    "{l1} said the least, {n2:line|lines}.": "{l1} dijo menos que nadie, {n2:frase|frases}.",
    "{l1} was quiet, with {n2:line|lines} this week.": "{l1} habló poco, {n2:frase|frases} esta semana.",
    "{1}: {n2:meetup|meetups}, {n3:line|lines}": "{1}: {n2:encuentro|encuentros}, {n3:frase|frases}",
    "{n1:meetup|meetups}, {n2:line|lines}": "{1} enc., {n2:frase|frases}",
    "Weekly report · {2} {1}": "Resumen semanal · {2} {1}",
    "Next week: {t1}": "Próxima semana: {t1}",
    "{n1:class|classes}, first {d2}: {3}": "{n1:clase|clases}, la primera {d2}: {3}",
    "{n1:class|classes}, first {d2}": "{n1:clase|clases}, la primera {d2}",
    "Due {d1}: {2}": "Vence {d1}: {2}",
    "Due {d1}": "Vence {d1}",
    "{1} this week, latest: {2}": "{1} esta semana, lo último: {2}",
    "latest: {1}": "lo último: {1}",
    "Finished {t1}": "{t1} terminado",
    "{t1}, up to Ep {2}": "{t1}, hasta el ep. {2}",
    "{n1:session|sessions}, {t2} at {3} / {4} pieces": "{n1:sesión|sesiones}, {t2} en {3} / {4} piezas",
    "Picked {1}× for tea, growing again": "Cortada {1}× para té, vuelve a crecer",
    "Day {1}, {t2}": "Día {1}, {t2}",
    "{n1:new photo|new photos} in the album": "{n1:foto nueva|fotos nuevas} en el álbum",
    "Read with you for {t1}": "Leyeron contigo {t1}",
    "{n1:card|cards} practiced, {2} remembered": "{n1:tarjeta repasada|tarjetas repasadas}, {2} recordadas",
    "{n1:new book|new books}: {q2}": "{n1:libro nuevo|libros nuevos}: {q2}",
    "{n1:new book|new books}": "{n1:libro nuevo|libros nuevos}",
    "{1} from you": "{1} tuyas",
    "Today: {t1} at {2}.": "Hoy: {t1} a las {2}.",
    "Today: {t1}, first at {2}.": "Hoy: {t1}, lo primero a las {2}.",
    "Still to come: {t1}, {t2}.": "Aún queda: {t1}, {t2}.",
    "next at {1}": "lo próximo a las {1}",
    "first at {1}": "lo primero a las {1}",
    "Today: {t1}, no time given.": "Hoy: {t1}, sin hora.",
    "{n1:class|classes} and {n2:other thing|other things}": "{n1:clase|clases} y {n2:cosa más|cosas más}",
    "{n1:class|classes}": "{n1:clase|clases}",
    "{n1:thing|things} to do": "{n1:cosa|cosas} que hacer",
    "{n1:day|days} until the next deadline.": "{n1:día|días} hasta la próxima entrega.",
    "A deadline is due in {n1:day|days}.": "Algo vence en {n1:día|días}.",
    "A deadline is due today{1}.": "Algo vence hoy{1}.",
    "{n1:quiz card|quiz cards} to review today.": "{n1:tarjeta|tarjetas} del test para repasar hoy.",
    "Last night: {t1}.": "Anoche: {t1}.",
    "Last night: {t1}, the final one.": "Anoche: {t1}, el último.",
    "The {t1} puzzle was finished yesterday.": "Ayer se terminó el puzle {t1}.",
    "The {t1} puzzle was finished yesterday. Take a look!": "Ayer se terminó el puzle {t1}. ¡Ve a verlo!",
    "{1} is waiting for you. Try again after that.": "{1} te espera. Prueba después.",
}

PHRASES = {
    "They act out what is really going on": "Hacen lo que está pasando de verdad",
    "Enable activity to see them work. Hover over a monitor for half a second to see a pixel close-up.": "Activa la actividad para verlos trabajar. Pasa el ratón por el monitor medio segundo para ampliarlo.",
    "They have characters and memories": "Tienen carácter y memoria",
    "They visit each other, watch films, make plans, and remember what they did together.": "Se visitan, ven películas, quedan para otro día y recuerdan lo que hicieron juntos.",
    "Your saves stay on your PC": "Tus datos se quedan en tu PC",
    "No account, no ads, no tracking. Folded up, it is a small bar in the corner of your screen.": "Sin cuenta, sin anuncios y sin seguimiento. Plegada, es una barra pequeña en la esquina de la pantalla.",
    "Status": "Estado",
    "The corner says working, waiting for you or idle, and for how long.": "En la esquina pone si trabaja, te espera o está libre, y desde cuándo.",
    "Quota": "Cuota",
    "One bar for 5 hours, one for the week: what is left, when it resets, and whether it will last.": "Una barra para 5 horas y otra para la semana: cuánto queda, cuándo se renueva y si alcanzará.",
    "Alerts": "Avisos",
    "The taskbar flashes when one is waiting for you. For a sound, look in More.": "La barra de tareas parpadea cuando uno te espera. Si quieres sonido, actívalo en Más.",
    "Writer": "Redacción",
    "Careful and kind. While you use Claude, this one is busy in the study.": "Atento y amable. Mientras usas Claude, trabaja en el estudio.",
    "Reviewer": "Revisión",
    "Few words, dry jokes. Does whatever your Codex is doing.": "Pocas palabras y humor seco. Hace lo mismo que tu Codex.",
    "Secretary": "Secretaría",
    "Looks after the calendar, the work plan and the reports. Draws, and hands out nicknames.": "Lleva la agenda, el reparto del trabajo y los informes. Dibuja y pone motes.",
    "On request": "Si lo pides",
    "Loves the stars and has the smallest room. Looks things up only when you ask.": "Le gustan las estrellas y tiene el cuarto más pequeño. Busca datos solo si se lo pides.",
    "Sit in the lounge": "Siéntate en el salón",
    "Click the small sofa and say something. They answer. You can change your hair and clothes too.": "Pulsa el sofá pequeño y di algo: te responden. También puedes cambiar de peinado y de ropa.",
    "Watch a series": "Ver una serie",
    "{series} pixel series, one episode a night.": "{series} series en píxeles, un episodio cada noche.",
    "Puzzles and mint": "Puzles y menta",
    "Finish a puzzle bit by bit, water the mint every day, keep photos in an album.": "Completa un puzle poco a poco, riega la menta cada día y guarda las fotos en un álbum.",
    "Leave a note": "Deja una nota",
    "Write on the board. Whoever sees it walks over and replies.": "Escribe en el tablón. Quien lo vea se acerca y contesta.",
    "Small surprises": "Pequeñas sorpresas",
    "{tales} little stories turn up on their own, each with two endings.": "{tales} historias breves aparecen solas, cada una con dos finales.",
    "Decorate": "Decorar",
    "Change colours and furniture, and pick from {cities} cities outside the window.": "Cambia los colores y los muebles, y elige entre {cities} ciudades para la ventana.",
    "Team tasks": "Tareas en equipo",
    "Describe a job. Muse plans it, Claude and Codex write and check. Nothing starts until you confirm.": "Describe una tarea. Muse la reparte, Claude y Codex escriben y revisan. Nada empieza hasta que confirmas.",
    "Focus timer": "Concentración",
    "Pick 15, 25 or 45 minutes. They read too, and tell you when time is up.": "Elige 15, 25 o 45 minutos. Ellos también leen y te avisan al terminar.",
    "Books and quizzes": "Libros y repaso",
    "Keep finished work, search all of it, and quiz yourself before an exam.": "Guarda lo terminado, busca en todo el texto y repasa antes de un examen.",
    "Calendar and weather": "Agenda y tiempo",
    "The banner shows the time, the weather and what is next. In the morning Muse pins up a short brief.": "Arriba ves la hora, el tiempo y lo siguiente. Por la mañana Muse cuelga un breve resumen.",
    "Weekly report": "Informe semanal",
    "On Sunday evening Muse writes up your week.": "El domingo por la tarde Muse resume tu semana.",
    "Backups": "Copias",
    "Saves are packed up every day, and you can back up any time.": "Tus datos se copian cada día y puedes hacer una copia cuando quieras.",
    "Things to do together": "Para pasar el rato juntos",
    "Help while you work": "Ayuda mientras trabajas",
    "See at a glance whether Claude and Codex are busy, waiting for you or free, and how much quota is left. Four pixel residents live here and keep you company.": "Mira de un vistazo si Claude y Codex trabajan, te esperan o están libres, y cuánta cuota queda. Aquí viven cuatro personajes de píxeles que te hacen compañía.",
    "Claude keeps no quota record on your PC. Copy the numbers from its usage page once and the cottage estimates from there.": "Claude no guarda la cuota en tu PC. Copia una vez los números de su página de uso y la cabaña calcula a partir de ahí.",
    "Example": "Ejemplo",
    "Meet the four residents": "Los cuatro habitantes",
    "They are made-up characters and normally speak built-in lines, in Chinese, at no cost. With an NVIDIA graphics card you can add a local model so they think up their own.": "Son personajes inventados y suelen decir frases ya escritas, en chino y sin coste. Con una tarjeta gráfica NVIDIA puedes añadir un modelo local para que improvisen.",
    "Coming later: a room of your own, friendship levels, gifts, and sleeping, eating and bathing.": "Más adelante: tu propia habitación, niveles de amistad, regalos, y dormir, comer y bañarte.",
    "Team tasks use your own accounts and quota and may cost money. You see what is sent before you confirm. Everything else is free.": "Las tareas en equipo usan tus cuentas y tu cuota, y pueden costar dinero. Antes de confirmar ves qué se envía. Lo demás es gratis.",
    "Choose, then step inside": "Elige y entra",
    "No account needed. You can leave all three off and change them later.": "No necesitas cuenta. Puedes dejar todo desactivado y cambiarlo después.",
    "Clear all": "Desmarcar todo",
    "Next": "Siguiente",
    "Status and quota at a glance": "Estado y cuota de un vistazo",
    "Turn on usage reading and each gets a card. The numbers come from records on this PC, so there is nothing to sign in to.": "Activa la lectura de uso y cada uno tendrá su tarjeta. Los números salen de los registros de este PC, sin iniciar sesión.",
    "Found folders for {names}. Usage depends on the available records.": "Hay carpetas de {names}. El uso depende de los registros disponibles.",
    "No Claude or Codex folders found. You can still enter.": "No hay carpetas de Claude ni de Codex. Puedes entrar igualmente.",
    "Show me around": "Enséñame la casa",
    "Close": "Cerrar",
    "Skip intro": "Omitir",
    " and ": " y ",
    "These three start off. Tick what you want. Saves stay on this device. Team tasks send selected content only after you confirm each job.": "Estas tres opciones empiezan apagadas. Marca las que quieras. Los datos se quedan en este equipo. El equipo solo envía lo que elijas tras confirmar cada tarea.",
    "Live weather: sends the fixed coordinates of your city to Open-Meteo": "Clima en directo: envía a Open-Meteo las coordenadas fijas de tu ciudad",
    "Activity and usage: reads Claude, Codex and Muse records on this PC. Team tasks need it": "Actividad y uso: lee los registros de Claude, Codex y Muse en este PC. El equipo lo necesita",
    "Approval alerts: reads desktop approval windows, never clicks": "Avisos de aprobación: lee las ventanas de aprobación, nunca hace clic",
    "Approval alerts: build the ApprovalWatch helper first": "Avisos de aprobación: primero compila el auxiliar ApprovalWatch",
    "City and time zone": "Ciudad y zona horaria",
    "Muse monthly budget £": "Presupuesto mensual de Muse £",
    "Ask Claude for 1 revision to fix {n} issue(s).": "Pedir a Claude 1 revisión para corregir {n} problema(s).",
    "Sends the task, current text, issue list and any source labels or links needed, {n} characters in all. No attachments, no web search, no other members.": "Envía la tarea, el texto actual, la lista de problemas y las fuentes o enlaces necesarios, {n} caracteres en total. Sin adjuntos, sin búsqueda web, sin otros miembros.",
    "This uses your Claude quota, even if the revision is not adopted. It is checked on this PC, the original is kept, and nothing is retried.": "Gasta tu cuota de Claude aunque la revisión no se adopte. Se comprueba en este PC, se conserva el original y no se reintenta.",
    "Go ahead with this one revision?": "¿Seguir con esta única revisión?",
    "The result of the last request is unknown. Asking again may be charged twice.": "No se conoce el resultado de la última petición. Repetirla puede cobrarse dos veces.",
    "busy or low VRAM": "ocupada o con poca VRAM",
    "unavailable": "no disponible",
    "found": "encontrado",
    "missing": "falta",
    "Built-in lines": "Diálogos incluidos",
    "Battery": "Batería",
    "Full screen": "Pantalla completa",
    "Low RAM": "Poca RAM",
    "Now   ": "Ahora   ",
    "Welcome to AI Cottage": "Te damos la bienvenida a AI Cottage",
    "Start with built-in dialogue, no account required. Stories and dialogue are in Chinese.": "Empieza con los diálogos incluidos, sin cuenta. Las historias y los diálogos están en chino.",
    "The view, clock and holidays follow your city. Change it any time.": "La vista, la hora y las fiestas siguen a tu ciudad. Puedes cambiarla cuando quieras.",
    "Enter the cottage": "Entrar en la casa",
    "Change these later in More → Language · Setup. Local dialogue and the Muse budget are there too.": "Podrás cambiarlo en Más → Idioma / Language · Setup. Allí están también el diálogo local y el presupuesto de Muse.",
    "Local dialogue · optional": "Diálogo local · opcional",
    "Built-in lines always work. For Qwen, place a trusted CUDA build of llama-completion.exe and its DLLs in the runtime folder. Requires NVIDIA CUDA.": "Los diálogos incluidos siempre funcionan. Para Qwen, pon una versión CUDA fiable de llama-completion.exe y sus DLL en la carpeta del motor. Requiere NVIDIA CUDA.",
    "Cancel": "Cancelar",
    "Settings": "Ajustes",
    "Save": "Guardar",
    "Local dialogue →": "Diálogo local →",
    "Your city sets the view, time, weather and holidays. It is guessed from this PC's time zone and you can change it any time. My city uses this PC's time and has no weather.": "La ciudad define la vista, la hora, el tiempo y las fiestas. Se elige según la zona horaria de este PC y puedes cambiarla cuando quieras. Mi ciudad usa la hora de este PC y no tiene tiempo.",
    "Check GPU": "Ver GPU",
    "Runtime folder": "Carpeta del motor",
    "llama.cpp ↗": "llama.cpp ↗",
    "Download from Hugging Face": "Descargar de Hugging Face",
    "Import GGUF": "Importar GGUF",
    "Use local Qwen3 when resources allow": "Usar Qwen3 local si hay recursos",
    "Back": "Atrás",
    "Save & enter": "Guardar y entrar",
    "Cannot open folder": "No se puede abrir la carpeta",
    "Download {size} GB from Hugging Face?": "¿Descargar {size} GB de Hugging Face?",
    "Verified · ": "Verificado · ",
    "File exists. No changes.": "El archivo ya existe. Sin cambios.",
    "Cancelled": "Cancelado",
    "Wrong model or failed checksum": "Modelo incorrecto o verificación fallida",
    "Check disk space, file and network": "Revisa el espacio, el archivo y la red",
    "Checking…": "Comprobando…",
    "Cannot write settings.": "No se pueden guardar los ajustes.",
    "The task and the earlier replies it needs will go to these services, {n} requests at most.": "La tarea y las respuestas previas necesarias se enviarán a estos servicios, con {n} solicitudes como máximo.",
    "Literature search · Gemini reports, Muse records.": "Búsqueda de artículos · Gemini informa, Muse anota.",
    "Claude may use WebSearch, possibly several requests, with only these public keywords:": "Claude puede usar WebSearch, quizá con varias solicitudes, solo con estas palabras clave públicas:",
    "{n} source(s) attached, sent by step: {steps}": "{n} fuente(s) adjunta(s), enviadas por paso: {steps}",
    "{who} {n} chars": "{who} {n} caracteres",
    "Earlier replies may quote them, so others can see parts. Sources are kept encrypted on this PC with the latest handover.": "Las respuestas previas pueden citarlas, así que otros verán partes. Las fuentes se guardan cifradas en este PC con el último traspaso.",
    "The last reply hit its length limit. This step allows {limit} tokens, up to about £{cost} of output, plus input.": "La última respuesta llegó al límite. Este paso permite {limit} tokens, hasta unas £{cost} de salida, más la entrada.",
    "at least {n}": "al menos {n}",
    "at most {n}": "como máximo {n}",
    "characters": "caracteres",
    "words": "palabras",
    "You asked for {size}. One step writes about {n}, so only the key parts fit. Split long texts.": "Pediste {size}. Un paso escribe unos {n}, así que solo cabe lo esencial. Divide los textos largos.",
    "Length of the final summary · {size}": "Longitud del resumen final · {size}",
    "Length of the final report · {size}": "Longitud del informe final · {size}",
    "Order · {steps}": "Orden · {steps}",
    "one revision if needed": "una ronda de cambios si hace falta",
    "no extra revision": "sin cambios extra",
    "Muse expects to use {model}.": "Muse prevé usar {model}.",
    "Muse expects to use {model}, or Spark if reviewers disagree.": "Muse prevé usar {model}, o Spark si hay desacuerdo.",
    "This month · {sum}": "Este mes · {sum}",
    "Results are written in {language}.": "El resultado se escribe en este idioma: {language}.",
    "Codex and Claude Code use your plan quota. Meta and Google APIs may charge separately. A request limit is not a cost limit.": "Codex y Claude Code usan la cuota de tu plan. Las API de Meta y Google pueden cobrar aparte. Un límite de solicitudes no es un límite de coste.",
    "Continues from \"{step}\". Steps sent without a reply may be charged again.": "Continúa desde «{step}». Los pasos enviados sin respuesta pueden cobrarse otra vez.",
    "Results go to Books. Only the latest unfinished handover is kept, plus usage for the last 30 tasks.": "El resultado va a Libros. Solo se guarda el último traspaso pendiente y el uso de las últimas 30 tareas.",
    "Closing the Team window stops further steps. Turn on team mode for this task only?": "Cerrar la ventana del equipo detiene los pasos siguientes. ¿Activar el equipo solo para esta tarea?",
    "The Codex 5-hour plan quota is used up.\n\nAllow only the remaining Codex requests in this task to use paid credits? {n} at most.\nThe cottage cannot check your balance or the charge. OpenAI decides whether credits apply and what they cost. Nothing is purchased.\n\nChoose No to send nothing. Resuming asks again, and a used-up weekly quota still pauses the task.": "La cuota de 5 horas del plan de Codex se agotó.\n\n¿Permitir que solo las solicitudes de Codex que quedan en esta tarea usen créditos de pago? Como máximo {n}.\nLa cabaña no puede ver tu saldo ni el cargo. OpenAI decide si se aplican créditos y cuánto cuestan. No se compra nada.\n\nElige No para no enviar nada. Al reanudar se pregunta otra vez, y si se agota la cuota semanal la tarea se detiene igualmente.",
    "With these settings the task skips Gemini. Ask it for evidence?": "Con estos ajustes la tarea omite a Gemini. ¿Pedirle pruebas?",
    "With these settings the task skips Gemini. Make it required?": "Con estos ajustes la tarea omite a Gemini. ¿Hacerlo obligatorio?",
    "Yes   ·   Consult once, Google API charges may apply\nNo   ·   Keep the current roles\nCancel   ·   Back to editing, nothing is sent": "Sí   ·   Una consulta, puede haber cargos de la API de Google\nNo   ·   Mantener los papeles actuales\nCancelar   ·   Volver a editar, no se envía nada",
}


class Pack(Base):
    words, acts, rules, phrases = WORDS, ACTS, RULES, PHRASES
    days, tomorrow = {"今天": "hoy", "明天": "mañana", "后天": "en 2 días", "昨天": "ayer"}, "mañ."
    date = lambda self, month, day: f"{day} {'ene feb mar abr may jun jul ago sep oct nov dic'.split()[month - 1]}"
    units = (1e6, " M"), (1e3, " mil")
    week = "lun mar mié jue vie sáb dom".split()
    marks = "«»"
    comma, font, speech = ", ", "Microsoft YaHei UI", "西班牙文"
