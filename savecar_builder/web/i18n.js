// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Page texts. The key is the Vietnamese text used in index.html; a missing text falls back to Vietnamese.
// To add a language: add its code and name to LANGS and one more column to every table.
(() => {
const LANGS = {vi: 'Tiếng Việt', en: 'English', es: 'Español', zh: '简体中文', pt: 'Português', fr: 'Français'};

// vi | en | es | zh | pt | fr
const UI = `
File 3D thiếu tem hoặc vài món của bản này. Mã vẫn đủ.|The 3D files lack the livery or some parts of this build. The code has them all.|A los archivos 3D les falta el vinilo o algunas piezas de esta versión. El código las tiene todas.|3D 文件缺少此版本的涂装或部分部件，但代码是完整的。|Faltam nos arquivos 3D a pintura ou algumas peças desta versão. O código tem todas.|Il manque la livrée ou quelques pièces de cette version dans les fichiers 3D. Le code les contient toutes.
Xem 3D|View in 3D|Ver en 3D|查看 3D|Ver em 3D|Voir en 3D
Tắt 3D|Close 3D|Cerrar 3D|关闭 3D|Fechar 3D|Fermer la 3D
Hình 3D|3D picture|Imagen 3D|3D 图片|Imagem 3D|Image 3D
Mở để độ tiếp|Open and tune|Abrir y modificar|打开并改装|Abrir e modificar|Ouvrir et modifier
Không xem được ở đây. Bấm Mở để xem trên trang chính.|It can't be shown here. Press Open to see it on the main page.|No se puede ver aquí. Pulsa Abrir para verlo en la página principal.|无法在此显示。点击“打开”在主页面查看。|Não dá para ver aqui. Toque em Abrir para ver na página principal.|Impossible de l'afficher ici. Appuyez sur Ouvrir pour la voir sur la page principale.
{n} xe|{n} cars|{n} autos|{n} 辆车|{n} carros|{n} voitures
Xe nổi tiếng|Famous cars|Autos famosos|名车|Carros famosos|Voitures célèbres
Tên bản độ hoặc tên xe|Name of the build or the car|Nombre de la versión o del auto|改装版或车辆名称|Nome da versão ou do carro|Nom de la version ou de la voiture
Loại bản độ|Kind of build|Tipo de versión|改装类型|Tipo de versão|Type de version
Ảnh bản thường|Photo of the plain car|Foto del auto normal|普通版照片|Foto do carro comum|Photo de la version normale
Chưa có ảnh|No photo yet|Sin foto|暂无照片|Sem foto|Pas de photo
Bản Save Garage này chưa hỗ trợ. Hãy cập nhật Save Garage.|This version of Save Garage isn't supported. Update Save Garage.|Esta versión de Save Garage no es compatible. Actualiza Save Garage.|不支持此版本的 Save Garage，请更新。|Esta versão do Save Garage não é compatível. Atualize o Save Garage.|Cette version de Save Garage n'est pas prise en charge. Mettez Save Garage à jour.
Chọn phong cách, tool phối cả chiếc xe cho hợp nhau. Hoặc tự đổi từng món. Xong bấm Tạo mã rồi dán vào Save Garage.|Pick a style and the tool matches the whole car. Or change parts one by one. Then press Make code and paste it into Save Garage.|Elige un estilo y la herramienta combina todo el auto. O cambia pieza por pieza. Luego crea el código y pégalo en Save Garage.|选择一种风格，工具会搭配整辆车。也可以逐件更换。完成后生成代码，粘贴到 Save Garage。|Escolha um estilo e a ferramenta combina o carro todo. Ou troque peça por peça. Depois crie o código e cole no Save Garage.|Choisissez un style et l'outil assortit toute la voiture. Ou changez pièce par pièce. Puis créez le code et collez-le dans Save Garage.
Thử với một xe bất kỳ|Try it on any car|Probar con un auto cualquiera|随便选一辆车试试|Testar com um carro qualquer|Essayer avec une voiture au hasard
Loại mã khác, dành cho studio 3D của Save Garage. Ô Share and import không đọc được mã này|Another kind of code, for Save Garage's 3D studio. The Share and import box can't read it|Otro tipo de código, para el estudio 3D de Save Garage. La casilla Share and import no lo lee|另一种代码，用于 Save Garage 的 3D 工作室。Share and import 框无法读取|Outro tipo de código, para o estúdio 3D do Save Garage. A caixa Share and import não o lê|Un autre type de code, pour le studio 3D de Save Garage. La case Share and import ne le lit pas
Đã copy. Trong Save Garage: Cars and garages › Share and import › dán mã.|Copied. In Save Garage: Cars and garages › Share and import › paste it.|Copiado. En Save Garage: Cars and garages › Share and import › pégalo.|已复制。在 Save Garage 中：Cars and garages › Share and import › 粘贴。|Copiado. No Save Garage: Cars and garages › Share and import › cole.|Copié. Dans Save Garage : Cars and garages › Share and import › collez-le.
Màu xe|Car colour|Color del auto|车身颜色|Cor do carro|Couleur de la voiture
{n} khớp: {x}|{n} found: {x}|{n} coinciden: {x}|匹配 {n} 项：{x}|{n} encontradas: {x}|{n} trouvés : {x}
Khớp tên món|Parts of that name|Piezas con ese nombre|名称匹配的部件|Peças com esse nome|Pièces de ce nom
Có lựa chọn khớp|Parts with a choice of that name|Piezas con una opción así|含匹配选项的部件|Peças com uma opção assim|Pièces avec un choix de ce nom
{x} (ngoài shop)|{x} (not in the shop)|{x} (fuera del taller)|{x}（商店外）|{x} (fora da loja)|{x} (hors atelier)
màu thân xe|car's colour|color del auto|车身颜色|cor do carro|couleur de la voiture
màu sơn thứ hai|second paint colour|segundo color|第二车漆颜色|segunda cor|deuxième couleur
màu sơn thứ ba|third paint colour|tercer color|第三车漆颜色|terceira cor|troisième couleur
zin của {x}|comes on the {x}|de serie en {x}|{x} 原厂|de série no {x}|d'origine sur {x}
chưa xe nào gắn|on no car of the game|en ningún auto del juego|游戏中无车使用|em nenhum carro do jogo|sur aucune voiture du jeu
Mâm có trong file game nhưng chưa thấy xe nào của game gắn. Nhớ sao lưu save trước khi thử.|These rims are in the game's files, but no car of the game was seen with them. Back up your save before trying.|Estas llantas están en los archivos del juego, pero ningún auto las lleva. Haz una copia antes de probar.|这些轮毂存在于游戏文件中，但未见游戏中的车辆使用。尝试前请先备份存档。|Estas rodas estão nos arquivos do jogo, mas nenhum carro as usa. Faça backup antes de testar.|Ces jantes sont dans les fichiers du jeu, mais aucune voiture ne les porte. Faites une copie avant d'essayer.
Nhóm màu|Colour groups|Grupos de color|颜色分组|Grupos de cor|Groupes de couleurs
Nâu, be|Brown, beige|Marrón, beige|棕、米色|Marrom, bege|Brun, beige
Màu khác|Other colours|Otros colores|其他颜色|Outras cores|Autres couleurs
đã có người gắn|fitted by players|ya usada|有人装过|já usada|déjà montée
Game vẫn giữ món này sau khi xe được lấy ra chạy (theo Astra XO)|The game kept this part after the car was driven out (Astra XO)|El juego conservó esta pieza al sacar el auto (Astra XO)|开出车辆后游戏仍保留此部件（Astra XO）|O jogo manteve esta peça ao tirar o carro (Astra XO)|Le jeu a gardé cette pièce après la sortie de la voiture (Astra XO)
Dáng gầm nhanh:|Quick stance:|Postura rápida:|快速姿态：|Postura rápida:|Assiette rapide :
Tác giả Garage Studio ghi là đã thử trên PS5|Tried on a PS5, says Garage Studio's author|Probado en PS5, según el autor de Garage Studio|据 Garage Studio 作者称已在 PS5 上测试|Testado no PS5, segundo o autor do Garage Studio|Essayé sur PS5, selon l'auteur de Garage Studio
Nâng địa hình|Off-road lift|Elevado todoterreno|越野升高|Elevado off-road|Rehaussé tout-terrain
Hạ kiểu tuner|Tuner drop|Bajo tuner|改装降低|Baixo tuner|Rabaissé tuner
Hạ hơi|Air drop|Bajo con aire|气动降低|Baixo a ar|Rabaissé à air
Hạ thấp nhất|Lowest|Lo más bajo|最低|O mais baixo|Au plus bas
So với xe|Compare with|Comparar con|对比车辆|Comparar com|Comparer avec
Không so sánh|Don't compare|Sin comparar|不对比|Não comparar|Ne pas comparer
Chưa có thông số của xe này.|No specs for this car yet.|Aún no hay datos de este auto.|暂无此车参数。|Ainda não há dados deste carro.|Pas encore de fiche pour cette voiture.
Bản nhà máy của game|Factory build of the game|Versión de fábrica del juego|游戏原厂配置|Versão de fábrica do jogo|Version d'usine du jeu
đổi {n} món|{n} parts changed|{n} piezas cambiadas|改动 {n} 件|{n} peças trocadas|{n} pièces changées
Chống đạn|Bulletproof|A prueba de balas|防弹|À prova de balas|Pare-balles
Chống đạn:|Bulletproof:|A prueba de balas:|防弹：|À prova de balas:|Pare-balles :
Gắn đủ bộ|Fit the full set|Poner el juego completo|装上全套|Colocar o conjunto completo|Monter l'ensemble complet
Kính chống đạn|Bulletproof glass|Cristales antibalas|防弹玻璃|Vidros à prova de balas|Vitres pare-balles
Lốp chống đạn|Run-flat tyres|Neumáticos antipinchazos|防爆轮胎|Pneus run-flat|Pneus à roulage à plat
Giáp thân xe|Body armour|Blindaje de carrocería|车身装甲|Blindagem da carroceria|Blindage de carrosserie
Kính và thân xe chặn đạn, lốp xẹp vẫn chạy được. Nổ vẫn hỏng xe. Đổi mâm trong game thì mất phần lốp. Người chơi đã thử trên Xbox.|Glass and body stop bullets, and flat tyres keep rolling. Explosions still wreck the car. Changing wheels in the game removes the tyre part. Tried by players on an Xbox.|Los cristales y la carrocería paran balas, y los neumáticos pinchados siguen rodando. Las explosiones aún destruyen el auto. Cambiar las ruedas en el juego quita la parte de los neumáticos. Probado por jugadores en Xbox.|玻璃和车身可挡子弹，爆胎后仍能行驶。爆炸仍会毁车。在游戏中更换车轮会失去轮胎部分。已有玩家在 Xbox 上试过。|Vidros e carroceria param balas, e pneus furados continuam rodando. Explosões ainda destroem o carro. Trocar as rodas no jogo remove a parte dos pneus. Testado por jogadores no Xbox.|Vitres et carrosserie arrêtent les balles, et les pneus à plat roulent encore. Les explosions détruisent toujours la voiture. Changer les roues en jeu retire la partie pneus. Essayé par des joueurs sur Xbox.
Chỉnh riêng đầu, đuôi|Front and rear apart|Delante y detrás por separado|前后分开调整|Frente e traseira separadas|Avant et arrière séparés
Quá mức người chơi hay dùng: bánh có thể đâm vào thân xe.|Beyond what players use: the wheels may cut through the body.|Más de lo que usan los jugadores: las ruedas pueden atravesar la carrocería.|超出玩家常用范围：车轮可能穿过车身。|Além do que os jogadores usam: as rodas podem atravessar a carroceria.|Au-delà de ce qu'utilisent les joueurs : les roues peuvent traverser la carrosserie.
Đã bỏ bộ treo, vì nó có độ cao riêng.|Suspension kit removed: it has a height of its own.|Kit de suspensión quitado: tiene su propia altura.|已移除悬挂套件，因为它有自己的高度。|Kit de suspensão removido: ele tem altura própria.|Kit de suspension retiré : il a sa propre hauteur.
Zin|Stock|De serie|原厂|Original|D'origine
Độ cao gầm xe|Ride height|Altura de la suspensión|车身高度|Altura da suspensão|Hauteur de caisse
Kéo để chỉnh dáng bánh|Drag to set the stance|Arrastra para ajustar la postura|拖动调整车身姿态|Arraste para ajustar a postura|Glissez pour régler l'assiette
Đẩy bánh ra|Wheel spacing|Separación de ruedas|轮距外扩|Afastamento das rodas|Écartement des roues
Cụp bánh (camber)|Camber (top in)|Caída (arriba hacia dentro)|外倾角（上端内倾）|Cambagem (topo para dentro)|Carrossage (haut rentré)
Bề rộng lốp|Tyre width|Ancho de neumático|轮胎宽度|Largura do pneu|Largeur de pneu
Tìm món vừa hơn|Find a better fit|Buscar una que encaje mejor|找更合适的部件|Achar uma que encaixe melhor|Trouver mieux ajusté
chìm trong xe|sunk into the body|hundida en la carrocería|陷入车身|afundada na carroceria|enfoncée dans la carrosserie
khít|fits|encaja|贴合|encaixa|bien ajustée
lệch {n} cm|{n} cm off|{n} cm fuera de sitio|偏差 {n} 厘米|{n} cm fora do lugar|décalée de {n} cm
Đang gắn: {x}|On the car: {x}|En el auto: {x}|当前安装：{x}|No carro: {x}|Sur la voiture : {x}
Cùng kiểu, vừa hơn|Same kind, better fit|Mismo tipo, encaja mejor|同类型，更合适|Mesmo tipo, encaixa melhor|Même genre, mieux ajusté
Khít, lệch tối đa 4 cm|Good fit, 4 cm off at most|Buen encaje, 4 cm como máximo|贴合，偏差不超过 4 厘米|Bom encaixe, até 4 cm|Bien ajusté, 4 cm au plus
Lệch nhẹ, 5 đến 10 cm|A little off, 5 to 10 cm|Algo fuera, 5 a 10 cm|略有偏差，5 至 10 厘米|Um pouco fora, 5 a 10 cm|Un peu décalé, 5 à 10 cm
Lệch rõ|Clearly off|Claramente fuera de sitio|明显偏差|Claramente fora do lugar|Nettement décalé
Chìm trong thân xe|Sunk into the body|Hundidas en la carrocería|陷入车身|Afundadas na carroceria|Enfoncées dans la carrosserie
Chưa đo được|Not measured|Sin medir|未测量|Não medido|Non mesuré
{x} mượn từ {c}: {n}.|{x} from the {c}: {n}.|{x} del {c}: {n}.|来自 {c} 的 {x}：{n}。|{x} do {c}: {n}.|{x} de la {c} : {n}.
Mã lực|Power|Potencia|马力|Potência|Puissance
Số cấp số|Gears|Marchas|档位数|Marchas|Rapports
Tốc độ|Speed|Velocidad|速度|Velocidade|Vitesse
Tăng tốc|Acceleration|Aceleración|加速|Aceleração|Accélération
Bám đường nhựa|Road handling|Agarre en asfalto|公路操控|Aderência no asfalto|Tenue de route
Đi địa hình|Off-road handling|Manejo todoterreno|越野操控|Aderência fora de estrada|Tenue tout-terrain
Độ bền|Strength|Resistencia|坚固度|Resistência|Solidité
Dẫn động|Drivetrain|Tracción|驱动方式|Tração|Transmission
Trọng lượng|Weight|Peso|重量|Peso|Poids
Tốc độ tối đa|Top speed|Velocidad máxima|最高速度|Velocidade máxima|Vitesse max
Thông số xe|Car specs|Datos del auto|车辆参数|Dados do carro|Fiche de la voiture
Police|Police|Policía|警车|Polícia|Police
Tem, đèn, còi|Livery, lights, siren|Vinilo, luces, sirena|涂装、警灯、警笛|Adesivo, luzes, sirene|Livrée, feux, sirène
Chưa rõ công dụng|Purpose not known|Uso desconocido|用途不明|Uso desconhecido|Rôle inconnu
Tem police|Police livery|Vinilo policial|警用涂装|Adesivo policial|Livrée de police
Bộ đèn chớp|Light set|Juego de luces|闪灯组|Conjunto de luzes|Jeu de feux
Tiếng còi|Siren sound|Sonido de sirena|警笛声|Som da sirene|Son de sirène
Bộ đàm police|Police scanner|Escáner policial|警用电台|Rádio policial|Scanner de police
Máy đọc biển số|Plate reader|Lector de matrículas|车牌识别器|Leitor de placas|Lecteur de plaques
Vách ngăn cốp|Cargo partition|Separador de carga|货舱隔板|Divisória de carga|Cloison de coffre
Đèn rọi cột kính|Police spotlight|Foco de policía|警用探照灯|Holofote policial|Projecteur de police
Chế độ Police Spec|Police spec|Modo Police Spec|Police Spec 模式|Modo Police Spec|Mode Police Spec
Không gắn|Not fitted|Sin montar|不安装|Sem montar|Non monté
Không gắn · {n} lựa chọn|Not fitted · {n} choices|Sin montar · {n} opciones|未安装 · {n} 个选项|Sem montar · {n} opções|Non monté · {n} choix
Còi, đèn không chạy trong game? Bật Chế độ Police Spec: xe khác sẽ nhường đường. Đổi lại xe không đổ xăng và không độ được trong game. Mới thử trên PS5 với Bison 1800.|Siren or lights not working in the game? Turn on Police spec: traffic then makes way. In exchange the car can't be refuelled or modded in the game. Tested on a PS5 with the Bison 1800 only.|¿La sirena o las luces no funcionan en el juego? Activa Police Spec: el tráfico se aparta. A cambio, el auto no reposta ni se modifica en el juego. Probado en PS5 solo con la Bison 1800.|游戏中警笛或警灯不工作？开启 Police Spec：其他车辆会让路。代价是该车在游戏中不能加油和改装。仅在 PS5 上用 Bison 1800 测试过。|A sirene ou as luzes não funcionam no jogo? Ative o Police Spec: o trânsito abre caminho. Em troca, o carro não abastece nem recebe mods no jogo. Testado no PS5 só com a Bison 1800.|La sirène ou les feux ne marchent pas en jeu ? Active Police Spec : la circulation s'écarte. En échange, la voiture ne peut plus faire le plein ni être modifiée en jeu. Testé sur PS5 avec la Bison 1800 seulement.
Garage Development Build không tải được 3D của Save Garage, nó chỉ có bộ 184 xe. Muốn thêm xe thì cần Save Garage bản chính thức.|Garage Development Build can't fetch Save Garage's 3D models; it only has the pack of 184 cars. For more cars you need the official Save Garage.|Garage Development Build no puede descargar los modelos 3D de Save Garage; solo tiene el paquete de 184 autos. Para más autos necesitas el Save Garage oficial.|Garage Development Build 无法下载 Save Garage 的 3D 模型，只有 184 辆车的资源包。需要更多车辆请使用官方版 Save Garage。|O Garage Development Build não baixa os modelos 3D do Save Garage; só tem o pacote de 184 carros. Para mais carros, use o Save Garage oficial.|Garage Development Build ne peut pas télécharger les modèles 3D de Save Garage ; il n'a que le pack de 184 voitures. Pour plus de voitures, il faut le Save Garage officiel.
Không tải được ảnh.|The picture did not load.|No se pudo cargar la imagen.|图片无法加载。|A imagem não carregou.|L'image n'a pas pu être chargée.
Ảnh minh họa: {x}|Example photo: {x}|Foto de ejemplo: {x}|示例照片：{x}|Foto de exemplo: {x}|Photo d'exemple : {x}
Xem ảnh tem trên GTA Wiki:|Livery photos on GTA Wiki:|Fotos de los vinilos en GTA Wiki:|GTA Wiki 上的涂装照片：|Fotos dos adesivos na GTA Wiki:|Photos des livrées sur GTA Wiki :
Danh sách xe|Car list|Lista de autos|车辆列表|Lista de carros|Liste des voitures
☰ Danh sách xe|☰ Cars|☰ Autos|☰ 车辆|☰ Carros|☰ Voitures
Ngôn ngữ|Language|Idioma|语言|Idioma|Langue
File 3D|3D files|Archivos 3D|3D 文件|Arquivos 3D|Fichiers 3D
Tìm xe|Find a car|Buscar auto|搜索车辆|Buscar carro|Chercher une voiture
Loại xe|Car type|Tipo de auto|车型|Tipo de carro|Type de voiture
Mọi loại xe|All types|Todos los tipos|所有车型|Todos os tipos|Tous les types
Tạo được mã|Code available|Con código|可生成代码|Com código|Code possible
Có 3D|Has 3D|Con 3D|有 3D|Com 3D|Avec 3D
Chọn một chiếc xe để bắt đầu|Pick a car to start|Elige un auto para empezar|选择一辆车开始|Escolha um carro para começar|Choisissez une voiture pour commencer
Chọn xe ở danh sách bên trái, độ ở cột bên phải, rồi bấm Tạo mã để đưa vào Save Garage.|Pick a car on the left, tune it on the right, then press Make code to take it to Save Garage.|Elige un auto a la izquierda, modifícalo a la derecha y pulsa Crear código para llevarlo a Save Garage.|在左侧选车，在右侧改装，然后点“生成代码”导入 Save Garage。|Escolha um carro à esquerda, modifique à direita e clique em Criar código para levar ao Save Garage.|Choisissez une voiture à gauche, modifiez-la à droite, puis cliquez sur Créer le code pour l'importer dans Save Garage.
Bấm để xem chi tiết|Click for details|Clic para ver detalles|点击查看详情|Clique para ver detalhes|Cliquez pour les détails
Trước|Front|Frente|前|Frente|Avant
Ngang|Side|Lado|侧|Lado|Côté
Sau|Rear|Atrás|后|Traseira|Arrière
Trên|Top|Arriba|顶|Topo|Dessus
Xoay|Spin|Girar|旋转|Girar|Tourner
Sơn thử|Try paint|Probar pintura|试色|Testar pintura|Essai peinture
Kiểu|Kind|Tipo|类型|Tipo|Type
Mỗi lần một kiểu khác|A different one each time|Uno distinto cada vez|每次不同|Um diferente a cada vez|Un différent à chaque fois
Xe cảnh sát, cứu hộ của game|The game's own police or rescue car|Auto de policía o rescate del juego|游戏自带警车或救援车|Carro de polícia ou resgate do jogo|Voiture de police ou de secours du jeu
Thêm tem của đơn vị khác|Another department's livery added|Con la decoración de otro departamento|换上其他部门涂装|Com a pintura de outro departamento|Avec la livrée d'un autre service
Xe cảnh sát cộng đồng làm|Police car made by the community|Auto de policía hecho por la comunidad|社区制作的警车|Carro de polícia feito pela comunidade|Voiture de police faite par la communauté
Loại này không đổ xăng và không độ được trong game.|It can't be refuelled or modded in the game.|En el juego no admite combustible ni modificaciones.|在游戏中无法加油或改装。|No jogo não abastece nem aceita modificações.|En jeu, ni carburant ni modifications.
Mẫu 3D lấy từ Save Garage trên máy này|3D model kept by Save Garage on this PC|Modelo 3D guardado por Save Garage en este PC|本机 Save Garage 保存的 3D 模型|Modelo 3D guardado pelo Save Garage neste PC|Modèle 3D gardé par Save Garage sur ce PC
Lấy thêm từ Save Garage bản chính thức: đóng nó, bấm Bật lưu 3D, mở lại rồi mở từng xe ở dạng 3D, xong bấm Quét lại Save Garage ở đây.|To get more from the official Save Garage: close it, press Keep 3D models, start it again and open each car in 3D, then press Rescan Save Garage here.|Para obtener más del Save Garage oficial: ciérralo, pulsa Guardar modelos 3D, ábrelo de nuevo y abre cada auto en 3D; luego pulsa aquí Volver a buscar en Save Garage.|从官方版 Save Garage 获取更多：关闭它，按“保留 3D 模型”，重新启动并以 3D 打开每辆车，然后在此按“重新扫描 Save Garage”。|Para obter mais do Save Garage oficial: feche-o, aperte Guardar modelos 3D, abra de novo e abra cada carro em 3D; depois aperte aqui Procurar de novo no Save Garage.|Pour en obtenir plus du Save Garage officiel : ferme-le, appuie sur Garder les modèles 3D, relance-le et ouvre chaque voiture en 3D, puis appuie ici sur Rescanner Save Garage.
Bật lưu 3D|Keep 3D models|Guardar modelos 3D|保留 3D 模型|Guardar modelos 3D|Garder les modèles 3D
Lấy được {n} xe từ Save Garage.|{n} cars taken from Save Garage.|{n} autos obtenidos de Save Garage.|从 Save Garage 取得 {n} 辆车。|{n} carros obtidos do Save Garage.|{n} voitures prises de Save Garage.
Save Garage đang tắt lưu 3D nên xe mở ở đó không được giữ lại. Đóng Save Garage rồi bấm Bật lưu 3D.|Save Garage isn't set to keep 3D models, so cars opened there aren't saved. Close Save Garage, then press Keep 3D models.|Save Garage no guarda los modelos 3D, así que los autos abiertos allí no quedan guardados. Ciérralo y pulsa Guardar modelos 3D.|Save Garage 未开启保留 3D 模型，因此在其中打开的车不会保存。关闭 Save Garage，然后按“保留 3D 模型”。|O Save Garage não está guardando os modelos 3D, então os carros abertos lá não ficam salvos. Feche-o e aperte Guardar modelos 3D.|Save Garage ne garde pas les modèles 3D, donc les voitures ouvertes là-bas ne sont pas conservées. Ferme-le, puis appuie sur Garder les modèles 3D.
Không thấy dữ liệu của Save Garage trên máy này. Mở nó một lần rồi quét lại.|No Save Garage data found on this PC. Open it once, then rescan.|No hay datos de Save Garage en este PC. Ábrelo una vez y vuelve a buscar.|此电脑上未找到 Save Garage 数据。先打开它一次再重新扫描。|Nenhum dado do Save Garage neste PC. Abra-o uma vez e procure de novo.|Aucune donnée de Save Garage sur ce PC. Ouvre-le une fois, puis rescanne.
Đã bật lưu 3D nhưng Save Garage chưa lưu xe nào. Mở lại nó rồi mở một xe ở dạng 3D. Chỉ bản chính thức tải được 3D, bản chạy từ mã nguồn thì không.|Keeping is on, but Save Garage has kept no car yet. Restart it and open a car in 3D. Only an official release can fetch the models, not a copy run from source.|El guardado está activo, pero Save Garage aún no guardó ningún auto. Reinícialo y abre un auto en 3D. Solo la versión oficial puede descargar los modelos, no una copia desde el código fuente.|已开启保留，但 Save Garage 还没有保存任何车。重新启动并以 3D 打开一辆车。只有官方版能下载模型，从源代码运行的不行。|A opção está ligada, mas o Save Garage ainda não guardou nenhum carro. Reinicie-o e abra um carro em 3D. Só a versão oficial baixa os modelos, não uma cópia do código-fonte.|La conservation est active, mais Save Garage n'a encore gardé aucune voiture. Relance-le et ouvre une voiture en 3D. Seule la version officielle peut télécharger les modèles, pas une copie lancée depuis le code source.
Chưa đủ chi tiết, mở lại ở đó và chờ tải xong: {x}|Pieces are missing; open again there and wait for it to load: {x}|Faltan piezas; ábrelos allí otra vez y espera a que carguen: {x}|缺少部件，请在其中重新打开并等待加载完成：{x}|Faltam peças; abra de novo lá e espere carregar: {x}|Il manque des pièces ; rouvre-les là-bas et attends la fin du chargement : {x}
Đã bật. Mở lại Save Garage, mở xe ở dạng 3D, rồi bấm Quét lại Save Garage.|Done. Start Save Garage again, open a car in 3D, then press Rescan Save Garage.|Listo. Abre Save Garage de nuevo, abre un auto en 3D y pulsa Volver a buscar en Save Garage.|已开启。重新启动 Save Garage，以 3D 打开一辆车，然后按“重新扫描 Save Garage”。|Pronto. Abra o Save Garage de novo, abra um carro em 3D e aperte Procurar de novo no Save Garage.|C'est fait. Relance Save Garage, ouvre une voiture en 3D, puis appuie sur Rescanner Save Garage.
Không bật được: không đọc được config.json của Save Garage.|Couldn't turn it on: Save Garage's config.json can't be read.|No se pudo activar: no se puede leer el config.json de Save Garage.|无法开启：读不了 Save Garage 的 config.json。|Não deu para ligar: não é possível ler o config.json do Save Garage.|Impossible de l'activer : le config.json de Save Garage est illisible.
Save Garage có 3D của {n} xe này, mở từng xe ở đó một lần là hiện ở đây: {x}|Save Garage has 3D for these {n}. Open each one there once and it shows here: {x}|Save Garage tiene 3D de estos {n}. Abre cada uno allí una vez y aparecerá aquí: {x}|Save Garage 有这 {n} 辆车的 3D，在其中各打开一次即可在此显示：{x}|O Save Garage tem 3D destes {n}. Abra cada um lá uma vez e ele aparece aqui: {x}|Save Garage a la 3D de ces {n}. Ouvre chacun là-bas une fois et il s'affiche ici : {x}
Theo xe mẫu|Follow example cars|Seguir autos de ejemplo|参考样车|Seguir carros de exemplo|Suivre des voitures modèles
Có, theo xe đã học|Yes, cars it has learned|Sí, los autos aprendidos|是，参考已学车辆|Sim, os carros aprendidos|Oui, les voitures apprises
Xe mẫu đã học|Example cars|Autos de ejemplo|已学样车|Carros de exemplo|Voitures modèles
Dán mã SGV của xe trông đẹp, tool sẽ độ theo dáng gầm, mâm và món của nó. Mã và biển số không được lưu.|Paste the SGV code of a car you like. Random builds will follow its stance, wheels and parts. The code and plate are not kept.|Pega el código SGV de un auto que te guste. Las creaciones al azar seguirán su postura, rines y piezas. No se guardan el código ni la placa.|粘贴你喜欢的车的 SGV 代码，随机改装会参考它的姿态、轮毂和配件。不会保存代码和车牌。|Cole o código SGV de um carro de que você gosta. As criações aleatórias seguirão a postura, as rodas e as peças dele. O código e a placa não são guardados.|Colle le code SGV d'une voiture qui te plaît. Les créations aléatoires suivront son assiette, ses jantes et ses pièces. Le code et la plaque ne sont pas gardés.
Mã xe|Car code|Código del auto|车辆代码|Código do carro|Code de la voiture
Không|No|No|否|Não|Non
Học xe này|Learn this car|Aprender este auto|学习这辆车|Aprender este carro|Apprendre cette voiture
Tự đoán|Guess it|Adivinar|自动判断|Adivinhar|Deviner
Mọi kiểu|Any kind|Cualquier tipo|任意类型|Qualquer tipo|Tous les types
Có sẵn trong tool|Comes with the tool|Incluido en la herramienta|工具自带|Incluído na ferramenta|Fourni avec l'outil
Đã học {n} xe.|Learned {n} cars.|Autos aprendidos: {n}.|已学习 {n} 辆车。|Carros aprendidos: {n}.|Voitures apprises : {n}.
Dán mã xe vào ô trước đã.|Paste a car code first.|Primero pega un código de auto.|请先粘贴车辆代码。|Cole um código de carro primeiro.|Colle d'abord un code de voiture.
theo mẫu {x}|after {x}|según {x}|参考 {x}|a partir de {x}|d'après {x}
Một tông|One hue|Un solo tono|同色系|Um só tom|Une seule teinte
Tông liền kề|Neighbouring hues|Tonos vecinos|邻近色|Tons vizinhos|Teintes voisines
Tương phản|Contrast|Contraste|对比色|Contraste|Contraste
Bộ ba màu|Triad|Tríada|三角配色|Tríade|Triade
Điểm ánh kim|Metal accent|Acento metálico|金属点缀|Detalhe metálico|Touche métallique
Nền trung tính, điểm nhấn|Neutral with an accent|Neutro con un acento|中性底色加点缀|Neutro com um destaque|Neutre avec une touche de couleur
Trung tính|Neutral|Neutro|中性色|Neutro|Neutre
Một màu, nền trung tính|One colour, the rest neutral|Un color, el resto neutro|单色配中性色|Uma cor, o resto neutro|Une couleur, le reste neutre
Chất lượng|Quality|Calidad|画质|Qualidade|Qualité
Nhẹ|Light|Ligera|低|Leve|Légère
Thường|Normal|Normal|标准|Normal|Normale
Cao|High|Alta|高|Alta|Haute
Mức Cao nét hơn, nhưng cần card đồ họa khỏe|High is sharper, but needs a good graphics card|Alta es más nítida, pero necesita una buena tarjeta gráfica|高画质更清晰，但需要较好的显卡|Alta é mais nítida, mas precisa de uma boa placa de vídeo|Haute est plus nette, mais demande une bonne carte graphique
Card đồ họa không đủ bộ nhớ nên 3D đã giảm chất lượng.|The graphics card ran out of memory, so the 3D quality was lowered.|La tarjeta gráfica se quedó sin memoria y se bajó la calidad 3D.|显存不足，已降低 3D 画质。|A placa de vídeo ficou sem memória e a qualidade 3D foi reduzida.|La carte graphique manque de mémoire : la qualité 3D a été réduite.
Nền|Background|Fondo|背景|Fundo|Fond
Gara|Garage|Garaje|车库|Garagem|Garage
Xưởng|Workshop|Taller|改装店|Oficina|Atelier
Thiếu file 3D của món này, vẫn có trong mã|This part's 3D file is missing, still in the code|Falta el archivo 3D de esta pieza, pero está en el código|缺少此部件的 3D 文件，但代码中有|Falta o arquivo 3D desta peça, mas está no código|Fichier 3D de la pièce manquant, mais présente dans le code
Bộ 3D của xe này không có món này, vẫn có trong mã|This car's 3D files don't have this part, still in the code|Los archivos 3D de este auto no tienen esta pieza, pero está en el código|此车的 3D 文件没有该部件，但代码中有|Os arquivos 3D deste carro não têm esta peça, mas está no código|Les fichiers 3D de cette voiture n'ont pas cette pièce, mais elle est dans le code
Bánh xe này là một khối liền nên hình không thay mâm được, vẫn có trong mã|This car's wheel is one piece in 3D, so new rims can't be shown, still in the code|La rueda de este auto es una sola pieza en 3D y no se pueden mostrar otros rines, pero están en el código|此车的 3D 车轮是一整块，无法显示新轮圈，但代码中有|A roda deste carro é uma peça só em 3D e não dá para mostrar outros aros, mas estão no código|La roue de cette voiture est d'un seul bloc en 3D : les jantes ne s'affichent pas, mais sont dans le code
Hình 3D của xe này không có chỗ nhận màu này, vẫn có trong mã|This car's 3D has no spot that takes this colour, still in the code|El 3D de este auto no tiene dónde mostrar este color, pero está en el código|此车的 3D 没有可显示该颜色的部位，但代码中有|O 3D deste carro não tem onde mostrar esta cor, mas está no código|Le 3D de cette voiture n'a pas d'endroit pour cette couleur, mais elle est dans le code
Màu này chỉ hiện trên món độ chưa gắn vào xe, vẫn có trong mã|This colour only shows on a part that isn't fitted, still in the code|Este color solo se ve en una pieza que no está puesta, pero está en el código|该颜色只在尚未安装的部件上显示，但代码中有|Esta cor só aparece em uma peça que não está instalada, mas está no código|Cette couleur ne se voit que sur une pièce non montée, mais elle est dans le code
Game không ghi mã màu cho món này nên hình giữ màu zin, vẫn có trong mã|The game's data gives no colour code for this, so the picture keeps the stock colour, still in the code|Los datos del juego no dan código de color, la imagen conserva el color de fábrica, pero está en el código|游戏数据未提供该项的颜色代码，画面保持原厂颜色，但代码中有|Os dados do jogo não dão o código da cor, a imagem mantém a cor de fábrica, mas está no código|Les données du jeu ne donnent pas de code couleur : l'image garde celle d'origine, mais elle est dans le code
Game chỉ ghi tên màu, hình hiện màu gần giống|The game only names this colour, the picture shows a near one|El juego solo da el nombre del color, se muestra uno parecido|游戏只给出颜色名称，画面显示相近颜色|O jogo só dá o nome da cor, a imagem mostra uma parecida|Le jeu ne donne que le nom de la couleur, l'image en montre une proche
Sơn đổi màu theo góc nhìn, hình chỉ hiện một màu|This paint shifts with the angle, the picture shows one colour|Esta pintura cambia según el ángulo, la imagen muestra un solo color|此漆随角度变色，画面只显示一种颜色|Esta pintura muda com o ângulo, a imagem mostra uma só cor|Cette peinture change selon l'angle, l'image n'en montre qu'une couleur
Xưởng, chiều|Workshop, afternoon|Taller, tarde|改装店（傍晚）|Oficina, tarde|Atelier, après-midi
Xưởng, tối|Workshop, evening|Taller, noche|改装店（夜晚）|Oficina, noite|Atelier, soir
Đen nhẹ máy nhất, Xưởng đẹp nhất nhưng nặng nhất|Black is the lightest to draw, Workshop the finest and the heaviest|Negro es el más ligero, Taller el más vistoso y el más pesado|黑色最省资源，改装店最精美但最吃性能|Preto é o mais leve, Oficina o mais bonito e o mais pesado|Noir est le plus léger, Atelier le plus beau et le plus lourd
Đen|Black|Negro|黑|Preto|Noir
Xám|Grey|Gris|灰|Cinza|Gris
Trắng|White|Blanco|白|Branco|Blanc
Đỏ|Red|Rojo|红|Vermelho|Rouge
Cam|Orange|Naranja|橙|Laranja|Orange
Vàng|Yellow|Amarillo|黄|Amarelo|Jaune
Xanh lá|Green|Verde|绿|Verde|Vert
Xanh dương|Blue|Azul|蓝|Azul|Bleu
Tím|Purple|Morado|紫|Roxo|Violet
Hồng|Pink|Rosa|粉|Rosa|Rose
Nâu|Brown|Marrón|棕|Marrom|Brun
Vàng kim|Gold|Dorado|金|Dourado|Doré
Gợi ý món mượn hợp xe|Suggested parts from other cars|Piezas sugeridas de otros autos|推荐的借用部件|Peças sugeridas de outros carros|Pièces d'autres voitures suggérées
Chọn một phong cách để xem gợi ý.|Pick a style to see suggestions.|Elige un estilo para ver sugerencias.|选择风格以查看推荐。|Escolha um estilo para ver sugestões.|Choisis un style pour voir des suggestions.
Theo phong cách {x}. Trỏ chuột để xem 3D, bấm để gắn, bấm lại để bỏ.|For {x}. Point to see it in 3D, click to fit, click again to remove.|Para {x}. Apunta para verla en 3D, haz clic para montarla y otra vez para quitarla.|适合{x}。悬停查看 3D，点击安装，再次点击移除。|Para {x}. Aponte para ver em 3D, clique para montar e de novo para tirar.|Pour {x}. Survole pour voir en 3D, clique pour monter, reclique pour retirer.
Không có món mượn nào hợp phong cách {x} cho xe này.|No borrowed part suits {x} on this car.|Ninguna pieza prestada va con {x} en este auto.|没有适合此车{x}风格的借用部件。|Nenhuma peça emprestada combina com {x} neste carro.|Aucune pièce empruntée ne va avec {x} sur cette voiture.
xe này chưa có món kiểu đó|this car has none of that kind|este auto no tiene de ese tipo|此车没有这类部件|este carro não tem desse tipo|cette voiture n'en a pas de ce type
đúng kiểu hơn món của xe|truer to the style than the car's own|más fiel al estilo que la propia|比原车部件更符合风格|mais fiel ao estilo que a do carro|plus fidèle au style que celle d'origine
một lựa chọn khác|another choice|otra opción|另一种选择|outra opção|un autre choix
chưa đo được|not measured|sin medir|未测量|não medida|non mesurée
Xe chưa có 3D: {n}/{all}|Vehicles without 3D: {n}/{all}|Vehículos sin 3D: {n}/{all}|没有 3D 的载具：{n}/{all}|Veículos sem 3D: {n}/{all}|Véhicules sans 3D : {n}/{all}
Copy danh sách|Copy list|Copiar lista|复制列表|Copiar lista|Copier la liste
* có ảnh thay cho 3D|* has a picture instead of 3D|* tiene foto en lugar de 3D|* 以图片代替 3D|* tem foto no lugar do 3D|* photo à la place de la 3D
Kiểm tra món mượn trên file 3D của máy này|Check borrowed parts on this PC's 3D files|Comprobar piezas prestadas con los archivos 3D de este PC|用本机 3D 文件检查借用部件|Verificar peças emprestadas com os arquivos 3D deste PC|Vérifier les pièces empruntées avec les fichiers 3D de ce PC
Đo xem món mượn của mọi xe có nằm đúng chỗ không. Không đổi gì trong file. Tải báo cáo về nếu muốn gửi cho người khác xem.|Measures whether borrowed parts sit right on every car. Changes nothing in the files. Download the report to send it to someone.|Mide si las piezas prestadas quedan en su sitio en cada auto. No cambia los archivos. Descarga el informe para enviarlo.|测量借用部件在每辆车上的位置是否正确。不会更改文件。可下载报告发送给他人。|Mede se as peças emprestadas ficam no lugar em cada carro. Não altera os arquivos. Baixe o relatório para enviar.|Mesure si les pièces empruntées tombent en place sur chaque voiture. Ne modifie aucun fichier. Télécharge le rapport pour l'envoyer.
Bắt đầu đo|Start|Empezar|开始测量|Começar|Démarrer
Tải báo cáo|Download report|Descargar informe|下载报告|Baixar relatório|Télécharger le rapport
Đang đo: {a}/{b} xe|Measuring: {a}/{b} cars|Midiendo: {a}/{b} autos|测量中：{a}/{b} 辆|Medindo: {a}/{b} carros|Mesure : {a}/{b} voitures
Chưa có file 3D nào để đo.|There are no 3D files to measure yet.|Aún no hay archivos 3D para medir.|还没有可测量的 3D 文件。|Ainda não há arquivos 3D para medir.|Pas encore de fichiers 3D à mesurer.
Đã đo {n} xe: {a} món đúng chỗ, {b} món lệch, {c} món không đo được.|Measured {n} cars: {a} parts sit right, {b} are off, {c} could not be measured.|{n} autos medidos: {a} piezas en su sitio, {b} desplazadas, {c} sin medir.|已测量 {n} 辆：{a} 个到位，{b} 个偏移，{c} 个无法测量。|{n} carros medidos: {a} peças no lugar, {b} deslocadas, {c} sem medir.|{n} voitures mesurées : {a} pièces en place, {b} décalées, {c} non mesurées.
Món đang chọn|Selected part|Pieza elegida|所选部件|Peça escolhida|Pièce choisie
Ẩn|Hide|Ocultar|隐藏|Ocultar|Masquer
Về zin|Back to stock|Volver a serie|恢复原厂|Voltar ao original|Remettre d'origine
Xóa khỏi xe|Take off the car|Quitar del auto|从车上拆除|Tirar do carro|Retirer de la voiture
Bấm để đổi|Click to change|Haz clic para cambiar|点击更换|Clique para trocar|Cliquez pour changer
Bấm để đổi màu sơn|Click to change the paint|Haz clic para cambiar la pintura|点击更换车漆|Clique para trocar a pintura|Cliquez pour changer la peinture
Đổi màu sơn|Change paint|Cambiar pintura|更换车漆|Trocar pintura|Changer la peinture
Bám món|Follow part|Seguir pieza|跟随部件|Seguir peça|Suivre la pièce
Mở một món trong danh sách thì camera bay tới món đó|Open a part in the list and the camera flies to it|Abre una pieza de la lista y la cámara va hasta ella|在列表中打开部件时，镜头会移到该部件|Abra uma peça na lista e a câmera vai até ela|Ouvrez une pièce de la liste et la caméra s'en approche
Bẻ lái|Steer|Girar ruedas|转向|Esterçar|Braquer
Bẻ bánh trước: phải, trái, rồi thẳng lại. Chỉ để xem|Turns the front wheels: right, left, then straight. For viewing only|Gira las ruedas delanteras: derecha, izquierda y rectas. Solo para ver|转动前轮:右、左、回正,仅供观看|Vira as rodas da frente: direita, esquerda e retas. Só para ver|Braque les roues avant : droite, gauche, puis droit. Pour l'aperçu seulement
So với zin|Compare with stock|Comparar con la de serie|与原厂对比|Comparar com original|Comparer à l'origine
Đặt xe zin cạnh xe đang độ, kéo qua lại để xem khác gì|Puts the stock car next to your build. Drag to see what changed|Pone el coche de serie junto a tu versión. Arrastra para ver los cambios|将原厂车与你的改装并排，拖动查看差别|Coloca o carro original ao lado do seu. Arraste para ver o que mudou|Place la voiture d'origine à côté de la vôtre. Faites glisser pour voir les différences
Xe zin|Stock|De serie|原厂|Original|D'origine
Đang độ|Your build|Tu versión|你的改装|Seu carro|Votre version
Kéo để so xe zin với xe đang độ|Drag to compare the stock car with your build|Arrastra para comparar el coche de serie con tu versión|拖动对比原厂车与你的改装|Arraste para comparar o carro original com o seu|Faites glisser pour comparer la voiture d'origine et la vôtre
Đang chụp xe zin...|Taking a picture of the stock car...|Capturando el coche de serie...|正在拍摄原厂车...|Capturando o carro original...|Capture de la voiture d'origine...
Chưa so được. Đợi 3D hiện xong rồi thử lại.|Can't compare yet. Wait for the 3D view, then try again.|Aún no se puede comparar. Espera a que cargue el 3D e inténtalo de nuevo.|暂时无法对比。请等 3D 加载完成后重试。|Ainda não dá para comparar. Espere o 3D carregar e tente de novo.|Comparaison impossible pour l'instant. Attendez la vue 3D, puis réessayez.
Kính chắn gió|Windscreen|Parabrisas|挡风玻璃|Para-brisa|Pare-brise
Kính xe|Window|Ventanilla|车窗|Vidro|Vitre
Đèn xi nhan|Indicator|Intermitente|转向灯|Pisca|Clignotant
Đèn sau|Tail light|Luz trasera|尾灯|Lanterna traseira|Feu arrière
Đèn lùi|Reversing light|Luz de marcha atrás|倒车灯|Luz de ré|Feu de recul
Đèn sương mù|Fog light|Faro antiniebla|雾灯|Farol de neblina|Feu antibrouillard
Đèn biển số|Plate light|Luz de matrícula|牌照灯|Luz da placa|Éclairage de plaque
Đèn phụ|Extra light|Luz auxiliar|辅助灯|Luz auxiliar|Feu supplémentaire
Khoang máy|Engine bay|Vano motor|发动机舱|Cofre do motor|Compartiment moteur
Ăng ten|Aerial|Antena|天线|Antena|Antenne
Cốp xe|Boot|Maletero|后备箱|Porta-malas|Coffre
Vè xe|Wing|Aleta|翼子板|Para-lama|Aile
Đổi món|Change part|Cambiar pieza|更换部件|Trocar peça|Changer la pièce
Hiện lại ({n})|Show again ({n})|Mostrar ({n})|重新显示（{n}）|Mostrar ({n})|Réafficher ({n})
Zin: {x}|Stock: {x}|De serie: {x}|原厂：{x}|Original: {x}|D'origine : {x}
Đồ zin của xe|The car's stock part|Pieza de serie del auto|原厂部件|Peça original do carro|Pièce d'origine
Nằm ở: {x}|Found in: {x}|Está en: {x}|位置：{x}|Está em: {x}|Se trouve dans : {x}
Không có trong danh sách món của xe nên chỉ ẩn được.|Not in this car's part lists, so it can only be hidden.|No está en las listas del auto: solo se puede ocultar.|不在此车的部件列表中，只能隐藏。|Não está nas listas do carro: só dá para ocultar.|Absente des listes de la voiture : on peut seulement la masquer.
Đã đổi {x}. Bấm Hoàn tác để lấy lại.|Changed {x}. Press Undo to get it back.|{x} cambiado. Pulsa Deshacer para recuperarlo.|已更改{x}，按“撤销”可恢复。|{x} alterado. Use Desfazer para voltar.|{x} modifié. Annuler pour revenir.
Vỏ xe|Body shell|Carrocería|车壳|Carroceria|Carrosserie
Khung gầm|Chassis|Chasis|底盘|Chassi|Châssis
Chỉ để xem, không vào mã|Preview only, not in the code|Solo vista previa, no va en el código|仅供预览，不写入代码|Só para ver, não entra no código|Aperçu seulement, absent du code
Bề mặt sơn thử|Preview finish|Acabado de prueba|试色质感|Acabamento de teste|Finition d'essai
Bóng|Gloss|Brillante|亮光|Brilhante|Brillant
Ánh kim|Metallic|Metalizado|金属|Metálico|Métallisé
Mờ|Matte|Mate|哑光|Fosco|Mat
Độ xe|Tuning|Modificar|改装|Modificar|Modifier
Từng món|Parts|Piezas|配件|Peças|Pièces
Phong cách|Styles|Estilos|风格|Estilos|Styles
Đã lưu|Saved|Guardados|已保存|Salvos|Enregistrés
Nhóm phụ tùng|Part groups|Grupos de piezas|配件分类|Grupos de peças|Groupes de pièces
Tìm món độ, ví dụ: mâm, cánh gió|Find a part, e.g. rims, spoiler|Buscar pieza: rines, alerón|搜索配件，如轮毂、尾翼|Buscar peça: rodas, aerofólio|Chercher une pièce : jantes, aileron
Tìm món độ|Find a part|Buscar pieza|搜索配件|Buscar peça|Chercher une pièce
Chỉ món đã đổi ({n})|Changed only ({n})|Solo cambiadas ({n})|仅看已改 ({n})|Só alteradas ({n})|Modifiées seulement ({n})
↶ Hoàn tác|↶ Undo|↶ Deshacer|↶ 撤销|↶ Desfazer|↶ Annuler
↷ Làm lại|↷ Redo|↷ Rehacer|↷ 重做|↷ Refazer|↷ Rétablir
Về zin toàn bộ|Reset all to stock|Todo a serie|全部恢复原厂|Tudo original|Tout d'origine
Đã về zin. Bấm Hoàn tác để lấy lại.|Back to stock. Press Undo to get it back.|De serie. Pulsa Deshacer para recuperarlo.|已恢复原厂。点“撤销”可找回。|Original. Clique em Desfazer para voltar.|D'origine. Cliquez sur Annuler pour revenir.
Độ theo phong cách|Tune by style|Modificar por estilo|按风格改装|Modificar por estilo|Modifier par style
Tùy chọn thêm|More options|Más opciones|更多选项|Mais opções|Plus d'options
Tông màu|Colours|Colores|配色|Cores|Couleurs
Pha thêm phong cách|Mix in a style|Mezclar con|混合风格|Misturar estilo|Mélanger un style
Mức độ|Amount|Nivel|改装程度|Nível|Niveau
Nhẹ: chỉ Mod Shop|Light: Mod Shop only|Leve: solo Mod Shop|轻度：仅 Mod Shop|Leve: só Mod Shop|Léger : Mod Shop seul
Đầy đủ|Full|Completo|完整|Completo|Complet
Tối đa|Maximum|Máximo|最大|Máximo|Maximum
Số lặp lại (seed)|Seed|Semilla|种子|Semente|Graine
Để trống|Leave empty|Dejar vacío|留空|Deixe vazio|Laisser vide
Độ xe này|Tune this car|Modificar este auto|改装这辆车|Modificar este carro|Modifier cette voiture
Bản độ có sẵn trong game|Builds from the game|Versiones del juego|游戏自带改装|Versões do jogo|Versions du jeu
Tạo nhiều xe một lúc|Make several cars|Crear varios autos|批量生成|Criar vários carros|Créer plusieurs voitures
Xe|Car|Auto|车辆|Carro|Voiture
Pha thêm|Mix|Mezcla|混合|Mistura|Mélange
Số xe (1–15)|Cars (1–15)|Autos (1–15)|数量 (1–15)|Carros (1–15)|Voitures (1–15)
Seed|Seed|Semilla|种子|Semente|Graine
Tạo hàng loạt|Make them|Crear|开始生成|Criar|Créer
Copy tất cả|Copy all|Copiar todo|全部复制|Copiar tudo|Tout copier
Tải .txt|Download .txt|Descargar .txt|下载 .txt|Baixar .txt|Télécharger .txt
Tải .json|Download .json|Descargar .json|下载 .json|Baixar .json|Télécharger .json
Xuất file JSON|Export JSON|Exportar JSON|导出 JSON|Exportar JSON|Exporter en JSON
Biển số|Plate|Placa|车牌|Placa|Plaque
Tạo mã|Make code|Crear código|生成代码|Criar código|Créer le code
Copy mã|Copy code|Copiar código|复制代码|Copiar código|Copier le code
Lưu|Save|Guardar|保存|Salvar|Enregistrer
Đóng|Close|Cerrar|关闭|Fechar|Fermer
File trong thư mục Save Garage được tự tìm. Có thể thêm file .zip hoặc thư mục khác, không cần giải nén.|Files in the Save Garage folder are found automatically. You can add another .zip or folder without unzipping it.|Los archivos de la carpeta de Save Garage se encuentran solos. Puedes añadir otro .zip o carpeta sin descomprimir.|会自动查找 Save Garage 文件夹中的文件。也可添加其他 .zip 或文件夹，无需解压。|Os arquivos da pasta do Save Garage são achados sozinhos. Você pode adicionar outro .zip ou pasta sem descompactar.|Les fichiers du dossier Save Garage sont trouvés automatiquement. Vous pouvez ajouter un autre .zip ou dossier sans le décompresser.
Chọn file .zip|Choose a .zip|Elegir .zip|选择 .zip|Escolher .zip|Choisir un .zip
Chọn thư mục|Choose a folder|Elegir carpeta|选择文件夹|Escolher pasta|Choisir un dossier
Quét lại Save Garage|Rescan Save Garage|Volver a buscar en Save Garage|重新扫描 Save Garage|Procurar de novo no Save Garage|Rescanner Save Garage
Hoặc dán đường dẫn, ví dụ D:\\GTA6\\mm-hq.zip|Or paste a path, e.g. D:\\GTA6\\mm-hq.zip|O pega una ruta, p. ej. D:\\GTA6\\mm-hq.zip|或粘贴路径，如 D:\\GTA6\\mm-hq.zip|Ou cole um caminho, ex.: D:\\GTA6\\mm-hq.zip|Ou collez un chemin, ex. D:\\GTA6\\mm-hq.zip
Đường dẫn|Path|Ruta|路径|Caminho|Chemin
Thêm|Add|Añadir|添加|Adicionar|Ajouter
Tìm cản theo tên|Find a bumper by name|Buscar parachoques por nombre|按名称查找保险杠|Buscar para-choque por nome|Chercher un pare-chocs par nom
Tên cản hoặc tên xe|Bumper or car name|Nombre del parachoques o auto|保险杠或车辆名称|Nome do para-choque ou carro|Nom du pare-chocs ou de la voiture
Tên cản|Bumper name|Nombre del parachoques|保险杠名称|Nome do para-choque|Nom du pare-chocs
Vị trí|Position|Posición|位置|Posição|Position
Mọi vị trí|Any position|Cualquier posición|所有位置|Qualquer posição|Toutes positions
Phía trước|Front|Delantero|前部|Dianteiro|Avant
Phía sau|Rear|Trasero|后部|Traseiro|Arrière
Cả hai|Both|Ambos|前后|Ambos|Les deux
Chỉ món hợp xe đang chọn|Only parts for this car|Solo piezas para este auto|仅适合当前车辆|Só peças deste carro|Seulement pour cette voiture
Lưu bản độ|Save build|Guardar versión|保存改装|Salvar versão|Enregistrer la version
Tên|Name|Nombre|名称|Nome|Nom
Cản|Bumpers|Parachoques|保险杠|Para-choques|Pare-chocs
Thân xe|Body|Carrocería|车身|Carroceria|Carrosserie
Bánh xe|Wheels|Ruedas|车轮|Rodas|Roues
Máy|Engine|Motor|动力|Motor|Moteur
Sơn, tem|Paint|Pintura|涂装|Pintura|Peinture
Đèn|Lights|Luces|车灯|Luzes|Feux
Nội thất|Interior|Interior|内饰|Interior|Intérieur
Biển, còi|Plate, siren|Placa, sirena|车牌警笛|Placa, sirene|Plaque, sirène
Khác|Other|Otros|其他|Outros|Autres
Xe này chưa có file 3D|No 3D file for this car|Este auto no tiene archivo 3D|此车没有 3D 文件|Este carro não tem arquivo 3D|Pas de fichier 3D pour cette voiture
Vẫn độ và tạo mã được như bình thường. Muốn xem hình thì thêm file 3D của xe.|You can still tune it and make a code. Add its 3D file to see it.|Puedes modificarlo y crear el código igual. Añade su archivo 3D para verlo.|仍可改装并生成代码。添加 3D 文件即可预览。|Você ainda pode modificar e criar o código. Adicione o arquivo 3D para ver.|Vous pouvez quand même la modifier et créer un code. Ajoutez son fichier 3D pour la voir.
Không đọc được file 3D|Can't read the 3D file|No se puede leer el archivo 3D|无法读取 3D 文件|Não foi possível ler o arquivo 3D|Impossible de lire le fichier 3D
File bị lỗi hoặc thiếu dữ liệu.|The file is damaged or incomplete.|El archivo está dañado o incompleto.|文件损坏或不完整。|O arquivo está danificado ou incompleto.|Le fichier est abîmé ou incomplet.
Thêm file 3D|Add 3D file|Añadir archivo 3D|添加 3D 文件|Adicionar arquivo 3D|Ajouter un fichier 3D
Sơn {x}|Paint: {x}|Pintura: {x}|喷漆：{x}|Pintura: {x}|Peinture : {x}
Đầu xe|Front end|Parte delantera|车头|Frente do carro|Face avant
Đuôi xe|Rear end|Parte trasera|车尾|Traseira do carro|Face arrière
Hai bên|Sides|Laterales|两侧|Laterais|Côtés
Bộ kit|Kits|Kits|套件|Kits|Kits
Sơn từng chi tiết|Paint by part|Pintura por pieza|分件喷漆|Pintura por peça|Peinture par pièce
Màu khoang máy|Engine bay colours|Colores del motor|引擎舱颜色|Cores do cofre|Couleurs du moteur
Cỡ và dáng bánh|Wheel fitment|Medidas y postura|轮毂数据|Medidas e encaixe|Taille et calage
Màu mâm|Rim colours|Colores de rines|轮毂颜色|Cores das rodas|Couleurs des jantes
Chi tiết mâm|Rim details|Detalles de rines|轮毂细节|Detalhes das rodas|Détails des jantes
Gầm|Suspension|Suspensión|悬挂|Suspensão|Suspension
Turbo|Turbo|Turbo|涡轮|Turbo|Turbo
Tem dán|Stickers|Pegatinas|贴纸|Adesivos|Autocollants
Đồ trang trí|Decorations|Adornos|装饰|Enfeites|Décorations
Vải và da|Fabric and leather|Tela y cuero|织物与皮革|Tecido e couro|Tissu et cuir
Màu nội thất|Interior colours|Colores interiores|内饰颜色|Cores internas|Couleurs intérieures
Chất liệu|Materials|Materiales|材质|Materiais|Matières
Đèn thêm|Extra lights|Luces extra|附加车灯|Luzes extras|Feux additionnels
Vỏ đèn|Light housings|Carcasas de luces|灯壳|Carcaças das luzes|Boîtiers de feux
Gạt mưa|Wipers|Limpiaparabrisas|雨刷|Limpadores|Essuie-glaces
Vật liệu và tem|Finish and stickers|Acabado y pegatinas|材质与贴纸|Acabamento e adesivos|Finition et autocollants
Món bổ sung|Extra parts|Piezas extra|附加配件|Peças extras|Pièces en plus
Món chính|Main parts|Piezas principales|主要配件|Peças principais|Pièces principales
Chi tiết khác|Other details|Otros detalles|其他细节|Outros detalhes|Autres détails
Zin · {n} lựa chọn|Stock · {n} options|De serie · {n} opciones|原厂 · {n} 个选项|Original · {n} opções|Origine · {n} choix
Trả {x} về zin|Put {x} back to stock|Volver {x} a serie|将{x}恢复原厂|Voltar {x} ao original|Remettre {x} d'origine
Giữ zin|Keep stock|Dejar de serie|保持原厂|Manter original|Garder d'origine
zin|stock|serie|原厂|original|origine
Lọc {n} lựa chọn|Filter {n} options|Filtrar {n} opciones|筛选 {n} 个选项|Filtrar {n} opções|Filtrer {n} choix
Lọc lựa chọn|Filter options|Filtrar opciones|筛选选项|Filtrar opções|Filtrer les choix
Mẫu|Type|Tipo|款式|Tipo|Type
Chọn xe để xem các món độ.|Pick a car to see its parts.|Elige un auto para ver sus piezas.|选择车辆以查看配件。|Escolha um carro para ver as peças.|Choisissez une voiture pour voir ses pièces.
đổi {n}|{n} changed|{n} cambiadas|已改 {n}|{n} alteradas|{n} modifiées
Chưa đổi món nào.|Nothing changed yet.|Aún no hay cambios.|尚未改动。|Nada alterado ainda.|Rien de modifié.
Không có món nào khớp.|No matching parts.|Ninguna pieza coincide.|没有匹配的配件。|Nenhuma peça encontrada.|Aucune pièce trouvée.
Xe này không có món nào trong nhóm này.|This car has no parts in this group.|Este auto no tiene piezas en este grupo.|此车在该分类下没有配件。|Este carro não tem peças neste grupo.|Cette voiture n'a pas de pièces dans ce groupe.
Tên trong game|Game name|Nombre en el juego|游戏内名称|Nome no jogo|Nom dans le jeu
Mã hash|Hash|Hash|哈希值|Hash|Hash
Nguồn|Source|Origen|来源|Origem|Source
Số phụ tùng|Parts|Piezas|配件数|Peças|Pièces
Bản có sẵn|Presets|Preajustes|预设|Predefinições|Préréglages
chỉ xem|view only|solo ver|仅查看|só ver|vue seule
Không có xe nào khớp. Thử bỏ bớt bộ lọc.|No matching cars. Try removing a filter.|Ningún auto coincide. Quita algún filtro.|没有匹配的车辆，请减少筛选条件。|Nenhum carro encontrado. Tire algum filtro.|Aucune voiture trouvée. Retirez un filtre.
Đang tải...|Loading...|Cargando...|加载中…|Carregando...|Chargement...
Xe này chỉ xem được, chưa tạo được mã.|View only: no code can be made for this car yet.|Solo para ver: aún no se puede crear código.|仅可查看，暂时无法生成代码。|Só para ver: ainda não dá para criar código.|Vue seule : pas encore de code possible.
Chưa thấy save nào từng có xe này. Nhớ sao lưu save trước khi thử.|No save has been seen with this car. Back up your save before trying.|No se ha visto ninguna partida con este auto. Haz una copia antes de probar.|尚未见过包含此车的存档，请先备份存档。|Nenhum save visto com este carro. Faça backup antes de testar.|Aucune sauvegarde vue avec cette voiture. Faites une copie avant d'essayer.
Xe này có thêm bản GTA+. Ở đây chỉ dùng bản thường.|There is also a GTA+ version. Only the normal one is used here.|También hay una versión GTA+. Aquí se usa solo la normal.|此车另有 GTA+ 版本，这里只用普通版。|Também há uma versão GTA+. Aqui só a normal é usada.|Il existe aussi une version GTA+. Seule la version normale sert ici.
Máy bay, tàu: chưa thấy save nào để loại này trong garage. Nhớ sao lưu save.|Aircraft or boat: never seen in a garage in any save. Back up your save.|Avión o barco: nunca visto en un garaje. Haz una copia de tu partida.|飞机或船只：未见过存档将其放入车库，请备份存档。|Avião ou barco: nunca visto em garagem. Faça backup do save.|Avion ou bateau : jamais vu dans un garage. Faites une copie de la sauvegarde.
Chưa thấy save nào để loại xe này trong garage. Nhớ sao lưu save trước khi thử.|No save has been seen with this kind of vehicle in a garage. Back up your save before trying.|No se ha visto ninguna partida con este tipo de vehículo en un garaje. Haz una copia antes de probar.|尚未见过有存档把这类车放进车库。尝试前请先备份存档。|Nenhum save visto com este tipo de veículo na garagem. Faça backup antes de testar.|Aucune sauvegarde vue avec ce type de véhicule au garage. Faites une copie avant d'essayer.
Game xếp xe này vào loại xe công vụ. Nhớ sao lưu save trước khi thử.|The game counts this as a service vehicle. Back up your save before trying.|El juego lo cuenta como vehículo de servicio. Haz una copia antes de probar.|游戏将此车归为公务车辆。尝试前请先备份存档。|O jogo trata este como veículo de serviço. Faça backup antes de testar.|Le jeu le classe comme véhicule de service. Faites une copie avant d'essayer.
Xe này có thêm bản Ultimate Edition. Ở đây chỉ dùng bản thường.|There is also an Ultimate Edition version of this car. Only the normal one is used here.|También hay una versión Ultimate Edition. Aquí solo se usa la normal.|此车另有 Ultimate Edition 版本。这里只使用普通版。|Há também uma versão Ultimate Edition. Aqui só se usa a normal.|Il existe aussi une version Ultimate Edition. Ici, seule la normale est utilisée.
Xe này thuộc nội dung trả phí: {x}.|This car is paid content: {x}.|Este auto es contenido de pago: {x}.|此车属于付费内容：{x}。|Este carro é conteúdo pago: {x}.|Cette voiture est un contenu payant : {x}.
Chưa rõ xe này có xuất hiện trong game không. Nhớ sao lưu save trước khi thử.|It isn't known whether this vehicle appears in the game. Back up your save before trying.|No se sabe si este vehículo aparece en el juego. Haz una copia antes de probar.|尚不清楚此车是否出现在游戏中。尝试前请先备份存档。|Não se sabe se este veículo aparece no jogo. Faça backup antes de testar.|On ne sait pas si ce véhicule apparaît dans le jeu. Faites une copie avant d'essayer.
Xe này có lưu ý riêng: {x}|Note for this car: {x}|Nota sobre este auto: {x}|此车备注：{x}|Nota sobre este carro: {x}|Note sur cette voiture : {x}
Ngẫu nhiên|Random|Al azar|随机|Aleatório|Au hasard
hợp xe|suits it|le va bien|适合|combina|lui va bien
lạ|odd|raro|少见|estranho|insolite
Tự chọn một phong cách hợp với xe này.|Picks a style that suits this car.|Elige un estilo que le vaya a este auto.|自动选择适合此车的风格。|Escolhe um estilo que combine com este carro.|Choisit un style qui va à cette voiture.
Không pha|No mix|Sin mezcla|不混合|Sem mistura|Sans mélange
Tự chọn|Automatic|Automático|自动|Automático|Automatique
Tự chọn theo phong cách|To suit the style|Según el estilo|随风格自动|Conforme o estilo|Selon le style
Ngẫu nhiên, hợp từng xe|Random, to suit each car|Al azar, según cada auto|随机，适合每辆车|Aleatório, conforme o carro|Au hasard, selon la voiture
Mọi loại, hợp phong cách|Any type that suits the style|Cualquier tipo que le vaya|任意适合该风格的车|Qualquer tipo que combine|Tout type qui va au style
Xe đang chọn: {x}|This car: {x}|Este auto: {x}|当前车辆：{x}|Este carro: {x}|Cette voiture : {x}
Không độ được xe này.|Couldn't tune this car.|No se pudo modificar este auto.|无法改装此车。|Não foi possível modificar este carro.|Impossible de modifier cette voiture.
Mất kết nối. Cửa sổ SAVECAR_builder còn mở không?|No connection. Is the SAVECAR_builder window still open?|Sin conexión. ¿Sigue abierta la ventana de SAVECAR_builder?|连接中断。SAVECAR_builder 窗口还开着吗？|Sem conexão. A janela do SAVECAR_builder ainda está aberta?|Connexion perdue. La fenêtre SAVECAR_builder est-elle ouverte ?
{n} món đã đổi|{n} parts changed|{n} piezas cambiadas|已改 {n} 个配件|{n} peças alteradas|{n} pièces modifiées
Bản có sẵn: {x}|From the game: {x}|Del juego: {x}|游戏自带：{x}|Do jogo: {x}|Du jeu : {x}
Phong cách này hiếm thấy trên loại xe này ngoài đời, nên có thể trông lạ.|This style is rare on this kind of car in real life, so it may look odd.|Este estilo es raro en este tipo de auto, puede verse extraño.|现实中这类车很少用此风格，可能显得奇怪。|Este estilo é raro neste tipo de carro, pode ficar estranho.|Ce style est rare sur ce type de voiture, le résultat peut surprendre.
Xe này từng làm crash game khi gọi giao xe. Nhớ sao lưu save.|This car has crashed the game when called for delivery. Back up your save.|Este auto ha cerrado el juego al pedir su entrega. Haz una copia.|呼叫送车时此车曾导致游戏崩溃，请备份存档。|Este carro já travou o jogo ao pedir entrega. Faça backup.|Cette voiture a déjà fait planter le jeu à la livraison. Faites une copie.
Có dùng món nâng cao. Nên thử một xe trước trên máy chơi.|Uses advanced parts. Try one car on your console first.|Usa piezas avanzadas. Prueba primero un auto en tu consola.|使用了高级配件，请先在主机上试一辆。|Usa peças avançadas. Teste um carro no console primeiro.|Utilise des pièces avancées. Essayez d'abord une voiture sur console.
Biển số chỉ gồm A–Z, 0–9 và dấu cách, tối đa 8 ký tự.|Plates use A–Z, 0–9 and spaces, up to 8 characters.|La placa usa A–Z, 0–9 y espacios, hasta 8 caracteres.|车牌仅限 A–Z、0–9 和空格，最多 8 个字符。|A placa usa A–Z, 0–9 e espaços, até 8 caracteres.|La plaque accepte A–Z, 0–9 et espaces, 8 caractères maximum.
Đang tạo...|Making it...|Creando...|生成中…|Criando...|Création...
Đã copy|Copied|Copiado|已复制|Copiado|Copié
Không lưu được vào máy|Could not save to this PC|No se pudo guardar en este PC|无法保存到本机|Não foi possível salvar neste PC|Impossible d'enregistrer sur ce PC
Không đọc được file lưu.|The saved builds file can't be read.|No se puede leer el archivo de guardados.|无法读取保存文件。|Não dá para ler o arquivo de salvos.|Le fichier des sauvegardes est illisible.
Nhập file JSON|Import JSON|Importar JSON|导入 JSON|Importar JSON|Importer un JSON
File này không phải bản lưu của SAVECAR_builder.|This file isn't a SAVECAR_builder export.|Este archivo no es de SAVECAR_builder.|此文件不是 SAVECAR_builder 的导出文件。|Este arquivo não é do SAVECAR_builder.|Ce fichier ne vient pas de SAVECAR_builder.
Đã thêm {n} bản|{n} builds added|{n} añadidos|已添加 {n} 个|{n} adicionados|{n} ajoutés
{n} bản|{n} builds|{n} versiones|{n} 个|{n} versões|{n} versions
Mở|Open|Abrir|打开|Abrir|Ouvrir
Mở {x}|Open {x}|Abrir {x}|打开 {x}|Abrir {x}|Ouvrir {x}
Xóa|Delete|Borrar|删除|Excluir|Supprimer
Xóa thật?|Really delete?|¿Borrar?|确认删除？|Excluir mesmo?|Confirmer ?
Chưa lưu bản nào. Tạo mã xong, bấm Lưu để giữ lại ở đây.|Nothing saved yet. Make a code, then press Save to keep it here.|Nada guardado. Crea un código y pulsa Guardar.|尚无保存。生成代码后点“保存”即可保留。|Nada salvo. Crie um código e clique em Salvar.|Rien d'enregistré. Créez un code puis cliquez sur Enregistrer.
Đang tạo {n} xe...|Making {n} cars...|Creando {n} autos...|正在生成 {n} 辆车…|Criando {n} carros...|Création de {n} voitures...
Xong {a}/{b} xe · seed {s}|Done {a}/{b} cars · seed {s}|Listo {a}/{b} autos · semilla {s}|完成 {a}/{b} 辆 · 种子 {s}|Pronto {a}/{b} carros · semente {s}|Terminé {a}/{b} voitures · graine {s}
Đang có {n} file 3D.|{n} 3D files found.|{n} archivos 3D.|共有 {n} 个 3D 文件。|{n} arquivos 3D.|{n} fichiers 3D.
Tự tìm|Found automatically|Encontrado solo|自动找到|Achado sozinho|Trouvé automatiquement
{n} file 3D|{n} 3D files|{n} archivos 3D|{n} 个 3D 文件|{n} arquivos 3D|{n} fichiers 3D
Lỗi: {x}|Error: {x}|Error: {x}|错误：{x}|Erro: {x}|Erreur : {x}
Gỡ|Remove|Quitar|移除|Remover|Retirer
Đã thêm.|Added.|Añadido.|已添加。|Adicionado.|Ajouté.
Chọn trong cửa sổ vừa mở...|Choose in the window that opened...|Elige en la ventana que se abrió...|请在弹出的窗口中选择…|Escolha na janela que abriu...|Choisissez dans la fenêtre ouverte...
Chưa chọn gì.|Nothing chosen.|No elegiste nada.|未选择。|Nada escolhido.|Rien de choisi.
Đang quét...|Scanning...|Buscando...|扫描中…|Procurando...|Analyse...
Đang đọc file...|Reading files...|Leyendo archivos...|读取文件中…|Lendo arquivos...|Lecture des fichiers...
Đang gỡ...|Removing...|Quitando...|移除中…|Removendo...|Retrait...
Đã gỡ.|Removed.|Quitado.|已移除。|Removido.|Retiré.
{n} món|{n} parts|{n} piezas|{n} 个配件|{n} peças|{n} pièces
hợp {n} xe|fits {n} cars|sirve en {n} autos|适合 {n} 辆车|serve em {n} carros|va sur {n} voitures
Lắp|Fit|Montar|安装|Instalar|Monter
Không có cản nào khớp.|No matching bumpers.|Ningún parachoques coincide.|没有匹配的保险杠。|Nenhum para-choque encontrado.|Aucun pare-chocs trouvé.
Xe này không lắp được món đó|That part doesn't fit this car|Esa pieza no va en este auto|该配件不适合此车|Essa peça não serve neste carro|Cette pièce ne va pas sur cette voiture
Đã lắp {x}|Fitted {x}|Montado: {x}|已安装 {x}|Instalado: {x}|Monté : {x}
Không tải được dữ liệu|Couldn't load the data|No se cargaron los datos|无法加载数据|Não foi possível carregar os dados|Impossible de charger les données
Nhập mã|Import code|Importar código|导入代码|Importar código|Importer un code
Nhập mã xe|Import a car code|Importar código de auto|导入车辆代码|Importar código de carro|Importer un code de voiture
Dán mã SGV hoặc SGT (mã studio). Dán nhiều mã hay cả tin nhắn cũng được.|Paste an SGV or SGT code. Several codes or a whole message work too.|Pega un código SGV o SGT. También varios o un mensaje entero.|粘贴 SGV 或 SGT 代码，也可粘贴多个代码或整条消息。|Cole um código SGV ou SGT. Vários ou uma mensagem inteira também servem.|Collez un code SGV ou SGT. Plusieurs codes ou un message entier conviennent aussi.
Đọc mã|Read code|Leer código|读取代码|Ler código|Lire le code
Đọc được {a}/{b} mã.|{a}/{b} codes read.|{a}/{b} códigos leídos.|已读取 {a}/{b} 个代码。|{a}/{b} códigos lidos.|{a}/{b} codes lus.
Nhập từ mã|From a code|De un código|来自代码|De um código|Depuis un code
Đây không phải mã xe SGV hoặc SGT.|This isn't an SGV or SGT car code.|No es un código de auto SGV o SGT.|这不是 SGV 或 SGT 车辆代码。|Não é um código de carro SGV ou SGT.|Ce n'est pas un code de voiture SGV ou SGT.
Copy mã studio|Copy studio code|Copiar código de estudio|复制工作室代码|Copiar código do estúdio|Copier le code studio
Save Garage chưa có bản gốc của xe này nên không đọc được mã studio.|Save Garage has no stock build of this car, so the studio code can't be read.|Save Garage no tiene la versión de serie de este auto, así que no se puede leer el código de estudio.|Save Garage 没有该车的原厂配置，无法读取工作室代码。|O Save Garage não tem a versão de fábrica deste carro, então o código do estúdio não pode ser lido.|Save Garage n'a pas la version d'origine de cette voiture, le code studio ne peut donc pas être lu.
Xe đang zin nên không có gì để đưa vào mã studio.|The car is stock, so there is nothing to put in a studio code.|El auto está de serie: no hay nada que poner en un código de estudio.|该车为原厂状态，没有可写入工作室代码的内容。|O carro está de fábrica: não há nada para o código do estúdio.|La voiture est d'origine : rien à mettre dans un code studio.
Đây là mã trang phục, không phải mã xe.|This is an outfit code, not a car code.|Es un código de ropa, no de auto.|这是服装代码，不是车辆代码。|É um código de roupa, não de carro.|C'est un code de tenue, pas de voiture.
Mã bị thiếu hoặc sai ký tự. Hãy copy lại cả mã.|The code is cut off or has a wrong character. Copy the whole code again.|El código está cortado o tiene un error. Cópialo entero otra vez.|代码不完整或有错误字符，请重新完整复制。|O código está cortado ou com erro. Copie tudo de novo.|Le code est coupé ou erroné. Copiez-le de nouveau en entier.
Mã này cần Save Garage bản mới hơn.|This code needs a newer Save Garage.|Este código necesita un Save Garage más nuevo.|此代码需要更新版本的 Save Garage。|Este código precisa de um Save Garage mais novo.|Ce code demande un Save Garage plus récent.
Mã này tạo từ một bản Save Garage khác nên không đọc được.|This code was made by a different Save Garage version and can't be read.|Este código es de otra versión de Save Garage y no se puede leer.|此代码由其他版本的 Save Garage 生成，无法读取。|Este código é de outra versão do Save Garage e não pode ser lido.|Ce code vient d'une autre version de Save Garage et est illisible.
Save Garage trên máy này chưa biết xe đó.|This Save Garage doesn't know that car.|Este Save Garage no conoce ese auto.|此 Save Garage 不认识该车辆。|Este Save Garage não conhece esse carro.|Ce Save Garage ne connaît pas cette voiture.
Mã quá dài.|The code is too long.|El código es demasiado largo.|代码过长。|O código é longo demais.|Le code est trop long.
Kiểu bám bẩn|Dirt pattern|Patrón de suciedad|污垢样式|Padrão de sujeira|Motif de saleté
Độ cũ thân xe|Body wear|Desgaste de carrocería|车身磨损|Desgaste da carroceria|Usure de la carrosserie
Độ cũ vỏ xe|Bodywork wear|Desgaste de chapa|外壳磨损|Desgaste da lataria|Usure de la tôle
Độ cũ máy|Engine wear|Desgaste del motor|引擎磨损|Desgaste do motor|Usure du moteur
Độ cũ ống xả|Exhaust wear|Desgaste del escape|排气磨损|Desgaste do escape|Usure de l'échappement
Độ cũ nội thất|Interior wear|Desgaste interior|内饰磨损|Desgaste interno|Usure de l'intérieur
Độ mòn lốp|Tire wear|Desgaste de llantas|轮胎磨损|Desgaste dos pneus|Usure des pneus
Độ cũ mâm|Wheel wear|Desgaste de rines|轮毂磨损|Desgaste das rodas|Usure des jantes
Độ cũ thùng xe|Truck bed wear|Desgaste de la caja|货箱磨损|Desgaste da caçamba|Usure de la benne
Hàng trên xe|Cargo|Carga|货物|Carga|Cargaison
Bóng đèn trước|Headlight bulbs|Focos delanteros|前灯灯泡|Lâmpadas dos faróis|Ampoules de phares
Màu kính xi nhan trước|Front indicator tint|Tinte intermitente delantero|前转向灯色|Tom da seta dianteira|Teinte clignotant avant
Màu kính xi nhan sau|Rear indicator tint|Tinte intermitente trasero|后转向灯色|Tom da seta traseira|Teinte clignotant arrière
Màu nóc|Roof colour|Color del techo|车顶颜色|Cor do teto|Couleur du toit
Màu sơn chính|Primary paint colour|Color principal|主漆颜色|Cor principal|Couleur principale
Màu sơn phụ|Secondary paint colour|Color secundario|副漆颜色|Cor secundária|Couleur secondaire
Bề mặt sơn|Paint finish|Acabado de pintura|漆面效果|Acabamento da pintura|Finition de peinture
Sơn thân xe|Body paint|Pintura de carrocería|车身漆|Pintura da carroceria|Peinture de carrosserie
Màu sơn thứ ba|Tertiary paint colour|Color terciario|第三漆颜色|Cor terciária|Troisième couleur
Ánh sơn chính|Primary paint highlight|Reflejo principal|主漆高光|Reflexo principal|Reflet principal
Ánh sơn phụ|Secondary paint highlight|Reflejo secundario|副漆高光|Reflexo secundário|Reflet secondaire
Ánh sơn thứ ba|Tertiary paint highlight|Reflejo terciario|第三漆高光|Reflexo terciário|Troisième reflet
Vật liệu vỏ xe|Body shell finish|Acabado de la carrocería|车壳材质|Acabamento da carroceria|Finition de la coque
Hình in trên thùng xe|Truck prints|Gráficos del camión|货车图案|Estampas do caminhão|Motifs du camion
Ký hiệu trên tàu|Watercraft markings|Marcas del barco|船身标识|Marcas do barco|Marquages du bateau
Tem rơ moóc|Trailer stickers|Pegatinas del remolque|拖车贴纸|Adesivos do reboque|Autocollants de remorque
Đổi máy|Engine swap|Cambio de motor|更换引擎|Troca de motor|Échange de moteur
Độ cũ và bẩn|Wear and dirt|Desgaste y suciedad|磨损与污垢|Desgaste e sujeira|Usure et saleté
Kính|Glass|Cristales|车窗|Vidros|Vitres
Ảnh: {x}|Picture: {x}|Imagen: {x}|图片：{x}|Imagem: {x}|Image : {x}
Loại mâm|Kind of rim|Tipo de rin|轮毂类型|Tipo de roda|Type de jante
Tất cả|All|Todos|全部|Todas|Toutes
Đường phố|Street|Calle|街道|Rua|Rue
Đua|Race|Carreras|赛车|Corrida|Course
Cao cấp|High end|Alta gama|高端|Alto padrão|Haut de gamme
Cơ bắp|Muscle|Muscle|肌肉车|Muscle|Muscle
Địa hình|Off-road|Todoterreno|越野|Off-road|Tout-terrain
Mâm sắt|Steel|Acero|钢圈|Aço|Acier
Theo xe đời 2010|Factory 2010s|De serie, 2010|2010年代原厂|De fábrica, 2010|D'origine, années 2010
Theo xe SUV|Factory SUV|De serie, SUV|SUV 原厂|De fábrica, SUV|D'origine, SUV
Cổ, đời 70 đến 00|Classic, 70s to 00s|Clásicos, 70 a 00|经典 70–00年代|Clássicas, 70 a 00|Classiques, 70 à 00
Mô tô thể thao|Sports bike|Moto deportiva|运动摩托|Moto esportiva|Moto sportive
Mô tô phố|Street bike|Moto de calle|街道摩托|Moto de rua|Moto routière
Mô tô độ|Custom bike|Moto personalizada|改装摩托|Moto customizada|Moto custom
Mô tô địa hình|Off-road bike|Moto todoterreno|越野摩托|Moto off-road|Moto tout-terrain
Mô tô cổ|Classic bike|Moto clásica|经典摩托|Moto clássica|Moto classique
Xe tay ga|Scooter|Scooter|踏板车|Scooter|Scooter
Xe 4 bánh địa hình|Quad|Cuatrimoto|四轮摩托|Quadriciclo|Quad
Công nghiệp|Industrial|Industrial|工业|Industrial|Industriel
Xe công vụ|Police and service|Policía y servicio|警用与公务|Polícia e serviço|Police et service
Loại khác|Other|Otros|其他|Outras|Autres
Cấu hình|Configuration|Configuración|配置|Configuração|Configuration
Các bản xe dựng sẵn trong game. Chọn một bản làm nền rồi sửa tiếp món nào tùy thích.|Ready-made versions from the game. Pick one to start from, then change any part.|Versiones ya hechas del juego. Elige una como base y cambia lo que quieras.|游戏自带的成品车。选一个作为基础，再修改任意配件。|Versões prontas do jogo. Escolha uma como base e mude o que quiser.|Versions toutes faites du jeu. Choisissez-en une comme base, puis changez ce que vous voulez.
Xe đặc biệt|Special car|Auto especial|特别车辆|Carro especial|Voiture spéciale
Cấu hình của game|Game configuration|Configuración del juego|游戏配置|Configuração do jogo|Configuration du jeu
Xe trong nhiệm vụ|Mission car|Auto de misión|任务车辆|Carro de missão|Voiture de mission
Xe đặc biệt, chỉ gọi tới|Special, called in only|Especial, solo por llamada|特别车辆，仅可呼叫|Especial, só por chamada|Spéciale, sur appel seulement
Cấu hình: {x}|Configuration: {x}|Configuración: {x}|配置：{x}|Configuração: {x}|Configuration : {x}
Chọn cấu hình ({n})|Choose a configuration ({n})|Elegir configuración ({n})|选择配置（{n}）|Escolher configuração ({n})|Choisir une configuration ({n})
Bản thường|Standard|Normal|标准版|Normal|Standard
Có {n} món tool không gọi được tên. Chúng vẫn được giữ nguyên khi sửa món khác.|{n} parts have no name here. They stay on the car when you change others.|{n} piezas no tienen nombre aquí. Se conservan al cambiar otras.|有 {n} 个配件无法显示名称，修改其他配件时会保留。|{n} peças não têm nome aqui. Elas ficam ao mudar outras.|{n} pièces n'ont pas de nom ici. Elles restent quand vous en changez d'autres.
Không đọc được cấu hình gốc. Hãy chọn lại.|The starting configuration can't be read. Choose it again.|No se puede leer la configuración base. Elígela otra vez.|无法读取基础配置，请重新选择。|Não dá para ler a configuração base. Escolha de novo.|La configuration de départ est illisible. Choisissez-la de nouveau.
Mượn đồ|Borrow|Prestar|借用|Emprestar|Emprunter
Mượn đồ xe khác|Borrow from other cars|Piezas de otros autos|借用其他车配件|Peças de outros carros|Pièces d'autres voitures
Không mượn|Don't borrow|No usar|不借用|Não usar|Ne pas emprunter
Ít: tối đa 4 món|A few: up to 4|Pocas: hasta 4|少量：最多 4 个|Poucas: até 4|Peu : jusqu'à 4
Nhiều: tối đa 8 món|More: up to 8|Más: hasta 8|较多：最多 8 个|Mais: até 8|Plus : jusqu'à 8
mượn từ {x}|from {x}|de {x}|来自 {x}|de {x}|de {x}
Mượn từ xe khác|Borrow from another car|Usar de otro auto|从其他车借用|Pegar de outro carro|Emprunter à une autre voiture
← Đồ của xe này|← This car's parts|← Piezas de este auto|← 本车配件|← Peças deste carro|← Pièces de cette voiture
← Xe khác|← Other cars|← Otros autos|← 其他车辆|← Outros carros|← Autres voitures
Tìm xe cho mượn|Find a car to borrow from|Buscar auto de origen|查找来源车辆|Buscar carro de origem|Chercher une voiture source
Xe cùng dáng|Similar cars|Autos parecidos|相似车型|Carros parecidos|Voitures semblables
Dáng khác, dễ bị lệch|Different shape, may sit wrong|Otra forma, puede quedar mal|外形不同，可能错位|Outra forma, pode ficar torto|Autre forme, risque de décalage
Có thể không hiện trong game|May not show in the game|Puede no verse en el juego|游戏中可能不显示|Pode não aparecer no jogo|Peut ne pas s'afficher en jeu
lệch {n} m|{n} m off|a {n} m|偏 {n} 米|{n} m fora|décalé de {n} m
sai hướng|turned wrong|mal girada|方向错误|virada errada|mal orientée
{x} mượn từ {c} nằm văng ra ngoài xe. Vào game nhiều khả năng cũng vậy.|{x} from the {c} hangs clear of the car. It will most likely do so in the game too.|{x} del {c} queda fuera del auto. En el juego seguramente también.|来自 {c} 的 {x} 悬在车外，游戏中很可能也一样。|{x} do {c} fica fora do carro. No jogo provavelmente também.|{x} de la {c} flotte à côté de la voiture. Ce sera sans doute pareil en jeu.
Bỏ món này|Remove this part|Quitar esta pieza|移除此配件|Remover esta peça|Retirer cette pièce
dễ lệch|may sit wrong|puede quedar mal|可能错位|pode ficar torto|décalage possible
có thể không hiện|may not show|puede no verse|可能不显示|pode não aparecer|peut ne pas s'afficher
Không có xe nào cho mượn món này.|No car has this part to lend.|Ningún auto tiene esta pieza.|没有可借用的配件。|Nenhum carro tem esta peça.|Aucune voiture ne propose cette pièce.
Giữ|Keep|Fijar|保留|Manter|Garder
Giữ món này khi độ lại theo phong cách|Keep this part when tuning by style again|Mantener esta pieza al modificar de nuevo|再次按风格改装时保留此配件|Manter esta peça ao modificar de novo|Garder cette pièce au prochain style
Ghim lên đầu danh sách|Pin to the top of the list|Fijar arriba en la lista|置顶|Fixar no topo da lista|Épingler en haut de la liste
Xem luôn trên xe khi trỏ vào|Also show it on the car|Mostrar también en el auto|悬停时也在车上显示|Mostrar também no carro|Montrer aussi sur la voiture
Chưa có file 3D của món này.|No 3D file for this part.|Sin archivo 3D de esta pieza.|此配件没有 3D 文件。|Sem arquivo 3D desta peça.|Pas de fichier 3D pour cette pièce.
Bấm để copy mã hash của món này|Click to copy this part's hash|Clic para copiar el hash de esta pieza|点击复制此配件的哈希值|Clique para copiar o hash desta peça|Cliquez pour copier le hash de cette pièce
Món này không có hình riêng.|This part has no shape of its own.|Esta pieza no tiene forma propia.|此配件没有单独的外形。|Esta peça não tem forma própria.|Cette pièce n'a pas de forme propre.
Có món mượn từ xe khác. Save Garage chưa thử loại này trên PS5: thử một xe và sao lưu save.|Has parts from other cars. Save Garage hasn't tested these on a PS5: try one car and back up your save.|Tiene piezas de otros autos. Save Garage no las ha probado en PS5: prueba un auto y haz una copia.|含有其他车的配件。Save Garage 尚未在 PS5 上测试：请先试一辆并备份存档。|Tem peças de outros carros. O Save Garage não as testou no PS5: teste um carro e faça backup.|Contient des pièces d'autres voitures. Save Garage ne les a pas testées sur PS5 : essayez une voiture et faites une copie.
Xe này không gắn được món mượn đó.|This car can't take that borrowed part.|Este auto no acepta esa pieza.|此车无法安装该借用配件。|Este carro não aceita essa peça.|Cette voiture ne peut pas recevoir cette pièce.
Mở lại SAVECAR_builder.bat rồi tải lại trang.|Start SAVECAR_builder.bat again, then reload the page.|Abre de nuevo SAVECAR_builder.bat y recarga la página.|请重新运行 SAVECAR_builder.bat，然后刷新页面。|Abra o SAVECAR_builder.bat de novo e recarregue a página.|Relancez SAVECAR_builder.bat puis rechargez la page.
Save Garage chưa có bản build gốc của xe này nên không tạo code được. Hãy chỉnh tay trong Mod shop với chiếc xe có trong garage.|Save Garage has no base build for this car, so no code can be made. Edit one you own in its Mod shop instead.|Save Garage no tiene una versión base de este auto, así que no hay código. Edita uno que tengas en su Mod shop.|Save Garage 没有此车的基础数据，无法生成代码。请在其 Mod shop 中修改你已有的车。|O Save Garage não tem uma base deste carro, então não há código. Edite um que você tenha no Mod shop.|Save Garage n'a pas de base pour cette voiture : pas de code possible. Modifiez-en une que vous possédez dans son Mod shop.
Có một món không thuộc slot đó của xe này.|One part doesn't belong in that slot on this car.|Una pieza no va en ese espacio de este auto.|有配件不属于此车的该槽位。|Uma peça não pertence a esse espaço neste carro.|Une pièce ne va pas à cet emplacement.
Có một món xe này không nhận.|This car doesn't accept one of the parts.|Este auto no acepta una de las piezas.|此车不接受其中一个配件。|Este carro não aceita uma das peças.|Cette voiture refuse une des pièces.
Save Garage từ chối thay đổi (thường do biển số sai hoặc món không hợp lệ).|Save Garage refused the change (usually a wrong plate or part).|Save Garage rechazó el cambio (suele ser la placa o una pieza).|Save Garage 拒绝了更改（通常是车牌或配件无效）。|O Save Garage recusou a mudança (em geral placa ou peça inválida).|Save Garage a refusé la modification (souvent plaque ou pièce invalide).
Một số món không được áp dụng.|Some parts were not applied.|Algunas piezas no se aplicaron.|部分配件未生效。|Algumas peças não foram aplicadas.|Certaines pièces n'ont pas été appliquées.
Một số chi tiết nâng cao không được áp dụng.|Some advanced parts were not applied.|Algunas piezas avanzadas no se aplicaron.|部分高级配件未生效。|Algumas peças avançadas não foram aplicadas.|Certaines pièces avancées n'ont pas été appliquées.
Dữ liệu chi tiết không hợp lệ.|Invalid part data.|Datos de pieza no válidos.|配件数据无效。|Dados de peça inválidos.|Données de pièce invalides.
Quá thời gian chờ.|It took too long.|Tardó demasiado.|等待超时。|Demorou demais.|Délai dépassé.
Không tạo được code.|Couldn't make the code.|No se pudo crear el código.|无法生成代码。|Não foi possível criar o código.|Impossible de créer le code.
Không có xe hợp lệ để tạo hàng loạt.|No car fits these choices.|Ningún auto cumple estas opciones.|没有符合条件的车辆。|Nenhum carro atende a essas opções.|Aucune voiture ne correspond.
Không tìm thấy file/thư mục|File or folder not found|Archivo o carpeta no encontrados|找不到文件或文件夹|Arquivo ou pasta não encontrados|Fichier ou dossier introuvable
Bấm để xem danh sách|Click to see the list|Clic para ver la lista|点击查看列表|Clique para ver a lista|Cliquez pour voir la liste
Đang kiểm tra 3D cho {x}...|Checking 3D for {x}...|Comprobando 3D de {x}...|正在检查 {x} 的 3D…|Verificando 3D de {x}...|Vérification 3D de {x}...
Không tải được dữ liệu 3D.|Couldn't load 3D data.|No se cargaron los datos 3D.|无法加载 3D 数据。|Não foi possível carregar o 3D.|Impossible de charger la 3D.
Không tải được metadata 3D.|Couldn't load 3D data.|No se cargaron los datos 3D.|无法加载 3D 数据。|Não foi possível carregar o 3D.|Impossible de charger la 3D.
Chưa có file 3D cho {x}|No 3D file for {x}|Sin archivo 3D para {x}|{x} 没有 3D 文件|Sem arquivo 3D para {x}|Pas de fichier 3D pour {x}
Cần Save Garage 1.59.0 trở lên để xem 3D đúng|Save Garage 1.59.0 or later is needed for correct 3D|Se necesita Save Garage 1.59.0 o posterior|需要 Save Garage 1.59.0 或更高版本|É preciso Save Garage 1.59.0 ou mais novo|Save Garage 1.59.0 ou plus récent requis
Lỗi đọc 3D {x}|3D error {x}|Error 3D {x}|3D 错误 {x}|Erro 3D {x}|Erreur 3D {x}
Đang tải {x}...|Loading {x}...|Cargando {x}...|正在加载 {x}…|Carregando {x}...|Chargement de {x}...
Đang gắn {n} chi tiết 3D...|Fitting {n} 3D parts...|Montando {n} piezas 3D...|正在安装 {n} 个 3D 部件…|Montando {n} peças 3D...|Montage de {n} pièces 3D...
Trình duyệt hết bộ nhớ đồ họa. Hãy tải lại trang.|The browser ran out of graphics memory. Reload the page.|El navegador se quedó sin memoria gráfica. Recarga la página.|浏览器显存不足，请刷新页面。|O navegador ficou sem memória gráfica. Recarregue a página.|Mémoire graphique épuisée. Rechargez la page.
Không mở được 3D. Hãy bật WebGL (tăng tốc phần cứng) trong trình duyệt.|3D could not start. Turn on WebGL (hardware acceleration) in the browser.|No se pudo iniciar el 3D. Activa WebGL (aceleración por hardware) en el navegador.|无法启动 3D。请在浏览器中开启 WebGL（硬件加速）。|Não foi possível iniciar o 3D. Ative o WebGL (aceleração de hardware) no navegador.|Impossible de démarrer la 3D. Activez WebGL (accélération matérielle) dans le navigateur.
Không mở được 3D|3D could not start|No se pudo iniciar el 3D|无法启动 3D|Não foi possível iniciar o 3D|Impossible de démarrer la 3D
File bản đã lưu bị hỏng, đã cất riêng: {x}|The saved builds file was damaged and put aside: {x}|El archivo de autos guardados estaba dañado y se apartó: {x}|已保存方案的文件已损坏，已另行保留：{x}|O arquivo de carros salvos estava danificado e foi separado: {x}|Le fichier des voitures enregistrées était abîmé, il a été mis de côté : {x}
Không tồn tại: {x}|Not found: {x}|No existe: {x}|不存在：{x}|Não existe: {x}|Introuvable : {x}
Chỉ hỗ trợ file .zip hoặc thư mục: {x}|Only .zip files and folders work: {x}|Solo archivos .zip o carpetas: {x}|仅支持 .zip 文件或文件夹：{x}|Só arquivos .zip ou pastas: {x}|Seulement un fichier .zip ou un dossier : {x}
{n} phụ tùng 3D|{n} 3D parts|{n} piezas 3D|{n} 个 3D 部件|{n} peças 3D|{n} pièces 3D
Thiếu {n} chi tiết 3D|{n} 3D parts missing|Faltan {n} piezas 3D|缺少 {n} 个 3D 部件|Faltam {n} peças 3D|{n} pièces 3D manquantes
{n} món chưa xem được 3D|{n} parts without 3D|{n} piezas sin 3D|{n} 个配件无 3D|{n} peças sem 3D|{n} pièces sans 3D
Thiếu file: {x}|Missing file: {x}|Falta: {x}|缺少文件：{x}|Falta: {x}|Fichier manquant : {x}
Chưa có hình 3D: {x}|No 3D: {x}|Sin 3D: {x}|无 3D：{x}|Sem 3D: {x}|Pas de 3D : {x}
Hạ gầm vừa phải, mâm thể thao sát mép vè, sơn gọn, ít carbon.|Mild drop, sporty rims flush with the arches, clean paint, little carbon.|Poco rebaje, rines deportivos al ras, pintura limpia, poco carbono.|适度降低，运动轮毂齐平，简洁车漆，少量碳纤维。|Pouco rebaixado, rodas esportivas rentes, pintura limpa, pouco carbono.|Légèrement rabaissée, jantes sport à fleur, peinture sobre, peu de carbone.
Bánh trước nghiêng và đẩy rộng để ôm góc, bánh sau gần thẳng, mâm sâu, lốp drift.|Front wheels tilted and pushed out for angle, rear nearly upright, deep rims, drift tyres.|Ruedas delanteras inclinadas y abiertas, traseras casi rectas, rines profundos, llantas de drift.|前轮外倾并加宽，后轮接近垂直，深唇轮毂，漂移胎。|Rodas dianteiras inclinadas e abertas, traseiras quase retas, rodas fundas, pneus de drift.|Roues avant inclinées et écartées, arrière presque droites, jantes creuses, pneus drift.
Hạ thấp, mâm nhẹ, lốp đua bản rộng, carbon và cánh gió để bám đường.|Low, light rims, wide race tyres, carbon and aero for grip.|Bajo, rines ligeros, llantas anchas de carrera, carbono y aerodinámica.|低车身，轻量轮毂，宽赛道胎，碳纤维与空气套件。|Baixo, rodas leves, pneus largos de corrida, carbono e aerodinâmica.|Basse, jantes légères, larges pneus course, carbone et aéro.
Đầu thấp đuôi cao, bánh trước nhỏ, bánh sau to, mâm muscle, siêu nạp trên capo.|Nose down, small front and big rear wheels, muscle rims, blower through the hood.|Morro bajo, ruedas chicas delante y grandes atrás, rines muscle, soplador en el cofre.|车头低，前小后大，肌肉车轮毂，机盖增压器。|Frente baixa, rodas pequenas na frente e grandes atrás, rodas muscle, blower no capô.|Nez bas, petites roues avant et grosses arrière, jantes muscle, compresseur sur le capot.
Nâng gầm theo loại xe, mâm và lốp địa hình, giá nóc, không carbon.|Lifted to suit the vehicle, off-road rims and tyres, roof rack, no carbon.|Elevado según el vehículo, rines y llantas todoterreno, portaequipaje, sin carbono.|按车型升高，越野轮毂与轮胎，车顶架，无碳纤维。|Elevado conforme o veículo, rodas e pneus off-road, bagageiro, sem carbono.|Rehaussée selon le véhicule, jantes et pneus tout-terrain, galerie, sans carbone.
Gầm nhỉnh cao, mâm và lốp rally, đèn phụ, khung chống lật.|Slightly raised, rally rims and tyres, extra lights, roll cage.|Algo elevado, rines y llantas de rally, luces extra, jaula.|略微升高，拉力轮毂与轮胎，辅助灯，防滚架。|Um pouco elevado, rodas e pneus de rali, luzes extras, gaiola.|Légèrement rehaussée, jantes et pneus rallye, feux additionnels, arceau.
Hạ nhẹ, mâm lớn sang, viền chrome, sơn bóng, không cánh gió.|Slight drop, large elegant rims, chrome trim, glossy paint, no wing.|Leve rebaje, rines grandes elegantes, cromo, pintura brillante, sin alerón.|轻微降低，大尺寸豪华轮毂，镀铬饰条，亮漆，无尾翼。|Leve rebaixo, rodas grandes elegantes, cromados, pintura brilhante, sem aerofólio.|Légèrement rabaissée, grandes jantes chics, chromes, peinture brillante, sans aileron.
Gầm sát đất, mâm nan hoa nhỏ, chrome và vàng, nội thất nhung.|On the ground, small wire wheels, chrome and gold, velvet interior.|A ras del suelo, rines de rayos chicos, cromo y oro, interior de terciopelo.|贴地车身，小尺寸钢丝轮，镀铬与金色，天鹅绒内饰。|Rente ao chão, rodas raiadas pequenas, cromo e ouro, interior de veludo.|Au ras du sol, petites roues à rayons, chrome et or, intérieur velours.
Nâng cao, mâm 23 inch trở lên, chrome và vàng, sơn nổi.|Raised, 23-inch or bigger rims, chrome and gold, loud paint.|Elevado, rines de 23 pulgadas o más, cromo y oro, pintura llamativa.|抬高车身，23 寸以上轮毂，镀铬与金色，亮眼车漆。|Elevado, rodas de 23 polegadas ou mais, cromo e ouro, pintura chamativa.|Rehaussée, jantes de 23 pouces ou plus, chrome et or, peinture voyante.
Dáng xe thập niên 80–90: mâm cổ điển, viền chrome, vải caro, không carbon.|80s–90s look: classic rims, chrome trim, checked cloth, no carbon.|Look de los 80–90: rines clásicos, cromo, tela a cuadros, sin carbono.|八九十年代风：经典轮毂，镀铬饰条，格纹布，无碳纤维。|Visual anos 80–90: rodas clássicas, cromo, tecido xadrez, sem carbono.|Look années 80–90 : jantes classiques, chromes, tissu à carreaux, sans carbone.
Gầm rất thấp, bánh nghiêng, mâm sâu, carbon và màu nổi để trưng bày.|Very low, tilted wheels, deep rims, carbon and bold colours for show.|Muy bajo, ruedas inclinadas, rines profundos, carbono y colores fuertes.|超低车身，大外倾，深唇轮毂，碳纤维与醒目配色。|Muito baixo, rodas inclinadas, rodas fundas, carbono e cores fortes.|Très basse, roues inclinées, jantes creuses, carbone et couleurs vives.
Đen toàn thân: sơn, mâm, viền, ống xả, kính tối.|Black all over: paint, rims, trim, exhaust, dark glass.|Todo negro: pintura, rines, molduras, escape, vidrios oscuros.|全黑：车漆、轮毂、饰条、排气、深色玻璃。|Todo preto: pintura, rodas, frisos, escape, vidros escuros.|Tout en noir : peinture, jantes, garnitures, échappement, vitres teintées.
Gần như zin: mâm thép, đèn còi, khung chắn trước, không kit.|Close to stock: steel wheels, lights and siren, push bar, no kit.|Casi de serie: rines de acero, luces y sirena, defensa, sin kit.|接近原厂：钢轮，警灯警笛，前护杠，无套件。|Quase original: rodas de aço, luzes e sirene, quebra-mato, sem kit.|Presque d'origine : jantes tôle, feux et sirène, pare-buffle, sans kit.
Xe cũ gỉ sét, mâm thép, đầu thấp, siêu nạp lộ trên capo.|Old and rusty, steel wheels, nose down, exposed blower.|Viejo y oxidado, rines de acero, morro bajo, soplador a la vista.|老旧锈蚀，钢轮，低车头，外露增压器。|Velho e enferrujado, rodas de aço, frente baixa, blower à mostra.|Vieille et rouillée, jantes tôle, nez bas, compresseur apparent.
Đỏ và carbon|Red and carbon|Rojo y carbono|红色与碳纤维|Vermelho e carbono|Rouge et carbone
Đen toàn bộ|All black|Todo negro|全黑|Todo preto|Tout noir
Đen và vàng đồng|Black and bronze|Negro y bronce|黑色与古铜|Preto e bronze|Noir et bronze
Trắng và xanh|White and blue|Blanco y azul|白色与蓝色|Branco e azul|Blanc et bleu
Bạc và chrome|Silver and chrome|Plata y cromo|银色与镀铬|Prata e cromo|Argent et chrome
Vàng và candy|Gold and candy|Oro y candy|金色与糖果色|Ouro e candy|Or et candy
Tím đêm|Midnight purple|Morado noche|午夜紫|Roxo noturno|Violet nuit
Xanh rêu và đồng|Moss green and bronze|Verde musgo y bronce|苔绿与古铜|Verde musgo e bronze|Vert mousse et bronze
Đen trắng cảnh sát|Police black and white|Blanco y negro policial|警车黑白|Preto e branco policial|Noir et blanc police
Gỉ sét|Rust|Óxido|锈色|Ferrugem|Rouille
Phụ tùng mở rộng khác|More parts|Más piezas|更多配件|Mais peças|Autres pièces
Màu sơn & Chất liệu|Paint and materials|Pintura y materiales|车漆与材质|Pintura e materiais|Peinture et matières
Phong cách & Bộ kit|Styles and kits|Estilos y kits|风格与套件|Estilos e kits|Styles et kits
Ốp hông & Bệ bước|Side skirts and steps|Estribos y faldones|侧裙与踏板|Saias e estribos|Bas de caisse et marchepieds
Mui xe & Khung nóc|Roof and rack|Techo y portaequipaje|车顶与车顶架|Teto e bagageiro|Toit et galerie
Tem xe & Decal|Liveries and decals|Diseños y calcas|涂装与贴花|Pinturas e decalques|Livrées et décalcomanies
Nội thất & Kính xe|Interior and glass|Interior y vidrios|内饰与玻璃|Interior e vidros|Intérieur et vitres
Động cơ & Hiệu năng|Engine and performance|Motor y rendimiento|引擎与性能|Motor e desempenho|Moteur et performances
Phụ kiện thân xe|Body accessories|Accesorios de carrocería|车身附件|Acessórios da carroceria|Accessoires de carrosserie
Cản Off-Road & Cản đặc biệt|Off-road and special bumpers|Parachoques todoterreno y especiales|越野与特殊保险杠|Para-choques off-road e especiais|Pare-chocs tout-terrain et spéciaux
Cản trước & Líp chia gió|Front bumper and splitter|Parachoques delantero y splitter|前保险杠与前唇|Para-choque dianteiro e splitter|Pare-chocs avant et lame
Ống xả / Pô xe|Exhausts|Escapes|排气|Escapes|Échappements
Đèn xe|Lights|Luces|车灯|Luzes|Feux
Vè bánh & Ốp hốc bánh|Fenders and arches|Salpicaderas y arcos|翼子板与轮拱|Para-lamas e arcos|Ailes et passages de roue
Mâm xe & Chụp mâm|Rims and caps|Rines y tapas|轮毂与轮毂盖|Rodas e calotas|Jantes et enjoliveurs
Biển số & Chuyên dụng|Plates and special|Placas y especiales|车牌与专用件|Placas e especiais|Plaques et spécial
Cản sau & Khuếch tán|Rear bumper and diffuser|Parachoques trasero y difusor|后保险杠与扩散器|Para-choque traseiro e difusor|Pare-chocs arrière et diffuseur
Lốp xe|Tyres|Llantas|轮胎|Pneus|Pneus
Phanh & Heo phanh|Brakes and calipers|Frenos y cálipers|刹车与卡钳|Freios e pinças|Freins et étriers
{x} (thêm)|{x} (extra)|{x} (extra)|{x}（附加）|{x} (extra)|{x} (en plus)
{x} (sơn)|{x} (paint)|{x} (pintura)|{x}（喷漆）|{x} (pintura)|{x} (peinture)
`;

// en (key) | vi | es | zh | pt | fr
const CLASSES = `
Aircraft|Máy bay|Aeronaves|飞机|Aeronaves|Avions
Bikes|Xe hai bánh|Motos y bicis|两轮车|Motos e bikes|Deux-roues
Coupes|Coupe|Cupés|双门轿跑|Cupês|Coupés
Police & Emergency|Xe police, cứu hộ|Policía y emergencias|警车与应急车辆|Polícia e emergência|Police et urgences
Emergency|Xe ưu tiên|Emergencia|紧急车辆|Emergência|Urgence
Industrial|Xe công trình|Industriales|工程车|Industriais|Industriels
Military|Quân sự|Militares|军用|Militares|Militaires
Muscle Cars|Xe cơ bắp|Muscle|肌肉车|Muscle|Muscle cars
Off-Road Vehicles|Địa hình|Todoterreno|越野车|Off-road|Tout-terrain
Other land vehicles|Xe khác|Otros vehículos|其他车辆|Outros veículos|Autres véhicules
Pickups|Bán tải|Pickups|皮卡|Picapes|Pick-ups
SUVs|SUV|SUV|SUV|SUVs|SUV
Sedans|Sedan|Sedanes|轿车|Sedãs|Berlines
Sports|Xe thể thao|Deportivos|跑车|Esportivos|Sportives
Supercars|Siêu xe|Superdeportivos|超级跑车|Supercarros|Supercars
Trailers|Rơ-moóc|Remolques|拖车|Reboques|Remorques
Trains|Tàu hỏa|Trenes|火车|Trens|Trains
Transport Vehicles|Xe chở khách|Transporte|运输车|Transporte|Transport
Trucks|Xe tải|Camiones|卡车|Caminhões|Camions
Unclassified|Chưa phân loại|Sin clasificar|未分类|Sem classe|Non classés
Utility|Xe dịch vụ|Utilitarios|多用途车|Utilitários|Utilitaires
Vans|Xe van|Furgonetas|厢式车|Vans|Fourgons
Watercraft|Tàu thuyền|Embarcaciones|船只|Embarcações|Bateaux
`;

// Part names: vi | es | zh | pt | fr. English uses the game's own label.
const PARTS = `
Cản trước|Parachoques delantero|前保险杠|Para-choque dianteiro|Pare-chocs avant
Cản sau|Parachoques trasero|后保险杠|Para-choque traseiro|Pare-chocs arrière
Khung chắn trước|Defensa delantera|前护杠|Quebra-mato|Pare-buffle
Móc kéo|Gancho de remolque|拖车钩|Gancho de reboque|Crochet de remorquage
Nắp capo|Cofre|引擎盖|Capô|Capot
Cốp sau|Cajuela|后备箱|Porta-malas|Coffre
Ốp hông|Faldones laterales|侧裙|Saias laterais|Bas de caisse
Cánh gió sau|Alerón trasero|尾翼|Aerofólio traseiro|Aileron arrière
Vè bánh|Salpicaderas|翼子板|Para-lamas|Ailes
Nóc xe|Techo|车顶|Teto|Toit
Cửa xe|Puertas|车门|Portas|Portes
Khí động học|Aerodinámica|空气动力学|Aerodinâmica|Aérodynamique
Ống xả|Escape|排气管|Escape|Échappement
Lửa ống xả|Llamas del escape|排气火焰|Chamas do escape|Flammes d'échappement
Thùng xe|Caja de carga|货斗|Caçamba|Benne
Logo|Emblemas|车标|Emblemas|Logos
Động cơ|Motor|引擎|Motor|Moteur
Phanh|Frenos|刹车|Freios|Freins
Hộp số|Transmisión|变速箱|Câmbio|Boîte de vitesses
Phuộc, hạ gầm|Suspensión|悬挂|Suspensão|Suspension
Tăng áp|Turbo|涡轮增压|Turbo|Turbo
Nitro|Nitro|氮气加速|Nitro|Nitro
Nạp cưỡng bức|Inducción forzada|强制进气|Indução forçada|Suralimentation
Mâm|Rines|轮毂|Rodas|Jantes
Mâm sau|Rines traseros|后轮毂|Rodas traseiras|Jantes arrière
Cỡ mâm|Tamaño de rin|轮毂尺寸|Tamanho da roda|Taille des jantes
Lốp|Llantas|轮胎|Pneus|Pneus
Heo phanh|Cálipers|卡钳|Pinças de freio|Étriers
Đèn pha|Faros|大灯|Faróis|Phares
Màu kính đèn trước|Tinte de faros|大灯染色|Tom dos faróis|Teinte des phares
Màu kính đèn hậu|Tinte de luces traseras|尾灯染色|Tom das lanternas|Teinte des feux arrière
Sơn chính|Pintura principal|主色|Pintura principal|Peinture principale
Sơn phụ|Pintura secundaria|副色|Pintura secundária|Peinture secondaire
Bộ tem|Diseño (livery)|涂装|Pintura temática|Livrée
Nền biển số|Fondo de placa|车牌底图|Fundo da placa|Fond de plaque
Đèn còi|Sirenas|警笛|Sirenes|Sirènes
Líp trước|Splitter delantero|前唇|Splitter dianteiro|Lame avant
Líp hông|Splitter lateral|侧裙唇|Splitter lateral|Lame latérale
Líp sau|Splitter trasero|后唇|Splitter traseiro|Lame arrière
Khuếch tán sau|Difusor trasero|后扩散器|Difusor traseiro|Diffuseur arrière
Vây gió|Canards|风刀|Canards|Canards
Vây gió trước|Canards delanteros|前风刀|Canards dianteiros|Canards avant
Bộ kit toàn thân|Kit de carrocería|全车套件|Kit completo|Kit carrosserie
Cánh gió|Alerón|扰流板|Aerofólio|Aileron
Cánh gió nóc|Alerón de techo|车顶扰流板|Aerofólio de teto|Becquet de toit
Lưỡi gió cốp|Labio de cajuela|鸭尾|Lip do porta-malas|Becquet de coffre
Chốt nắp capo|Seguros del cofre|引擎盖锁扣|Travas do capô|Attaches de capot
Dây kéo trước|Correa de arrastre delantera|前拖车带|Fita de reboque dianteira|Sangle de remorquage avant
Lưới tản nhiệt|Parrilla|格栅|Grade|Calandre
Ăng-ten|Antena|天线|Antena|Antenne
Đế ăng-ten|Base de antena|天线座|Base da antena|Support d'antenne
Bậc lên xuống|Estribos|侧踏板|Estribos|Marchepieds
Lót thùng xe|Forro de la caja|货斗衬垫|Forro da caçamba|Revêtement de benne
Nắp bình xăng|Tapa de gasolina|油箱盖|Tampa do tanque|Bouchon de réservoir
Gương|Espejos|后视镜|Retrovisores|Rétroviseurs
Tấm chắn gầm|Protector de cárter|底盘护板|Protetor de cárter|Protection de châssis
Vị trí biển số|Posición de placa|车牌位置|Posição da placa|Position de plaque
Phụ kiện nóc|Accesorios de techo|车顶附件|Acessórios de teto|Accessoires de toit
Bảng tên trong xe|Placa interior|车内铭牌|Plaqueta interna|Plaque intérieure
Ống thở|Snorkel|涉水喉|Snorkel|Snorkel
Ghế|Asientos|座椅|Bancos|Sièges
Hốc gió nóc|Toma de aire de techo|车顶进气口|Entrada de ar do teto|Prise d'air de toit
Giá nóc|Portaequipaje|车顶架|Bagageiro de teto|Galerie de toit
Đèn nóc|Luces de techo|车顶灯|Luzes de teto|Feux de toit
Khung chống lật|Jaula antivuelco|防滚架|Gaiola|Arceau
Họng gió|Tomas de aire|进气口|Entradas de ar|Prises d'air
Cần số|Palanca de cambios|换挡杆|Alavanca de câmbio|Levier de vitesses
Vô lăng|Volante|方向盘|Volante|Volant
Chữ trên lốp|Letras de llanta|轮胎字样|Letras do pneu|Lettrage des pneus
Gai lốp|Dibujo de llanta|胎面花纹|Banda de rodagem|Bande de roulement
Thành lốp|Costado de llanta|胎壁|Lateral do pneu|Flanc du pneu
Gai lốp sau|Dibujo trasero|后胎花纹|Banda traseira|Bande de roulement arrière
Thành lốp sau|Costado trasero|后胎壁|Lateral traseira|Flanc arrière
Đĩa phanh|Discos de freno|刹车盘|Discos de freio|Disques de frein
Heo phanh trước|Cálipers delanteros|前卡钳|Pinças dianteiras|Étriers avant
Heo phanh sau|Cálipers traseros|后卡钳|Pinças traseiras|Étriers arrière
Màu heo phanh|Color de cálipers|卡钳颜色|Cor das pinças|Couleur des étriers
Góc lái|Ángulo de giro|转向角度|Ângulo de direção|Angle de braquage
Độ cao gầm|Altura|车身高度|Altura|Hauteur
Độ cao gầm trước|Altura delantera|前部高度|Altura dianteira|Hauteur avant
Độ cao gầm sau|Altura trasera|后部高度|Altura traseira|Hauteur arrière
Bộ gầm|Kits de suspensión|悬挂套件|Kits de suspensão|Kits de suspension
Cỡ mâm trước|Tamaño de rin delantero|前轮毂尺寸|Tamanho da roda dianteira|Taille jantes avant
Cỡ mâm sau|Tamaño de rin trasero|后轮毂尺寸|Tamanho da roda traseira|Taille jantes arrière
Độ nghiêng bánh|Camber|外倾角|Cambagem|Carrossage
Độ nghiêng bánh trước|Camber delantero|前外倾角|Cambagem dianteira|Carrossage avant
Độ nghiêng bánh sau|Camber trasero|后外倾角|Cambagem traseira|Carrossage arrière
Đường kính lốp|Diámetro de llanta|轮胎直径|Diâmetro do pneu|Diamètre des pneus
Đường kính lốp trước|Diámetro delantero|前胎直径|Diâmetro dianteiro|Diamètre avant
Đường kính lốp sau|Diámetro trasero|后胎直径|Diâmetro traseiro|Diamètre arrière
Bề rộng bánh|Ancho de rueda|车轮宽度|Largura da roda|Largeur des roues
Bề rộng bánh trước|Ancho delantero|前轮宽度|Largura dianteira|Largeur avant
Bề rộng bánh sau|Ancho trasero|后轮宽度|Largura traseira|Largeur arrière
Đẩy bánh ra, vào|Separación de ruedas|轮距|Espaçamento das rodas|Écartement des roues
Đẩy bánh trước ra, vào|Separación delantera|前轮距|Espaçamento dianteiro|Écartement avant
Đẩy bánh sau ra, vào|Separación trasera|后轮距|Espaçamento traseiro|Écartement arrière
Độ sâu tâm mâm|Profundidad del centro|轮毂中心偏距|Profundidade do centro|Déport du centre
Vè trái|Salpicadera izquierda|左翼子板|Para-lama esquerdo|Aile gauche
Vè phải|Salpicadera derecha|右翼子板|Para-lama direito|Aile droite
Cửa trước|Puertas delanteras|前车门|Portas dianteiras|Portes avant
Cửa sau|Puertas traseras|后车门|Portas traseiras|Portes arrière
Turbo, siêu nạp|Turbo o compresor|涡轮、机械增压|Turbo ou compressor|Turbo ou compresseur
Dải chắn nắng|Banda parasol|遮阳条|Faixa do para-brisa|Bandeau pare-soleil
Khung biển số|Marco de placa|车牌框|Moldura da placa|Cadre de plaque
Màu viền|Molduras|饰条|Frisos|Garnitures
Màu đầu ống xả|Color de puntas de escape|排气尾管颜色|Cor das ponteiras|Couleur des embouts
Vật liệu nắp capo|Acabado del cofre|引擎盖材质|Acabamento do capô|Finition du capot
Vật liệu gương|Acabado de espejos|后视镜材质|Acabamento dos retrovisores|Finition des rétroviseurs
Vật liệu nóc|Acabado del techo|车顶材质|Acabamento do teto|Finition du toit
Vật liệu cánh gió|Acabado del alerón|尾翼材质|Acabamento do aerofólio|Finition de l'aileron
Vật liệu cản trước|Acabado parachoques del.|前保险杠材质|Acabamento para-choque diant.|Finition pare-chocs avant
Vật liệu cản sau|Acabado parachoques tras.|后保险杠材质|Acabamento para-choque tras.|Finition pare-chocs arrière
Chỉ may nội thất|Costuras interiores|内饰缝线|Costuras internas|Coutures intérieures
Đèn trước|Luces delanteras|前灯|Luzes dianteiras|Feux avant
Màu đèn xi nhan|Color de intermitentes|转向灯颜色|Cor das setas|Couleur des clignotants
Đồ trang trí trong xe|Adornos interiores|车内装饰|Enfeites internos|Décorations intérieures
Đồ để trên ghế|Objetos en asientos|座椅物品|Objetos nos bancos|Objets sur les sièges
Đồ để ở cửa|Objetos en puertas|车门物品|Objetos nas portas|Objets de portière
Tem kính trước|Pegatinas parabrisas|前挡贴纸|Adesivos para-brisa|Autocollants pare-brise
Tem kính sau|Pegatinas luneta|后挡贴纸|Adesivos vidro traseiro|Autocollants lunette
Tem kính bên|Pegatinas ventanas|侧窗贴纸|Adesivos vidros laterais|Autocollants vitres latérales
Tem thân xe|Pegatinas carrocería|车身贴纸|Adesivos da carroceria|Autocollants carrosserie
Tem cản trước|Diseño parachoques del.|前保险杠贴纸|Adesivos para-choque diant.|Autocollants pare-chocs avant
Tem cản sau|Diseño parachoques tras.|后保险杠贴纸|Adesivos para-choque tras.|Autocollants pare-chocs arrière
Ghế trước trái|Asiento delantero izq.|左前座椅|Banco dianteiro esq.|Siège avant gauche
Ghế trước phải|Asiento delantero der.|右前座椅|Banco dianteiro dir.|Siège avant droit
Đế phụ kiện nóc|Base de accesorios de techo|车顶附件底座|Base dos acessórios de teto|Base d'accessoires de toit
Đồ gắn nóc|Soportes de techo|车顶挂件|Itens de teto|Équipements de toit
Phối màu mâm|Combinación de rines|轮毂配色|Combinação das rodas|Coloris des jantes
Phụ kiện cản sau|Accesorios traseros|后保险杠附件|Acessórios traseiros|Accessoires arrière
Tem gối đầu trái|Pegatina cabecera izq.|左头枕贴纸|Adesivo encosto esq.|Autocollant appuie-tête gauche
Tem gối đầu phải|Pegatina cabecera der.|右头枕贴纸|Adesivo encosto dir.|Autocollant appuie-tête droit
Màu mâm 1|Color de rin 1|轮毂颜色 1|Cor da roda 1|Couleur jante 1
Màu mâm 2|Color de rin 2|轮毂颜色 2|Cor da roda 2|Couleur jante 2
Màu mâm 3|Color de rin 3|轮毂颜色 3|Cor da roda 3|Couleur jante 3
Loại sơn mâm 1|Tipo de pintura rin 1|轮毂漆类型 1|Tipo de pintura roda 1|Type peinture jante 1
Loại sơn mâm 2|Tipo de pintura rin 2|轮毂漆类型 2|Tipo de pintura roda 2|Type peinture jante 2
Loại sơn mâm 3|Tipo de pintura rin 3|轮毂漆类型 3|Tipo de pintura roda 3|Type peinture jante 3
Màu ánh mâm 1|Reflejo de rin 1|轮毂高光色 1|Reflexo da roda 1|Reflet jante 1
Màu ánh mâm 2|Reflejo de rin 2|轮毂高光色 2|Reflexo da roda 2|Reflet jante 2
Màu ánh mâm 3|Reflejo de rin 3|轮毂高光色 3|Reflexo da roda 3|Reflet jante 3
Nắp tâm mâm|Tapa central|轮毂中心盖|Calota central|Cache-moyeu
Chi tiết tâm mâm|Detalle central|轮毂中心细节|Detalhe central|Détail du centre
Viền nhấn mâm|Línea de acento|轮毂饰线|Linha de destaque|Liseré de jante
Tấm sau mâm|Placa trasera del rin|轮毂背板|Placa traseira da roda|Plaque arrière de jante
Lòng mâm trong|Barril interior|轮筒内侧|Barril interno|Fût intérieur
Lòng mâm ngoài|Barril exterior|轮筒外侧|Barril externo|Fût extérieur
Bu lông mâm 1|Tornillos 1|轮毂螺栓 1|Parafusos 1|Boulons 1
Bu lông mâm 2|Tornillos 2|轮毂螺栓 2|Parafusos 2|Boulons 2
Tâm mâm|Centro del rin|轮毂中心|Centro da roda|Centre de jante
Mặt mâm 1|Cara del rin 1|轮毂正面 1|Face da roda 1|Face de jante 1
Mặt mâm 2|Cara del rin 2|轮毂正面 2|Face da roda 2|Face de jante 2
Mặt mâm phay bóng|Cara mecanizada|切削面|Face usinada|Face usinée
Miếng chèn mâm|Inserto del rin|轮毂嵌件|Inserto da roda|Insert de jante
Vành mâm|Labio del rin|轮唇|Borda da roda|Rebord de jante
Cạnh mâm 1|Lado del rin 1|轮毂侧面 1|Lateral da roda 1|Côté de jante 1
Cạnh mâm 2|Lado del rin 2|轮毂侧面 2|Lateral da roda 2|Côté de jante 2
Nắp van bánh|Tapón de válvula|气门嘴帽|Tampa da válvula|Bouchon de valve
Phụ kiện nắp capo|Accesorios del cofre|引擎盖附件|Acessórios do capô|Accessoires de capot
Đồ thêm trên nóc|Extras de techo|车顶附加件|Extras de teto|Extras de toit
Vè che mưa|Deflectores de viento|晴雨挡|Defletores de vento|Déflecteurs
Thanh chống bốc đầu|Barra anti-caballito|防翘杆|Barra anti-empinada|Barre anti-wheeling
Dù hãm|Paracaídas de frenado|减速伞|Paraquedas de freio|Parachute de freinage
Tem mod|Pegatinas mod|改装贴纸|Adesivos mod|Autocollants mod
Màu vải chính|Color de tela principal|主织物颜色|Cor do tecido principal|Couleur du tissu principal
Chất vải chính|Tela principal|主织物材质|Tecido principal|Tissu principal
Màu vải phụ|Color de tela secundaria|副织物颜色|Cor do tecido secundário|Couleur du tissu secondaire
Chất vải phụ|Tela secundaria|副织物材质|Tecido secundário|Tissu secondaire
Màu vải thứ 3|Color de tela 3|第三织物颜色|Cor do tecido 3|Couleur du tissu 3
Chất vải thứ 3|Tela 3|第三织物材质|Tecido 3|Tissu 3
Màu vải thứ 4|Color de tela 4|第四织物颜色|Cor do tecido 4|Couleur du tissu 4
Chất vải thứ 4|Tela 4|第四织物材质|Tecido 4|Tissu 4
các cửa|puertas|所有车门|portas|portes
tay nắm cửa|manijas|门把手|maçanetas|poignées de porte
viền lưới tản nhiệt|borde de parrilla|格栅饰边|friso da grade|contour de calandre
gầm xe|bajos|底盘下部|assoalho|soubassement
khung gầm|chasis|底盘车架|chassi|châssis
viền gương|borde de espejos|后视镜饰边|friso dos retrovisores|contour de rétroviseurs
gạt mưa|limpiaparabrisas|雨刷|limpadores|essuie-glaces
đầu cánh gió|puntas del alerón|尾翼端板|pontas do aerofólio|extrémités d'aileron
chân cánh gió|soportes del alerón|尾翼支架|suportes do aerofólio|supports d'aileron
viền ốp hông|borde de faldones|侧裙饰边|friso das saias|contour des bas de caisse
viền cản trước|borde parachoques del.|前保险杠饰边|friso para-choque diant.|contour pare-chocs avant
viền cản sau|borde parachoques tras.|后保险杠饰边|friso para-choque tras.|contour pare-chocs arrière
bình xăng|tanque|油箱|tanque|réservoir
lốc máy|bloque del motor|缸体|bloco do motor|bloc moteur
nắp máy|cubierta del motor|引擎盖板|tampa do motor|cache moteur
quạt máy|ventilador|散热风扇|ventoinha|ventilateur
dây curoa|banda del motor|皮带|correia|courroie
dây điện máy|cables del motor|引擎线束|cabos do motor|câbles moteur
nắp quy lát|tapa de culata|气缸盖罩|tampa do cabeçote|couvre-culasse
khung két nước|marco del radiador|水箱框架|moldura do radiador|support de radiateur
lò xo phuộc|resortes|弹簧|molas|ressorts
ty phuộc|amortiguadores|减震器|amortecedores|amortisseurs
ty phuộc 2|amortiguadores 2|减震器 2|amortecedores 2|amortisseurs 2
trục bánh|ejes|车轴|eixos|essieux
càng chữ A|horquillas|叉臂|bandejas|triangles
thảm sàn|alfombra|地毯|carpete|moquette
táp-lô|tablero|仪表台|painel|tableau de bord
táp-lô dưới|tablero inferior|下仪表台|painel inferior|bas du tableau de bord
bàn đạp|pedales|踏板|pedais|pédales
dây an toàn|cinturones|安全带|cintos|ceintures
lưng ghế|respaldo|座椅背面|costas do banco|dos des sièges
mặt trong ghế|interior del asiento|座椅内侧|parte interna do banco|intérieur des sièges
mặt ngoài ghế|exterior del asiento|座椅外侧|parte externa do banco|extérieur des sièges
giữa ghế|centro del asiento|座椅中部|centro do banco|centre des sièges
lót chân|tapetes|脚垫|tapetes|tapis
trần xe|cielo|车顶内衬|forro do teto|ciel de toit
ốp trang trí chính|inserto principal|主饰板|aplique principal|insert principal
ốp trang trí phụ|inserto secundario|副饰板|aplique secundário|insert secondaire
viền nội thất|moldura interior|内饰条|friso interno|garniture intérieure
ốp vòm bánh|arcos de rueda|轮拱护板|arcos de roda|passages de roue
viền phụ|moldura secundaria|副饰条|friso secundário|garniture secondaire
vỏ lọc gió|caja del filtro|空滤外壳|caixa do filtro|boîtier de filtre
lõi lọc gió|filtro de aire|空滤滤芯|filtro de ar|filtre à air
ống bọc lưới|manguera trenzada|编织软管|mangueira trançada|durite tressée
bình dầu phanh|depósito de frenos|制动液壶|reservatório de freio|bocal de frein
nắp bình dầu phanh|tapa de líquido de frenos|制动液壶盖|tampa do fluido de freio|bouchon de frein
chi tiết máy|detalles del motor|引擎细节|detalhes do motor|détails moteur
ống máy 1|mangueras 1|引擎管路 1|mangueiras 1|durites 1
ống máy 2|mangueras 2|引擎管路 2|mangueiras 2|durites 2
nhựa khoang máy|plásticos del motor|引擎塑料件|plásticos do motor|plastiques moteur
puli máy|poleas|皮带轮|polias|poulies
đế nạp|base de admisión|进气底座|base da admissão|base d'admission
đế đúc nạp|base fundida|铸造进气底座|base fundida|base coulée
thanh giằng|barra de torretas|顶吧|barra anti-torção|barre anti-rapprochement
chân thanh giằng|soporte de barra|顶吧支座|suporte da barra|support de barre
nắp bình nước rửa kính|tapa del limpiador|玻璃水壶盖|tampa do lavador|bouchon lave-glace
bình nước rửa kính|depósito del limpiador|玻璃水壶|reservatório do lavador|réservoir lave-glace
bướm gió|mariposa|节气门|borboleta|papillon
điểm nhấn 1|acento 1|点缀 1|destaque 1|accent 1
điểm nhấn 2|acento 2|点缀 2|destaque 2|accent 2
miếng chèn ốp cửa|inserto de puerta|门板嵌件|inserto da porta|insert de portière
tựa tay giữa|descansabrazos|中央扶手|apoio de braço|accoudoir
ốp cửa trên|panel superior de puerta|上门板|painel superior da porta|haut de portière
ốp cửa giữa|panel medio de puerta|中门板|painel médio da porta|milieu de portière
ốp cửa dưới|panel inferior de puerta|下门板|painel inferior da porta|bas de portière
giữa ghế độ|centro de asiento mod|改装座椅中部|centro do banco mod|centre de siège mod
ghế độ|asiento mod|改装座椅|banco mod|siège mod
viền ghế|ribete|座椅滚边|vivo dos bancos|passepoil
bọc cần số|funda de palanca|换挡防尘套|coifa do câmbio|soufflet de levier
kính cần số|cristal de palanca|换挡杆玻璃|vidro do câmbio|verre de levier
đầu cần số|pomo|换挡头|manopla|pommeau
loa|bocinas|扬声器|alto-falantes|haut-parleurs
chi tiết vô lăng|detalle del volante|方向盘细节|detalhe do volante|détail du volant
vạch vô lăng|marca del volante|方向盘回正标|marca do volante|repère du volant
giữa vô lăng|centro del volante|方向盘中心|centro do volante|centre du volant
bệ giữa|consola central|中央通道|console central|tunnel central
`;
// English for the part names that are also used as group names
const PARTS_EN = `
Bộ tem|Liveries
Ghế|Seats
Họng gió|Intakes
Lốp|Tyres
Phanh|Brakes
Ống xả|Exhaust
Nóc xe|Roof
Thùng xe|Truck bed
Nắp capo|Hood
Cánh gió sau|Rear spoiler
Vô lăng|Steering wheel
Đèn trước|Headlight
Gương|Mirror
Lưới tản nhiệt|Grille
Mâm|Rim
Cửa xe|Door
Cản trước|Front bumper
Cản sau|Rear bumper
`;
const dict = Object.fromEntries(Object.keys(LANGS).map(k => [k, new Map()]));
const load = (text, cols, key) => text.trim().split('\n').forEach(line => { const c = line.split('|'); cols.forEach((k, i) => { if (k) dict[k].set(c[key], c[i]); }); });
load(UI, ['', 'en', 'es', 'zh', 'pt', 'fr'], 0);
load(CLASSES, ['', 'vi', 'es', 'zh', 'pt', 'fr'], 0);
load(PARTS, ['', 'es', 'zh', 'pt', 'fr'], 0);
load(PARTS_EN, ['', 'en'], 0);

let lang = 'vi';
// first visit: the browser's language, English when there is none for it
try { const s = localStorage.getItem('cb_lang') || (navigator.languages || []).map(l => l.slice(0, 2)).find(l => LANGS[l]) || 'en'; if (LANGS[s]) lang = s; } catch (e) {}
function find(s) {
  const d = dict[lang]; if (d.has(s)) return d.get(s);
  const cap = s[0]?.toUpperCase() + s.slice(1), r = d.get(cap);      // "nắp capo" is listed as "Nắp capo"
  return r ? r[0].toLowerCase() + r.slice(1) : s;
}
const t = (s, v) => find(s).replace(/\{(\w+)\}/g, (m, k) => v && v[k] !== undefined ? v[k] : m);

// status lines come ready-made from the 3D viewer: match them against the texts that have a gap
const shapes = [...dict.en.keys()].filter(k => /\{[nx]\}/.test(k) && /3D|^Đang tải|^Thiếu file/.test(k)).map(k => {
  const name = k.match(/\{(\w)\}/)[1];
  return [new RegExp('^' + k.split(/\{\w\}/).map(p => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join(name === 'n' ? '(\\d+)' : '(.+?)') + '$'), k, name];
});
const status = s => String(s).split('\n').map(l => l.split(' · ').map(p => {
  if (dict.en.has(p)) return t(p);
  for (const [rx, k, name] of shapes) { const m = p.match(rx); if (m) return t(k, {[name]: m[1]}); }
  return p;
}).join(' · ')).join('\n');

window.I18N = {LANGS, t, status, has: s => dict.en.has(s) || dict.es.has(s) || dict.es.has(s[0]?.toUpperCase() + s.slice(1)), dict,
  get lang() { return lang; }, set lang(v) { if (LANGS[v]) { lang = v; try { localStorage.setItem('cb_lang', v); } catch (e) {} } }};
})();
