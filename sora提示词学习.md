Sora 2 导演手册：跨领域专业视频生成的深度解析与提示词工程指南第 1 章：理解 Sora 2 引擎：从补丁到像素本章旨在深入剖析 Sora 2 的技术架构，解释为何某些提示词策略比其他策略更为有效。它将连接模型的底层技术基础与用户的创作流程，为后续的实践技巧奠定理论根基。1.1 “世界模拟器”的架构OpenAI 将 Sora 定位为一个“物理世界的通用模拟器”，而不仅仅是一个视频生成工具 1。这一定位至关重要，因为它暗示了模型对物理规律、物体恒存性以及因果关系具备基础的理解能力，尽管这种理解尚存局限性 1。Sora 的核心是扩散变换器（Diffusion Transformer, DiT）架构 3。我们可以将其工作原理简化理解为：模型从一个充满随机噪声的视频开始，根据提示词的指令，通过多个步骤逐步去除噪声，最终将其精炼成一个连贯的场景。其中的变换器（Transformer）组件是其实现卓越扩展性能和理解视频中长距离依赖关系的关键 3。这一架构意味着，Sora 的生成过程是一个从混沌到有序的、受控的演化过程，提示词的质量直接决定了演化的方向和最终结果的精确度。1.2 补丁语言：Sora 的视觉“令牌”Sora 的工作方式与大型语言模型（LLM）有显著的相似之处。正如 LLM 使用文本令牌（tokens）来处理和生成语言，Sora 使用**视觉“补丁”（patches）**作为其处理视觉信息的基本单位 1。这一过程大致可分为三个步骤：视频压缩网络：原始视频首先被输入一个专门的网络中，该网络会将其压缩到一个维度更低的“潜在空间”（latent space）内。这个过程同时在时间和空间维度上降低了数据的复杂性，使其更易于处理 1。这种方法类似于 Stable Diffusion 模型中使用的变分自动编码器（VAE）4。时空潜在补丁：经过压缩的潜在表征随后被分解为一系列时空补丁。这些补丁构成了模型处理的基本单元——即变换器模型所理解的“令牌” 1。由于图像可以被视为只有一帧的视频，该机制同样适用于图像输入。统一表征：这种基于补丁的系统是 Sora 能够处理不同分辨率、时长和宽高比的视频与图像的核心原因 1。在生成视频时，Sora 会根据用户期望的输出格式（例如，1920x1080 的横屏视频或 1080x1920 的竖屏视频）在一个网格中排列随机初始化的新补丁，从而构建出最终的视频画面 1。1.3 技术架构如何决定提示词策略Sora 的技术架构直接影响了用户应如何构建有效的提示词。两个关键技术点解释了为何某些提示词风格会获得更优异的结果：重述字幕引擎（Recaptioning Engine）：Sora 采用了源自 DALL-E 3 的重述字幕技术。OpenAI 训练了一个能够生成高度描述性字幕的模型，并用它为训练集中的所有视频创建了丰富的文本描述 3。这一点至关重要，因为它意味着 Sora 的训练数据本身就是由“优质提示词”构成的。模型学习到的不仅仅是像素与概念之间的关联，更是像素与详尽、精确的自然语言描述之间的关联。GPT 增强提示词：此外，OpenAI 还利用 GPT 模型将用户输入的简短提示词扩展为更长、更详细的指令，然后再发送给视频生成模型 3。这解释了为何 Sora 对描述性强、字面意义清晰的语言反应如此出色。用户的简单指令在后台被“翻译”成了模型更易于理解的详尽剧本。综合来看，Sora 的工作方式并非简单的“创意联想”，而更像一个遵循技术蓝图施工的“模拟引擎”。DiT 架构 3、基于详尽描述的重述字幕训练数据 3 以及时空补丁系统 1 共同决定了，最有效的提示词是那些能够提供清晰、具体、结构化信息的指令。模糊的描述，如“一个悲伤的场景”，效果远不如提供构成“悲伤”的具体视觉元素（如光线、色彩、角色表情、镜头角度）的提示词。因此，用户的角色从一个讲故事的人，转变为一个**“模拟导演”**，其核心任务是为这个强大的模拟引擎提供精确的技术输入。同样，基于补丁的架构（可能源自 NaViT 等技术）4 使 Sora 能够原生支持可变分辨率和宽高比，这并非后期裁剪或添加黑边实现的 1。这意味着用户应在提示词或设置中明确指定目标宽高比（如 9:16、16:9、1:1 等）5，因为 Sora 能够从一开始就为目标平台（如 TikTok 或 YouTube）生成最优化的内容 1。第 2 章：导演词典：基础提示词工程原则本章将建立一套撰写高效提示词的核心方法论，指导用户从“游客式”的模糊描述转变为“导演式”的精确指令。掌握这套词典是实现可控、高质量视频生成的关键。2.1 基础提示词剖析基于“像导演一样写作”的理念，我们推荐一种结构化、分层的提示词构建方法 6。这种方法将一个复杂的视觉概念分解为多个可独立调整的组成部分，从而实现对生成结果的精细控制。核心组成部分：场景与设定（Scene & Setting）：定义视频发生的背景。包括氛围、天气、具体时间（如黎明、黄昏）、时代背景和地理位置 6。描述应具体化，例如使用“日出时分薄雾笼罩的公园”，而非笼统的“一个公园” 8。主体与角色（Subject & Character）：描述画面中的核心人物或物体。包括其外观、服饰、道具和情绪状态 7。例如，“一位穿着黑色皮夹克、戴着红色太阳镜的年轻女性”，而非简单的“一个女人” 7。动作与时序（Action & Timing）：使用强有力的动词，并以“节拍”或“计数”的方式描述动作，以确保时序的精确性 9。例如，“向窗户走了四步，停顿了一下”，这比“走过房间”提供了更多可执行的信息 9。镜头语法（Camera Grammar）：这是实现创意控制最关键的元素。明确指定景别（如特写、全景）、镜头类型（如定焦、变焦）、机位角度（如高角度、低角度）和摄影机运动方式（如推、拉、摇、移）9。光线与色彩（Lighting & Color）：描述光线的质感、来源、方向，并设定一个稳定的调色板（3-5种主色调）以保证画面风格的连续性 9。例如，“柔和的窗光，辅以温暖的灯光补光”，而不是“明亮的房间” 9。物理与材质（Physics & Materiality）：这是 Sora 2 的一个显著优势。通过指定物体的材质（如“湿润的沥青路面”、“晶莹剔透的水”）和作用力（如“升腾的蒸汽”、“沙沙作响的树叶”），可以使模拟的场景更加真实可信 6。音频提示（Audio Cues）：描述环境音、音效（Foley）和对白 9。清晰的音频指令有助于生成声画同步的视频。2.2 掌握镜头语言：你的主要控制杠杆对于 Sora 而言，电影化的镜头语言是用户手中最强大的导向工具。精确的镜头指令能极大地提升视频的专业感和叙事性。景别与构图：解释不同景别（如远景、全景、中景、近景、特写、过肩镜头等）的叙事功能 10。远景用于建立环境，特写用于强调情感。摄影机运动：详细说明各种运动方式（如推轨 Dolly、摇镜 Pan、俯仰 Tilt、升降 Crane/Jib、斯坦尼康 Steadicam、手持 Handheld）所带来的视觉和情感冲击 10。例如，推轨镜头可以引导观众的注意力，而手持拍摄则能营造纪实感或紧张感。若想获得手持拍摄的能量感而又避免过度晃动，可以指定“轻微的微抖动（subtle micro-shake）” 6。镜头与焦点：解释镜头选择（如 50mm、2.0x 变形宽荧幕镜头）和景深（如 浅景深、f/1.8）如何塑造特定的视觉风格 6。广角镜头可以夸大空间感，而长焦镜头则能压缩空间，突出主体。浅景深是分离主体与背景、营造电影感的常用技巧。研究表明，模糊的提示词往往导致平庸、类似素材库的视频输出，而具体、充满感官细节的提示词则能生成独特且具有电影感的作品 8。这背后的原因可以追溯到模型的重述字幕训练机制 3。Sora 是从本就细节丰富的文本描述中学习视觉知识的，因此，用户必须提供同等级别的细节，才能激活模型最强大的生成能力。提示词的撰写应像小说家描绘场景一般，聚焦于具体、可见的名词和动词 9。为了帮助没有电影制作背景的用户将创意意图转化为 Sora 能够理解的技术语言，下表提供了一个速查工具，它如同一本“罗塞塔石碑”，连接了创意与技术。表 1：导演词典蓝图电影术语 (Cinematic Term)技术描述 (Technical Description)叙事/情感效果 (Narrative/Emotional Effect)Sora 提示词关键词/短语 (Sora Prompt Keyword/Phrase)推拉变焦 (Dolly Zoom)摄影机向前移动的同时镜头向后变焦，或反之。营造眩晕感、不安感或戏剧性的顿悟时刻。"dolly zoom", "vertigo effect"低调光 (Low-Key Lighting)画面以暗调为主，具有高对比度的阴影。营造神秘、悬疑、紧张的氛围。"low-key lighting", "chiaroscuro shadows", "high contrast"荷兰角 (Dutch Angle)摄影机沿其滚动轴倾斜。制造迷失方向感、心理压迫或不安。"dutch angle shot", "canted frame"黄金时刻 (Golden Hour)日出后或日落前的短暂时间，光线柔和、温暖。营造浪漫、怀旧、平和、温暖的氛围。"golden hour lighting", "soft warm light"斯坦尼康镜头 (Steadicam Shot)使用稳定器拍摄的平滑、连续的运动镜头。创造沉浸感，常用于跟随角色移动。"steadicam shot", "smooth tracking shot"浅景深 (Shallow DOF)焦平面范围很窄，使主体清晰而背景/前景模糊。突出主体，引导观众注意力，营造电影感。"shallow depth of field", "shallow DOF", "f/1.8"变形宽荧幕镜头 (Anamorphic Lens)一种特殊的电影镜头，产生特有的椭圆形焦外光斑和水平镜头眩光。营造经典的、史诗般的电影质感。"anamorphic lens", "cinematic widescreen", "horizontal lens flare"第 3 章：高级技巧：实现叙事控制本章将超越单个镜头的生成，探讨在创作连贯的多场景故事时所面临的挑战，并提供相应的解决方案，包括使用 Storyboard 功能、实现角色一致性以及精细控制音频。3.1 使用 Storyboard 功能进行多场景叙事Storyboard（故事板）是 Sora 内置的强大工具，用于编排包含多个场景的视频，使用户能够从简单的片段创作者转变为真正的叙事者。功能概述：Storyboard 工具允许用户通过在时间轴上排列“标题卡片”（caption cards）来创建多场景视频 12。每张卡片可以包含文本提示、图像或视频，用以定义一个特定的时刻或动作。工作流程详解：在 Sora 编辑器中点击 Storyboard 按钮，进入故事板编辑模式 12。为关键场景创建标题卡片，详细描述该场景的设定、角色和动作 12。将卡片放置在时间轴上，并通过拖动来调整它们之间的间距。关键的时序考量：间距过近：如果将卡片在时间轴上放得太近，Sora 可能会在它们之间生成生硬的“硬切”（hard cuts），缺乏平滑的过渡 12。间距过远：反之，如果卡片之间留出过多的空白，Sora 会尝试“填补空白”，进行即兴创作。这可能导致生成一些用户不希望看到的额外细节，从而失去对叙事的精确控制 14。因此，找到适合故事节奏的“呼吸空间”是成功的关键。局限性：需要注意的是，Sora 的 Storyboard 功能并非传统的逐镜头故事板编辑器。它在界面内缺乏对单个镜头（如特写、全景）的精确控制，并且没有为打印或导出为 PDF 等传统协作格式进行优化 12。3.2 实现角色一致性：Cameo 功能及其他策略在多场景叙事中，保持角色的外观一致性是最大的挑战之一。Sora 提供了内置功能及多种策略来应对这一难题。核心工具：Cameo：Sora 为角色一致性问题提供了名为“Cameo”的内置解决方案 15。个人 Cameo：用户可以通过录制一段简短的（约5秒）包含音频验证的视频，来创建自己的数字分身 15。为了获得最佳效果，建议在多变的光线下录制，使用干净的背景，做出夸张的面部表情，并缓慢转动头部以捕捉更多角度 17。角色 Cameo：此功能允许用户从物体或宠物（非真人）的 3-10 秒视频片段中创建可重复使用的角色 17。在录制时，确保主体清晰可见且完整。使用方法：在提示词中，通过其用户名（例如 @handle）来标记你想要使用的 Cameo。需要注意的是，每个视频最多支持两个 Cameo 同时出现 17。替代策略 1：序贯式提示（Sequential Prompting）：在无法使用 Cameo 的情况下，可以尝试通过高度详细且重复的描述来维持一致性。“序贯式提示技术”指的是，在生成第一个镜头后，为第二个镜头编写提示词，明确指出“使用与前一场景相同的角色，保持其相同的[具体特征，如服装、发型]……” 18。这种方法依赖于模型的短期记忆，其可靠性低于 Cameo。替代策略 2：后期制作工作流：对于专业级的项目，目前最可靠的方法是采用混合工作流：首先在 Sora 中生成基础视频片段，然后在后期制作中使用面部交换（face-swapping）工具（如 Roop 或 DeepFaceLab）来确保角色在所有镜头中都保持完全一致 19。3.3 精通音频：对白、音景与音效Sora 的一个革命性特点是它能够将视频和音频同步生成，而提示词是引导声音设计的核心工具 15。对白提示：为了让模型清晰地区分视觉和听觉指令，建议将对白内容放在视觉描述下方的一个独立区块中 9。保持台词简洁，每句台词的长度最好与视频片段的时长相匹配（通常每行 3-5 秒）9。在多角色场景中，为每个发言者 consistently 标注身份，以帮助模型将台词与正确的角色口型和表情关联起来 9。Sora 的音频同步能力是其一大亮点，能够精准匹配口型与生成的对白 16。环境音与音效提示：描述整体的音景，例如“浓缩咖啡机的嗡嗡声和人们的低语声构成了背景音” 9。指定关键的音效（Foley）来增强真实感，例如“一声清脆的折断声”、“纸板和磁吸扣发出的轻柔的咔哒声” 9。Sora 的这些高级功能共同构成了一个复杂的创作系统。Storyboard 功能的行为——即过多的留白会导致 AI 即兴创作——揭示了其核心设计理念：Sora 不仅仅是一个被动的渲染工具，更是一个主动的创意伙伴 12。这在创作者和 AI 之间形成了一种张力。一方面，Cameo 17 和精确的音频同步 16 提供了前所未有的控制力；另一方面，模型“填补空白”的倾向要求用户要么放弃部分控制权、拥抱即兴创作，要么通过极其精确的时序和序贯式提示来约束它。精通 Sora 的过程，就是学会如何在这种控制与即兴之间取得平衡。尽管 Cameo 功能对于个人内容创作和宠物视频非常强大，但其局限性（角色 Cameo 不支持真人、API 访问受限等）17 以及生成模型固有的可变性意味着，对于专业的叙事作品（例如，一部有虚构主角的短片），完全在模型内部实现角色一致性仍然无法得到保证。因此，后期制作中的面部交换等混合工作流 19 并非权宜之计，而是当前解决此问题的专业标准。这表明，Sora 目前的最佳定位是一个用于生成场景的“虚拟制片厂”，而非一个端到端的电影制作工具。第 4 章：提示词库：分领域大师级实践本节将提供跨越不同领域的实用、带注释的提示词案例。为了清晰起见，所有案例都将采用标准化的分解格式进行分析，展示如何将前几章的理论原则应用于具体创作。4.1 电影与叙事制作核心焦点：营造情绪、氛围，模仿特定电影类型，讲述富有情感的故事。关键技术：大量运用镜头语法、光线提示（如使用“明暗对比法”营造黑色电影风格，或用“黄金时刻”渲染浪漫氛围）以及特定的色彩调色板 10。示例提示词（黑色电影侦探）：一部 1940 年代黑色电影风格的场景，中景镜头，一个疲惫的侦探穿着被雨水浸湿的风衣，站在一盏闪烁的路灯下。高对比度的低调光线在他脸上投下深深的阴影。摄影机缓慢向前推进，聚焦于他沉思的表情，香烟的烟雾袅袅升入潮湿的空气中。背景音是轻柔的雨声和远处的萨克斯风。单色蓝调调色板，带有锐利的高光。叠加胶片颗粒效果。 104.2 广告与商业制作核心焦点：凸显产品吸引力，塑造品牌氛围，传递清晰信息，并针对不同平台（竖屏 vs. 横屏）进行优化。关键技术：使用带时间编码的镜头列表来控制快节奏剪辑，采用干净的布光，利用浅景深来突出产品，并配合清晰的画外音 21。示例提示词（产品开箱）：[宽高比: 16:9, 时长: 12s, 模型: sora-2-pro] 一段电影感的 премиум 无线耳机盒开箱视频，置于极简主义的大理石桌面上。镜头 1 (0-4s): 摄影机缓慢推入，浅景深，柔和的晨光从窗户射入。镜头 2 (4-8s): 俯拍镜头，双手优雅地打开磁吸盒盖，伴有轻柔的咔哒音效。镜头 3 (8-12s): 耳机极限特写，微妙的镜头光晕。画外音 (平静、女声): "静谧，至臻完美。"  214.3 教育与科学可视化核心焦点：清晰、准确、引人入胜地传达信息。关键技术：使用标签、高亮、箭头等视觉辅助元素，并采用简洁的动画风格（如“信息图表风格”、“3D 动画”）。提示词应明确指定清晰的过渡效果，并通常包含画外音脚本 8。示例提示词（光合作用解释器）：信息图表风格的动画，展示光合作用的原理。画面显示一个简单的植物叶片图。箭头指示阳光、二氧化碳和水进入叶片，并出现文字标签“阳光”、“CO2”和“H2O”。随后，叶片释放氧气，并伴有箭头和标签“O2”。布局干净，色彩鲜艳，过渡平滑。背景播放轻快的教育类音乐。 84.4 动画与风格化动态影像核心焦点：模仿特定的艺术风格，从经典手绘到现代 3D 动画。关键技术：成功的关键在于将目标风格解构为其核心视觉元素：线条质量（如粗黑轮廓）、调色板（如柔和的粉彩色调）、上色技巧（如平涂、水彩）、材质纹理和角色比例。示例提示词（吉卜力工作室风格）：吉卜力工作室风格，一个头发上系着红色蝴蝶结的小女孩，在一片广阔的绿色草地上放风筝。手绘感、富有绘画性的水彩背景，角色有柔和的轮廓线。天空是柔和的淡蓝色，点缀着蓬松、圆润的云朵。阳光透过草地洒下。背景播放轻柔的钢琴音乐。远景镜头。 234.5 超现实主义与实验性数字艺术核心焦点：利用 Sora 创造出乎意料、如梦似幻、视觉冲击力强的作品，常用于制作病毒式传播的社交媒体短片。关键技术：将熟悉的物体置于陌生的环境中进行并置，使用抽象概念，并指定超现实的摄影机运动或物理效果 10。“钩子 + 场景 + 转折”（Hook + Scene + Twist）的公式在此类创作中非常有效 25。示例提示词（超现实梦境）：一条照片般逼真的鲸鱼，在绚烂的日落云海中优雅地游动，它的身体反射着橙色和紫色的光芒。下方，一座由破碎镜片构成的城市失重地漂浮着。使用缓慢、空灵的升降镜头，缓缓升起以揭示整个梦境的全貌。违背物理定律。背景是如梦似幻的环境音乐。 10为了让以上示例更具教学价值，下表将对其中一个关键案例进行解构，展示其如何运用第二章所述的原则进行构建。表 2：提示词解构模板（以“黑色电影侦探”为例）组件提示词中的关键词/短语预期效果场景与设定一部 1940 年代黑色电影风格的场景, 闪烁的路灯下, 潮湿的空气中确立了明确的类型（黑色电影）和时代背景，并通过环境细节（闪烁、潮湿）增强了氛围感。主体与角色一个疲惫的侦探, 穿着被雨水浸湿的风衣, 沉思的表情, 香烟的烟雾通过“疲惫”、“沉思”等词汇赋予角色情绪，并通过风衣、香烟等道具强化其经典侦探形象。动作与时序站在, 烟雾袅袅升入动作简单而富有表现力，静态的“站立”与动态的“烟雾”形成对比，营造出一种凝固的时间感。镜头语法中景镜头, 摄影机缓慢向前推进, 聚焦于他沉思的表情“中景”提供了足够的背景信息，而“缓慢推进”则逐步增强了戏剧张力，引导观众的视线聚焦于角色的内心世界。光线与色彩高对比度的低调光线, 投下深深的阴影, 单色蓝调调色板, 锐利的高光这些是黑色电影的核心视觉语言，用于营造神秘、压抑的氛围，并通过光影塑造人物轮廓和内心。音频提示背景音是轻柔的雨声和远处的萨克斯风通过环境音（雨声）和情绪化的音乐（萨克斯风）来完善场景的听觉体验，进一步强化了黑色电影的忧郁基调。风格与质感黑色电影风格, 叠加胶片颗粒效果直接指定了整体美学风格，并通过“胶片颗粒”这一具体技术指标来增强复古感和电影质感。第 5 章：故障排查与精炼：从失误到杰作本章提供了一份实用指南，旨在帮助用户诊断和修复在 Sora 使用过程中遇到的常见问题，将令人沮丧的失败尝试转化为成功的作品。5.1 为何 Sora 会忽略你的指令：偏见、否定与具体性模型偏见问题：Sora 在一个庞大的数据集上进行训练，因此形成了强大的潜在联想。例如，一个关于“中世纪诗人”的提示词很可能会默认生成一个留着胡须的男性形象，因为这是其训练数据中的刻板印象 26。否定性提示的失效：扩散模型普遍不擅长处理否定指令。诸如“不要胡须”或“禁止显示 X”之类的提示词常常被忽略，甚至可能产生相反的效果 26。解决方案：正面强化：与其告诉模型不要做什么，不如明确地指示它要做什么。例如，“一个刮得干干净净的男人，下颚线清晰可见”比“不要胡须”要有效得多 26。解决方案：用具体性对抗偏见：为了克服刻板印象，可以在提示词中加入大量具体的、与偏见相悖的细节 26。使用一张强有力的参考图或 Cameo 是最有效的方法 17。5.2 常见的生成缺陷与失败叙事脱节与动作僵硬：这通常是由过于复杂的提示词（在一个片段中包含过多动作）引起的。研究发现，长度在 120 词以内的提示词表现更佳 27。解决方案：简化指令。每个镜头坚持“一个清晰的摄影机运动”和“一个清晰的主体动作”原则 9。对于包含多个动作的序列，应使用 Storyboard 功能进行编排 12。忽略关键细节（例如，“3个纽扣，不是5个”）：Sora 在处理精细细节时可能会“随心所欲”，进行艺术化的处理 28。解决方案：反复尝试生成。有时，使用一张简单的草图作为参考图像可以帮助引导构图 28。迭代是解决此类问题的关键。系统错误与延迟：用户报告称，生成任务有时会“卡住”，或者用户界面不更新进度 29。解决方案：删除最近失败的生成任务，因为它们可能会堵塞队列。避免在生成过程中取消提示，这可能会导致系统挂起 29。5.3 迭代工作流：使用 Remix 和精炼拥抱迭代：第一次的生成结果很少是最终版本。Sora 的设计初衷就是鼓励用户先生成一个预览，然后在此基础上进行迭代 15。使用 Remix：Remix 功能允许你基于一个已有的生成结果，通过新的提示词对其进行微调，从而在保留满意部分的同时修改不理想之处 7。这比从头开始要高效得多。将 ChatGPT 作为“提示词优化器”：一个被广泛证明有效的工作流程是：首先向像 GPT-4o 这样的语言模型描述你的场景，然后让它为你编写一个详细、结构化的 Sora 提示词 28。这利用了大型语言模型在提示词工程方面的强大能力。一些用户甚至构建了自定义的 GPT，使其扮演“导演”角色，通过对话式交互来构建最终的提示词 20。为了提供一个快速参考的故障排查指南，下表整合了最常见的用户痛点，并提供了清晰、可行的解决方案。表 3：常见提示词陷阱与解决方案问题描述 (The Problem)可能的原因 (Likely Cause)主要解决方案 (Primary Solution)相关资料来源 (Relevant Sources)角色外观在不同镜头间发生变化缺乏一致性锚点（如参考图或 Cameo）；提示词描述不一致。使用 Cameo 功能或在多个镜头中持续使用同一张高清晰度的参考图像。采用序贯式提示技术，明确指示“保持与前一场景相同的角色外观”。[17, 19]Sora 增加了胡须，尽管我明确要求“不要胡须”模型存在关于特定角色类型的强大偏见；扩散模型对否定性指令处理不佳。使用正面强化描述，例如“一个刮得干干净净的男人，面部光滑”。通过提供极其具体的外观细节来覆盖模型的默认偏见。26视频感觉平庸，缺乏明确的风格提示词过于宽泛，缺乏电影化的语言和具体的风格指令。在提示词中加入具体的风格关键词，例如“以 16mm 黑白胶片拍摄，高对比度”、“吉卜力工作室动画风格，水彩背景”。[9, 31]动作混乱或不合逻辑在单个提示词中包含了过多或过于复杂的动作指令。遵循“一个镜头，一个核心动作”的原则。将复杂的动作序列分解到 Storyboard 的不同卡片中。[9, 27]Sora 似乎完全忽略了我的部分提示提示词过长（超过 120 词可能导致信息丢失）；指令之间存在冲突；系统错误。保持提示词简洁有力。检查指令是否存在逻辑矛盾。如遇系统问题，尝试清理失败的生成任务队列。[27, 29]结论：提示词驱动创作的未来本手册系统地剖析了 OpenAI Sora 2 的工作原理、提示词工程方法论、跨领域应用案例以及常见的故障排查技巧。其核心旨在帮助创作者建立一种“导演式思维”，从而将这一强大的 AI 工具的潜力发挥到极致。“导演式思维”的核心：精通 Sora 2 的关键在于从一个被动的许愿者转变为一个主动的导演。这要求创作者学习一套新的技术与电影化语言，用以精确地指挥这个“世界模拟器”。成功不再仅仅依赖于灵光一闪的创意，更取决于将这一创意转化为机器可读、可执行的精确指令的能力。Sora 2 在创意生态中的定位：相较于 Runway、Pika 和 Google Veo 等竞争对手，Sora 的核心优势在于其卓越的电影级真实感、物理模拟能力和强大的叙事潜力 32。然而，它也可能面临生成速度较慢和访问门槛较高的问题 32。对于专业创作者而言，未来的工作流程很可能是一种混合模式：利用 Sora 强大的场景生成能力作为“虚拟制片”环节，再结合传统的后期制作工具进行最终的精修、剪辑和调色，以达到专业级的出品标准 19。创作者角色的演变：Sora 2 这样的工具正在深刻地改变创意工作的本质。未来，内容创作的价值核心将不再是繁重的执行劳动，而是创作者的愿景、品味以及将这种愿景高效翻译给 AI 系统的能力。创作者不会被 AI 取代，而是会演变为更高效的 AI 系统导演。在这个新范式中，最宝贵的技能，是思想的清晰度和沟通的精确性。



{
  "cells": [
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "# Sora 2: Prompting Guide"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "# Crafting a successful video prompt"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "d07e0761",
      "metadata": {},
      "source": [
        "## Before you prompt\n",
        "Think of prompting like briefing a cinematographer who has never seen your storyboard. If you leave out details, they’ll improvise – and you may not get what you envisioned. By being specific about what the “shot” should achieve, you give the model more control and consistency to work with.\n",
        "\n",
        "But leaving some details open can be just as powerful. Giving the model more creative freedom can lead to surprising variations and unexpected, beautiful interpretations. Both approaches are valid: **detailed prompts give you control and consistency, while lighter prompts open space for creative outcomes.** The right balance depends on your goals and the result you’re aiming for.\n",
        "Treat your prompt as a creative wish list, not a contract. Like with ChatGPT, using **the same prompt multiple times will lead to different results** – this is a feature, not a bug. Each generation is a fresh take, and sometimes the second or third option is better. \n",
        "\n",
        "Most importantly, be prepared to iterate. Small changes to camera, lighting, or action can shift the outcome dramatically. Collaborate with the model: you provide direction, and the model delivers creative variations.\n",
        "\n",
        "This isn’t an exact science—think of the guidance below as helpful suggestions we’ve learned from working with the model.\n"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "97ca4e2e",
      "metadata": {},
      "source": [
        "## API Parameters\n",
        "The prompt controls the content of the video, but certain attributes are governed only by API parameters. You cannot request them in prose, they must be set explicitly in your API call:\n",
        "- **model**: `sora-2` or `sora-2-pro`.\n",
        "- **size**: a string in the form {width}x{height}. Supported resolutions are dependent on the model selection:\n",
        "    - sora-2\n",(10秒)
        "        - 1280x720, 720x1280\n",
        "    - sora-2-pro\n",（15秒）
        "        - 1280x720, 720x1280\n",
        "        - 1024x1792, 1792x1024\n",
        "- **seconds**: the clip length, supported values: “10”, “15”. Default value is “15”.\n",
        "\n",
        "These parameters are the video’s container – resolution, duration, and quality will not change based on prose like “make it longer.” Set them explicitly in the API call; your prompt controls everything else (subject, motion, lighting, style)."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "539e44f9",
      "metadata": {},
      "source": [
        "### Video Resolution\n",
        "Video resolution directly influences visual fidelity and motion consistency in Sora. Higher resolutions generate detail, texture, and lighting transitions more accurately, while lower resolutions compress visual information, often introducing softness or artifacts."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "040df975",
      "metadata": {},
      "source": [
        "### Video Length\n",
        "The model generally follows instructions more reliably in shorter clips. For best results, aim for concise shots. If your project allows, you may see better results by stitching together two 4 second clips in editing instead of generating a single 8 second clip."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "7d879cb4",
      "metadata": {},
      "source": [
        "## Prompt anatomy that works\n",
        "A clear prompt describes a shot as if you were sketching it onto a storyboard. State the camera framing, note depth of field, describe the action in beats, and set the lighting and palette. Anchoring your subject with a few distinctive details keeps it recognizable, while a single, plausible action makes the shot easier to follow.\n",
        "\n",
        "Describing multiple shots in a single prompt is also valid if you need to cover a sequence. When you do this, keep each shot block distinct: one camera setup, one subject action, and one lighting recipe at a time. This gives you flexibility to generate short standalone clips or longer, continuous moments, depending on your project. Treat each shot as a creative unit, and you can either stitch them together in an edit or let them play out as a sequence in one go.\n",
        "\n",
        "- Shorter prompts give the model more creative freedom. Expect surprising results. \n",
        "- Longer, more detailed prompts restrict the model's creativity. It will try to follow your guidance, but might not always do so reliably.\n",
        "\n",
        "Here's an example for a short prompt:\n",
        "```text\n",
        "In a 90s documentary-style interview, an old Swedish man sits in a study and says, \"I still remember when I was young.\"\n",
        "```\n",
        "This prompt will likely work well: \n",
        "- `90s documentary` sets the style of the video. The model will choose variables like camera lens, lighting and color grade accordingly.\n",
        "- `an old Swedish man sits in a study` describes subject and setting in minor detail, letting the model take creative liberties in what the person and setting should look like.\n",
        "- `and says, \"I still remember when I was young.\"` describes the dialogue. Sora will likely be able to follow this exactly.\n",
        "\n",
        "This prompt will reliably produce videos that match these requirements. However, it might not match your vision exactly as many details are left open. For example, the prompt does not describe the time of day, weather, outfits, tone, look and age of the character, camera angles, cuts, set design and many other factors. Unless you describe these details, Sora will make them up."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "009d734f",
      "metadata": {},
      "source": [
        "### Going Ultra-Detailed\n",
        "For complex, cinematic shots, you can go beyond the standard prompt structure and specify the look, camera setup, grading, soundscape, and even shot rationale in professional production terms. This is similar to how a director briefs a camera crew or VFX team. Detailed cues for lensing, filtration, lighting, grading, and motion help the model lock onto a very specific aesthetic.\n",
        "\n",
        "For example, you might describe **what the viewer notices first**, the **camera platform and lens**, **lighting direction**, **color palette**, **texture qualities**, **diegetic sound**, and **shot timing**. This approach works well when you want to match real cinematography styles (e.g., IMAX aerials, 35mm handheld, vintage 16mm documentary) or maintain strict continuity across shots.\n",
        "\n",
        "#### Example"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": null,
      "id": "23ab46e0",
      "metadata": {
        "vscode": {
          "languageId": "plaintext"
        }
      },
      "outputs": [],
      "source": [
        "Format & Look\n",
        "Duration 4s; 180° shutter; digital capture emulating 65 mm photochemical contrast; fine grain; subtle halation on speculars; no gate weave.\n",
        "\n",
        "Lenses & Filtration\n",
        "32 mm / 50 mm spherical primes; Black Pro-Mist 1/4; slight CPL rotation to manage glass reflections on train windows.\n",
        "\n",
        "Grade / Palette\n",
        "Highlights: clean morning sunlight with amber lift.\n",
        "Mids: balanced neutrals with slight teal cast in shadows.\n",
        "Blacks: soft, neutral with mild lift for haze retention.\n",
        "\n",
        "Lighting & Atmosphere\n",
        "Natural sunlight from camera left, low angle (07:30 AM).\n",
        "Bounce: 4×4 ultrabounce silver from trackside.\n",
        "Negative fill from opposite wall.\n",
        "Practical: sodium platform lights on dim fade.\n",
        "Atmos: gentle mist; train exhaust drift through light beam.\n",
        "\n",
        "Location & Framing\n",
        "Urban commuter platform, dawn.\n",
        "Foreground: yellow safety line, coffee cup on bench.\n",
        "Midground: waiting passengers silhouetted in haze.\n",
        "Background: arriving train braking to a stop.\n",
        "Avoid signage or corporate branding.\n",
        "\n",
        "Wardrobe / Props / Extras\n",
        "Main subject: mid-30s traveler, navy coat, backpack slung on one shoulder, holding phone loosely at side.\n",
        "Extras: commuters in muted tones; one cyclist pushing bike.\n",
        "Props: paper coffee cup, rolling luggage, LED departure board (generic destinations).\n",
        "\n",
        "Sound\n",
        "Diegetic only: faint rail screech, train brakes hiss, distant announcement muffled (-20 LUFS), low ambient hum.\n",
        "Footsteps and paper rustle; no score or added foley.\n",
        "\n",
        "Optimized Shot List (2 shots / 4 s total)\n",
        "\n",
        "0.00–2.40 — “Arrival Drift” (32 mm, shoulder-mounted slow dolly left)\n",
        "Camera slides past platform signage edge; shallow focus reveals traveler mid-frame looking down tracks. Morning light blooms across lens; train headlights flare softly through mist. Purpose: establish setting and tone, hint anticipation.\n",
        "\n",
        "2.40–4.00 — “Turn and Pause” (50 mm, slow arc in)\n",
        "Cut to tighter over-shoulder arc as train halts; traveler turns slightly toward camera, catching sunlight rim across cheek and phone screen reflection. Eyes flick up toward something unseen. Purpose: create human focal moment with minimal motion.\n",
        "\n",
        "Camera Notes (Why It Reads)\n",
        "Keep eyeline low and close to lens axis for intimacy.\n",
        "Allow micro flares from train glass as aesthetic texture.\n",
        "Preserve subtle handheld imperfection for realism.\n",
        "Do not break silhouette clarity with overexposed flare; retain skin highlight roll-off.\n",
        "\n",
        "Finishing\n",
        "Fine-grain overlay with mild chroma noise for realism; restrained halation on practicals; warm-cool LUT for morning split tone.\n",
        "Mix: prioritize train and ambient detail over footstep transients.\n",
        "Poster frame: traveler mid-turn, golden rim light, arriving train soft-focus in background haze."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "44eda6dd",
      "metadata": {},
      "source": [
        "## Visual cues that steer the look\n",
        "When writing prompts, **style is one of the most powerful levers for guiding the model** toward your desired outcome. Describing the overall aesthetic – for example, *“1970s film,”* *“epic, IMAX-scale scene,”* or *“16mm black-and-white film”* – sets a visual tone that frames all other choices. Establish this style early so the model can carry it through consistently.\n",
        "\n",
        "The same details will read very differently depending on whether you call for a polished Hollywood drama, a handheld smartphone clip, or a grainy vintage commercial. Once the tone is set, layer in specifics with shot, action, and light.\n",
        "\n",
        "Clarity wins. Instead of vague cues like *“a beautiful street,”* write *“wet asphalt, zebra crosswalk, neon sign reflection.”* Instead of *“moves quickly,”* specify *“jogs three steps and stops at the curb.”* Verbs and nouns that point to visible results will always give you a clearer, more consistent output.\n",
        "\n",
        "| **Weak prompt** | **Strong prompt** |\n",
        "| --- | --- |\n",
        "| “A beautiful street at night” | “Wet asphalt, zebra crosswalk, neon signs reflecting in puddles” |\n",
        "| “Person moves quickly” | “Cyclist pedals three times, brakes, and stops at crosswalk” |\n",
        "| “Cinematic look” | “Anamorphic 2.0x lens, shallow DOF, volumetric light” |\n",
        "\n",
        "Camera direction and framing shape how a shot feels. A wide shot from above will emphasize space and context, while a close-up at eye level will focus attention on emotion. Depth of field adds another layer: shallow focus can make a subject stand out against a blurred background, while deep focus keeps both foreground and background sharp. Lighting sets tone just as strongly. A soft, warm key creates something inviting, while a single hard light with cool edges pushes toward drama.\n",
        "\n",
        "When introducing characters, expect some unpredictability—small changes in phrasing can alter identity, pose, or the focus of the scene itself. Keep descriptions consistent across shots, reuse phrasing for continuity, and avoid mixing traits that may compete.\n",
        "\n",
        "**Weak**\n",
        "\n",
        "```text\n",
        "Camera shot: cinematic look\n",
        "```\n",
        "\n",
        "**Strong**\n",
        "```text\n",
        "Camera shot: wide shot, low angle\n",
        "Depth of field: shallow (sharp on subject, blurred background)\n",
        "Lighting + palette: warm backlight with soft rim\n",
        "```\n",
        "\n",
        "Some examples for good framing instructions:\n",
        "- wide establishing shot, eye level \n",
        "- wide shot, tracking left to right with the charge\n",
        "- aerial wide shot, slight downward angle\n",
        "- medium close-up shot, slight angle from behind\n",
        "\n",
        "Some examples for good camera motion instructions:\n",
        "- slowly tilting camera\n",
        "- handheld eng camera"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "ec75c8df",
      "metadata": {},
      "source": [
        "## Control motion and timing\n",
        "Movement is often the hardest part to get right, so keep it simple. Each shot should have one clear camera move and one clear subject action. Actions work best when described in beats or counts – small steps, gestures, or pauses – so they feel grounded in time.\n",
        "\n",
        "“Actor walks across the room” doesn’t give much to work with. A line like “Actor takes four steps to the window, pauses, and pulls the curtain in the final second” makes the timing precise and achievable.\n",
        "\n",
        "**Weak**\n",
        "```text\n",
        "Actor walks across the room.\n",
        "```\n",
        "\n",
        "**Strong**\n",
        "```text\n",
        "Actor takes four steps to the window, pauses, and pulls the curtain in the final second.\n",
        "```"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "0e005a3d",
      "metadata": {},
      "source": [
        "## Lighting and color consistency\n",
        "Light determines mood as much as action or setting. Diffuse light across the frame feels calm and neutral, while a single strong source creates sharp contrast and tension. When you want to cut multiple clips together, keeping lighting logic consistent is what makes the edit seamless.\n",
        "\n",
        "Describe both the quality of the light and the color anchors that reinforce it. Instead of a broad note like “brightly lit room,” specify the mix of sources and tones: “soft window light with a warm lamp fill and a cool edge from the hallway.” Naming three to five colors helps keep the palette stable across shots.\n",
        "\n",
        "**Weak**\n",
        "```text\n",
        "Lighting + palette: brightly lit room\n",
        "```\n",
        "\n",
        "**Strong**\n",
        "```text\n",
        "Lighting + palette: soft window light with warm lamp fill, cool rim from hallway \n",
        "Palette anchors: amber, cream, walnut brown\n",
        "```"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "b1b8ef38",
      "metadata": {},
      "source": [
        "## Use image input for more control\n",
        "For even more fine-grained control over the **composition and style** of a shot, you can use an **image input** as a visual reference. You can use photos, digital artwork or AI generated visuals. This locks in elements like character design, wardrobe, set dressing, or overall aesthetic. The model uses the image as an anchor for the first frame, while your text prompt defines what happens next.\n",
        "\n",
        "**How to use it**\n",
        "\n",
        "Include an image file as the input_reference parameter in your POST /videos request.\n",
        "- The image must match the target video’s resolution (size).\n",
        "- Supported file formats are: `image/jpeg`, `image/png`, and `image/webp`.\n"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "c04620d4",
      "metadata": {},
      "source": [
        "\n",
        "| Input image generated with [OpenAI GPT Image](https://platform.openai.com/docs/guides/image-generation) | Generated video using Sora 2 (converted to GIF) |\n",
        "| :--: | :--: |\n",
        "| ![](https://cdn.openai.com/API/docs/images/sora/sora_woman_skyline_original_2.jpeg)<p><small>[Download this image](https://cdn.openai.com/API/docs/images/sora/woman_skyline_original_720p.jpeg)</small></p> | ![](https://cdn.openai.com/API/docs/images/sora/sora_woman_skyline_video.gif)<p><small>Prompt: _“She turns around and smiles, then slowly walks out of the frame.”_</small></p> |\n",
        "| ![](https://cdn.openai.com/API/docs/images/sora/sora_monster_original_2.jpeg)<p><small>[Download this image](https://cdn.openai.com/API/docs/images/sora/monster_original_720p.jpeg)</small></p> | ![](https://cdn.openai.com/API/docs/images/sora/sora_monster_original.gif) <p><small>Prompt: _“The fridge door opens. A cute, chubby purple monster comes out of it.”_</small></p> |\n",
        "\n",
        "### Experimentation tip\n",
        "\n",
        "If you don’t already have visual references, [OpenAI’s image generation model](https://platform.openai.com/docs/guides/image-generation) is a powerful way to create them.  You can quickly produce environments and scene designs and then pass them into Sora as references. This is a great way to test aesthetics and generate beautiful starting points for your videos."
      ]
    },
    {
      "cell_type": "markdown",
      "id": "d7af0b8a",
      "metadata": {},
      "source": [
        "## Dialogue and Audio\n",
        "Dialogue must be described directly in your prompt. Place it in a <dialogue> block below your prose description so the model clearly distinguishes visual description from spoken lines. Keep lines concise and natural, and try to limit exchanges to a handful of sentences so the timing can match your clip length. For multi-character scenes, label speakers consistently and use alternating turns; this helps the model associate each line with the correct character’s gestures and expressions.\n",
        "\n",
        "You should also think about rhythm and timing: a 4-second shot will usually accommodate one or two short exchanges, while an 8-second clip can support a few more. Long, complex speeches are unlikely to sync well and may break pacing.\n",
        "\n",
        "If your shot is silent, you can still suggest pacing with one small sound, such as “distant traffic hiss” or “a crisp snap.” Think of it as a rhythm cue rather than a full soundtrack.\n",
        "\n",
        "Example prompt with dialogue:\n",
        "\n",
        "```text\n",
        "A cramped, windowless room with walls the color of old ash. A single bare bulb dangles from the ceiling, its light pooling onto the scarred metal table at the center. Two chairs face each other across it. On one side sits the Detective, trench coat draped across the back of his chair, eyes sharp and unblinking. Across from him, the Suspect slouches, cigarette smoke curling lazily toward the ceiling. The silence presses in, broken only by the faint hum of the overhead light.\n",
        "\n",
        "Dialogue:\n",
        "- Detective: \"You’re lying. I can hear it in your silence.\"\n",
        "- Suspect: \"Or maybe I’m just tired of talking.\"\n",
        "- Detective: \"Either way, you’ll talk before the night’s over.\"\n",
        "```\n",
        "\n",
        "Example description of background sound:\n",
        "\n",
        "```text\n",
        "The hum of espresso machines and the murmur of voices form the background.\n",
        "```"
      ]
    },
    {
      "cell_type": "markdown",
      "id": "a54a3522",
      "metadata": {},
      "source": [
        "## Iterate with the remix functionality\n",
        "Remix is for nudging, not gambling. Use it to make controlled changes – one at a time – and say what you’re changing: “same shot, switch to 85 mm,” or “same lighting, new palette: teal, sand, rust.” When a result is close, pin it as a reference and describe only the tweak. That way, everything that already works stays locked.\n",
        "\n",
        "If a shot keeps misfiring, strip it back: freeze the camera, simplify the action, clear the background. Once it works, layer additional complexity step by step.\n",
        "\n",
        "| Original Video | Remix Generated Video |\n",
        "| --- | --- |\n",
        "| ![Original Video 1](https://cdn.openai.com/API/docs/images/sora/sora_monster_original.gif)<p><small>Original Video</small></p> | ![Remixed Video 1](https://cdn.openai.com/API/docs/images/sora/sora_monster_orange.gif)<p><small>_Prompt: “Change the color of the monster to orange”_</small></p> |\n",
        "| ![Original Video 1](https://cdn.openai.com/API/docs/images/sora/sora_monster_original.gif)<p><small>Original Video</small></p> | ![Remixed Video 2](https://cdn.openai.com/API/docs/images/sora/sora_monster_2monsters.gif)<p><small>_Prompt: “A second monster comes out right after”_</small></p> |"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "# Prompt Templates and Examples"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "## Prompt Structure\n",
        "One effective way to write prompts is to separate the different kinds of information you want the model to use. This is **not a one-size-fits-all recipe for success**, but it gives you a clear framework and makes it easier to be consistent. Not every detail needs to be included – if something doesn’t matter for the shot, you can leave it out.\n",
        "\n",
        "In fact, **leaving certain elements open-ended will encourage the model to be more creative**. The less tightly you specify every visual choice, the more room the model has to interpret and surprise you with unexpected but often beautiful variations. Highly descriptive prompts yield more consistent, controlled results, while lighter prompts can unlock diverse outcomes that feel fresh and imaginative.\n",
        "Descriptive Prompt Template:\n",
        "\n",
        "```text\n",
        "[Prose scene description in plain language. Describe characters, costumes, scenery, weather and other details. Be as descriptive to generate a video that matches your vision.]\n",
        "\n",
        "Cinematography:\n",
        "Camera shot: [framing and angle, e.g. wide establishing shot, eye level]\n",
        "Mood: [overall tone, e.g. cinematic and tense, playful and suspenseful, luxurious anticipation]\n",
        "\n",
        "Actions:\n",
        "- [Action 1: a clear, specific beat or gesture]\n",
        "- [Action 2: another distinct beat within the clip]\n",
        "- [Action 3: another action or dialogue line]\n",
        "\n",
        "Dialogue:\n",
        "[If the shot has dialogue, add short natural lines here or as part of the actions list. Keep them brief so they match the clip length.]\n",
        "```"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "## Prompt Examples\n",
        "\n",
        "### Example 1\n",
        "```text\n",
        "Style: Hand-painted 2D/3D hybrid animation with soft brush textures, warm tungsten lighting, and a tactile, stop-motion feel. The aesthetic evokes mid-2000s storybook animation — cozy, imperfect, full of mechanical charm. Subtle watercolor wash and painterly textures; warm–cool balance in grade; filmic motion blur for animated realism.\n",
        "\n",
        "Inside a cluttered workshop, shelves overflow with gears, bolts, and yellowing blueprints. At the center, a small round robot sits on a wooden bench, its dented body patched with mismatched plates and old paint layers. Its large glowing eyes flicker pale blue as it fiddles nervously with a humming light bulb. The air hums with quiet mechanical whirs, rain patters on the window, and the clock ticks steadily in the background.\n",
        "\n",
        "Cinematography:\n",
        "Camera: medium close-up, slow push-in with gentle parallax from hanging tools\n",
        "Lens: 35 mm virtual lens; shallow depth of field to soften background clutter\n",
        "Lighting: warm key from overhead practical; cool spill from window for contrast\n",
        "Mood: gentle, whimsical, a touch of suspense\n",
        "\n",
        "Actions:\n",
        "- The robot taps the bulb; sparks crackle.\n",
        "- It flinches, dropping the bulb, eyes widening.\n",
        "- The bulb tumbles in slow motion; it catches it just in time.\n",
        "- A puff of steam escapes its chest — relief and pride.\n",
        "- Robot says quietly: \"Almost lost it… but I got it!\"\n",
        "\n",
        "Background Sound:\n",
        "Rain, ticking clock, soft mechanical hum, faint bulb sizzle.\n",
        "```\n",
        "\n",
        "### Example 2\n",
        "```text\n",
        "Style: 1970s romantic drama, shot on 35 mm film with natural flares, soft focus, and warm halation. Slight gate weave and handheld micro-shake evoke vintage intimacy. Warm Kodak-inspired grade; light halation on bulbs; film grain and soft vignette for period authenticity.\n",
        "\n",
        "At golden hour, a brick tenement rooftop transforms into a small stage. Laundry lines strung with white sheets sway in the wind, catching the last rays of sunlight. Strings of mismatched fairy bulbs hum faintly overhead. A young woman in a flowing red silk dress dances barefoot, curls glowing in the fading light. Her partner — sleeves rolled, suspenders loose — claps along, his smile wide and unguarded. Below, the city hums with car horns, subway tremors, and distant laughter.\n",
        "\n",
        "Cinematography:\n",
        "Camera: medium-wide shot, slow dolly-in from eye level\n",
        "Lens: 40 mm spherical; shallow focus to isolate the couple from skyline\n",
        "Lighting: golden natural key with tungsten bounce; edge from fairy bulbs\n",
        "Mood: nostalgic, tender, cinematic\n",
        "\n",
        "Actions:\n",
        "- She spins; her dress flares, catching sunlight.\n",
        "- Woman (laughing): \"See? Even the city dances with us tonight.\"\n",
        "- He steps in, catches her hand, and dips her into shadow.\n",
        "- Man (smiling): \"Only because you lead.\"\n",
        "- Sheets drift across frame, briefly veiling the skyline before parting again.\n",
        "\n",
        "Background Sound:\n",
        "Natural ambience only: faint wind, fabric flutter, street noise, muffled music. No added score.\n",
        "\n",
        "``` "
      ]
    }
  ],
  "metadata": {
    "kernelspec": {
      "display_name": "Python 3",
      "language": "python",
      "name": "python3"
    },
    "language_info": {
      "name": "python",
      "version": "3"
    }
  },
  "nbformat": 4,
  "nbformat_minor": 5
}



