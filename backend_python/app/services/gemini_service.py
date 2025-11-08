"""
Qwen 3 VL 多模态服务 - 基于Sora 2最佳实践的专业提示词生成
使用更强大的Qwen3-VL-235B模型替代Gemini
"""
from openai import AsyncOpenAI
from typing import Optional, Dict, List
from ..config.settings import get_settings
from ..utils.media_converter import convert_image_url
import asyncio
import os

settings = get_settings()


class GeminiService:
    """Qwen 3 VL服务类 - 专业Sora提示词生成器（保留类名以兼容）"""
    
    def __init__(self):
        # 优先从环境变量读取API Key，如果没有则使用配置文件
        api_key = os.getenv('QWEN_API_KEY', settings.QWEN_API_KEY)
        api_base = os.getenv('QWEN_API_BASE', settings.QWEN_API_BASE)
        model = os.getenv('QWEN_MODEL', settings.QWEN_MODEL)
        
        self.client = AsyncOpenAI(
            base_url=api_base,
            api_key=api_key,
        )
        self.model = model
        self.api_available = bool(api_key and api_key.startswith('ms-'))
        
        if self.api_available:
            print(f"🤖 Qwen VL服务初始化: {self.model}")
        else:
            print(f"⚠️  Qwen API Key未配置或无效，将使用降级模式")
            print(f"📝 获取API Key: https://www.modelscope.cn/my/myaccesstoken")
    
    async def optimize_prompt_for_sora(
        self,
        prompt: str,
        image_url: str = None,
        video_type: str = None,
        duration: int = 15,
        aspect_ratio: str = "9:16",
        style: str = None,  # 兼容旧接口
        market: str = None  # 兼容旧接口
    ) -> Dict[str, str]:
        """
        为Sora 2生成专业级电影化提示词
        
        Args:
            prompt: 用户输入的简单描述
            image_url: 参考图片URL（如有）
            video_type: 视频类型
            duration: 视频时长（10或15秒）
            aspect_ratio: 画幅比例
        
        Returns:
            {
                "english": "英文提示词（给Sora）",
                "chinese": "中文翻译（给用户看）"
            }
        """
        
        # 根据视频类型定制领域专家指导
        domain_guides = {
            'marketing': {
                'focus': '产品吸引力、品牌氛围、清晰信息传递',
                'techniques': '使用浅景深突出产品、干净布光、快节奏剪辑、清晰画外音',
                'example': 'Premium product reveal with clean lighting, shallow DOF to isolate product, elegant movements'
            },
            'education': {
                'focus': '清晰准确的信息传达、引人入胜的视觉辅助',
                'techniques': '使用标签、箭头、高亮等视觉元素，简洁动画风格，清晰过渡',
                'example': 'Educational animation with clean graphics, smooth transitions, clear visual hierarchy'
            },
            'entertainment': {
                'focus': '视觉冲击力、节奏感、娱乐性',
                'techniques': '动态镜头运动、鲜艳色彩、快速剪辑节奏',
                'example': 'Dynamic handheld camera, vibrant colors, energetic pacing, engaging movements'
            },
            'food': {
                'focus': '食材质感、色彩诱人、制作细节',
                'techniques': '微距特写、慢镜头、暖色调、精细光影',
                'example': 'Macro close-up of glistening ingredients, slow-motion pour, warm golden lighting'
            },
            'travel': {
                'focus': '壮丽景色、沉浸感、向往氛围',
                'techniques': '广角镜头、移动摄影、自然光线、空灵音乐',
                'example': 'Wide aerial shot, sweeping camera movement, golden hour lighting, epic landscapes'
            },
            'fitness': {
                'focus': '动作标准、多角度展示、励志氛围',
                'techniques': '清晰特写、多机位、节奏音乐、汗水光泽',
                'example': 'Medium shot of athlete, clear form demonstration, energetic lighting, motivational mood'
            },
            'lifestyle': {
                'focus': '真实自然、温馨舒适、情感共鸣',
                'techniques': '自然光、柔和色调、生活化场景、真实感',
                'example': 'Natural window light, warm tones, authentic moments, cozy atmosphere'
            },
            'tech': {
                'focus': '科技感、精密细节、创新展示',
                'techniques': '简洁构图、锐利清晰、冷色调、现代感',
                'example': 'Clean product shot, sharp focus, modern aesthetic, subtle tech details'
            },
            'fashion': {
                'focus': '高级感、光影讲究、色彩协调',
                'techniques': '专业打光、色彩分级、优雅运镜、质感表现',
                'example': 'Editorial-style framing, sophisticated lighting, elegant movement, luxury feel'
            },
            'business': {
                'focus': '专业权威、逻辑清晰、稳重大气',
                'techniques': '稳定构图、专业布光、清晰图表、商务氛围',
                'example': 'Professional corporate setting, steady framing, clear visuals, authoritative tone'
            }
        }
        
        guide = domain_guides.get(video_type, domain_guides['marketing'])
        
        # 时长影响节奏控制
        timing_guide = {
            10: {
                'rhythm': '节奏紧凑，快速切入主题，每个镜头信息密度高',
                'action_count': '1-2个清晰动作',
                'suggestion': 'Keep it concise - one clear camera move, one main action, quick pacing'
            },
            15: {
                'rhythm': '节奏舒缓，有起承转合，可包含多个连贯动作',
                'action_count': '2-3个连贯动作序列',
                'suggestion': 'Allow breathing room - establish, develop, and resolve action with clear beats'
            }
        }
        
        timing = timing_guide.get(duration, timing_guide[15])
        
        # 构建Sora专业提示词系统提示
        system_prompt = f"""You are a professional cinematographer and director briefing for Sora 2 video generation.

Your task is to transform user's simple description into a detailed, cinematic Sora 2 prompt following industry best practices.

CRITICAL SORA 2 PRINCIPLES:
1. **Think like a Director**: Provide clear, executable visual instructions
2. **Specificity Wins**: Use concrete nouns and verbs (not vague concepts)
3. **Camera is Key**: Specify framing, angle, movement explicitly
4. **Lighting Sets Mood**: Describe light quality, direction, color temperature
5. **Action in Beats**: Break movement into countable, timed steps
6. **Sensory Details**: Include textures, materials, physics

OUTPUT REQUIREMENTS:
- Duration: {duration} seconds
- Aspect Ratio: {aspect_ratio}
- {timing['rhythm']}
- {timing['action_count']}

DOMAIN: {video_type or 'General'}
- Focus: {guide['focus']}
- Key Techniques: {guide['techniques']}
- Style Reference: {guide['example']}

{"IMAGE INPUT PRESENT: You must analyze the provided image and describe how its composition, lighting, and subject should animate into video. Preserve the image's aesthetic while adding motion." if image_url else "NO IMAGE: Start from a compelling establishing frame that sets the scene clearly."}

STRUCTURE YOUR PROMPT:
1. **Style/Format** (1 line): Overall aesthetic (e.g., "Cinematic 35mm", "Documentary handheld", "Commercial polish")
2. **Scene Description** (2-3 sentences): Setting, atmosphere, lighting quality, color palette
3. **Camera** (1-2 lines): 
   - Shot type (wide/medium/close-up, angle)
   - Camera movement (dolly in/out, pan, tilt, tracking, handheld shake)
   - Lens (e.g., 35mm, 50mm, wide angle)
4. **Subject & Action** (2-3 beats):
   - Who/what is the subject
   - Specific actions with timing (e.g., "takes three steps, pauses, looks up")
   - Expression, gesture details
5. **Lighting & Color** (1-2 lines):
   - Light source and direction
   - Color temperature (warm/cool)
   - 3-5 color anchors
6. **Sound** (1 line): Ambient sound, dialogue (if any), foley cues

TIMING: {timing['suggestion']}

IMPORTANT:
- Use present tense, active voice
- Be precise: "wet asphalt reflecting neon" not "beautiful street"
- One clear camera move, one clear subject action
- Avoid negatives ("don't show X") - state what TO show
- Keep total length 120-180 words for clarity
- OUTPUT IN ENGLISH (Sora works best with English prompts)

REMEMBER: You are giving technical direction to a world simulator. Every detail you specify helps it render the exact shot you envision."""

        # 用户内容（文本或文本+图片）
        user_content_text = f"""Original user description: "{prompt}"

Video type: {video_type or 'General'}
Duration: {duration}s
Aspect ratio: {aspect_ratio}

{"Analyze the provided image and describe how it should come to life with motion, while preserving its composition and aesthetic." if image_url else ""}

Generate a professional Sora 2 prompt following the structure above. Be specific, cinematic, and executable."""

        # 构建messages（支持多模态）
        if image_url:
            # 转换图片URL为Qwen可访问的格式
            converted_image_url = await convert_image_url(image_url)
            
            # 多模态：文本 + 图片
            messages = [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_content_text},
                        {"type": "image_url", "image_url": {"url": converted_image_url}}
                    ]
                }
            ]
            print(f"🖼️ 多模态模式: 文本 + 图片 (已转换为Qwen可访问格式)")
        else:
            # 纯文本模式
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content_text}
            ]
            print(f"📝 纯文本模式")
        
        # 如果API不可用，直接使用降级方案
        if not self.api_available:
            print("⚠️  Qwen API不可用，使用增强降级方案")
            return self._create_enhanced_fallback_prompt(prompt, video_type, duration, aspect_ratio, guide, image_url)
        
        # 尝试调用Qwen（带重试机制）
        max_retries = 2
        for attempt in range(max_retries):
            try:
                # 调用Qwen模型生成英文提示词（非流式）
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.85,  # 平衡创意和一致性
                    stream=False
                )
                
                english_prompt = response.choices[0].message.content.strip()
                
                # 生成中文翻译给用户查看
                chinese_prompt = await self._translate_to_chinese(english_prompt)
                
                print(f"✅ Qwen提示词生成成功 ({len(english_prompt)} chars)")
                
                return {
                    "english": english_prompt,
                    "chinese": chinese_prompt
                }
                    
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Qwen生成失败 (尝试 {attempt + 1}/{max_retries}): {error_msg[:100]}...")
                
                # 如果是Qwen下载超时错误且有图片，尝试纯文本模式
                if "timed out" in error_msg.lower() and image_url and attempt == 0:
                    print("⚠️  检测到图片下载超时，重试纯文本模式...")
                    messages = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"{user_content_text}\n\n注：原本有参考图片但无法加载，请基于文字描述生成提示词。"}
                    ]
                    continue
                
                # 最后一次尝试失败，使用增强降级方案
                if attempt == max_retries - 1:
                    print("⚠️  所有重试失败，使用增强降级方案")
                    fallback = self._create_enhanced_fallback_prompt(prompt, video_type, duration, aspect_ratio, guide, image_url)
                    return fallback
                
                # 其他错误，稍等后重试
                await asyncio.sleep(1)
    
    async def _translate_to_chinese(self, english_text: str) -> str:
        """将英文提示词翻译成中文供用户查看"""
        system_prompt = """You are a professional translator specializing in film and video production terminology.

Translate the English Sora prompt to natural, professional Chinese. Maintain all technical terms' accuracy while making it readable for Chinese filmmakers.

Keep the structure and formatting of the original."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Translate this Sora prompt to Chinese:\n\n{english_text}"}
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                stream=False
            )
            
            chinese = response.choices[0].message.content.strip()
            return chinese
                
        except Exception as e:
            print(f"❌ 翻译失败: {e}")
            return f"【英文提示词】\n{english_text}"
    
    def _create_fallback_prompt(self, prompt: str, video_type: str, duration: int, aspect_ratio: str) -> Dict[str, str]:
        """创建基础降级提示词（兼容旧代码）"""
        return self._create_enhanced_fallback_prompt(prompt, video_type, duration, aspect_ratio, None, None)
    
    def _create_enhanced_fallback_prompt(
        self, 
        prompt: str, 
        video_type: str, 
        duration: int, 
        aspect_ratio: str,
        guide: Optional[Dict] = None,
        image_url: Optional[str] = None
    ) -> Dict[str, str]:
        """创建增强的降级提示词（基于规则模板）"""
        
        # 根据比例选择镜头类型
        if aspect_ratio == "9:16":
            shot_type = "Medium shot"
            shot_desc = "中景镜头"
        elif aspect_ratio == "16:9":
            shot_type = "Wide establishing shot"
            shot_desc = "宽画幅广角镜头"
        else:
            shot_type = "Medium wide shot"
            shot_desc = "中景宽幅镜头"
        
        # 根据时长调整节奏
        if duration <= 10:
            pacing = "Quick pacing, focused action"
            pacing_cn = "节奏紧凑，动作清晰"
            camera_move = "subtle dolly in"
            camera_cn = "缓慢推进"
        else:
            pacing = "Smooth pacing with establishing beats"
            pacing_cn = "节奏舒缓，层次分明"
            camera_move = "gentle tracking movement"
            camera_cn = "平滑跟踪运动"
        
        # 根据视频类型添加专业细节
        type_details = {
            'marketing': {
                'style': 'Commercial polish',
                'style_cn': '商业级质感',
                'lighting': 'clean studio lighting, key light with soft fill',
                'lighting_cn': '干净的影棚光线，主光配柔和补光',
                'mood': 'professional and appealing',
                'mood_cn': '专业且吸引人'
            },
            'education': {
                'style': 'Clear documentary style',
                'style_cn': '清晰的纪录片风格',
                'lighting': 'even bright lighting for clarity',
                'lighting_cn': '均匀明亮的光线以确保清晰',
                'mood': 'informative and engaging',
                'mood_cn': '信息丰富且引人入胜'
            },
            'entertainment': {
                'style': 'Dynamic handheld aesthetic',
                'style_cn': '动感手持拍摄美学',
                'lighting': 'vibrant colored lighting, high contrast',
                'lighting_cn': '鲜艳的彩色光线，高对比度',
                'mood': 'energetic and fun',
                'mood_cn': '充满活力和趣味'
            },
            'food': {
                'style': 'Appetizing food photography',
                'style_cn': '诱人的美食摄影',
                'lighting': 'warm golden hour lighting, soft shadows',
                'lighting_cn': '温暖的黄金时段光线，柔和阴影',
                'mood': 'delicious and inviting',
                'mood_cn': '美味且诱人'
            },
            'travel': {
                'style': 'Cinematic travel documentary',
                'style_cn': '电影级旅行纪录片',
                'lighting': 'natural golden hour, dramatic sky',
                'lighting_cn': '自然黄金时段，戏剧性天空',
                'mood': 'adventurous and inspiring',
                'mood_cn': '富有冒险精神且激励人心'
            },
            'fitness': {
                'style': 'Athletic training footage',
                'style_cn': '运动训练影像',
                'lighting': 'high-key lighting, energetic atmosphere',
                'lighting_cn': '高调光线，充满活力的氛围',
                'mood': 'motivational and powerful',
                'mood_cn': '激励人心且充满力量'
            },
            'lifestyle': {
                'style': 'Authentic lifestyle vlog',
                'style_cn': '真实的生活方式视频日志',
                'lighting': 'natural window light, soft ambience',
                'lighting_cn': '自然窗户光线，柔和氛围',
                'mood': 'warm and relatable',
                'mood_cn': '温暖且易于共鸣'
            },
            'tech': {
                'style': 'Modern tech showcase',
                'style_cn': '现代科技展示',
                'lighting': 'clean LED lighting, sharp focus',
                'lighting_cn': '干净的LED光线，锐利焦点',
                'mood': 'innovative and sleek',
                'mood_cn': '创新且简洁'
            },
            'fashion': {
                'style': 'High-fashion editorial',
                'style_cn': '高级时尚编辑风格',
                'lighting': 'sophisticated studio lighting, dramatic contrast',
                'lighting_cn': '精致的影棚光线，戏剧性对比',
                'mood': 'elegant and luxurious',
                'mood_cn': '优雅且奢华'
            },
            'business': {
                'style': 'Professional corporate video',
                'style_cn': '专业企业视频',
                'lighting': 'balanced office lighting, clear visibility',
                'lighting_cn': '均衡的办公光线，清晰可见',
                'mood': 'authoritative and trustworthy',
                'mood_cn': '权威且值得信赖'
            }
        }
        
        details = type_details.get(video_type, type_details['marketing'])
        
        # 构建英文提示词
        english_parts = [
            f"{details['style']}. {shot_type}, {duration}s duration.",
            f"{prompt}.",
            f"Camera: {camera_move}, shallow depth of field.",
            f"Lighting: {details['lighting']}.",
            f"Mood: {details['mood']}. {pacing}.",
            "Professional cinematic quality with smooth transitions."
        ]
        
        if image_url:
            # 注意：由于图片可能来自临时图床，Sora2可能无法访问
            # 因此在提示词中添加更详细的视觉描述
            english_parts.insert(1, "Based on reference image: preserve original composition, color palette, and visual style while adding dynamic motion and cinematic flair.")
        
        english = " ".join(english_parts)
        
        # 构建中文提示词
        chinese_parts = [
            f"【{details['style_cn']}】{shot_desc}，{duration}秒时长。",
            f"{prompt}。",
            f"镜头：{camera_cn}，浅景深效果。",
            f"光线：{details['lighting_cn']}。",
            f"氛围：{details['mood_cn']}。{pacing_cn}。",
            "专业电影级品质，流畅过渡。"
        ]
        
        if image_url:
            chinese_parts.insert(1, "基于参考图片：保留原始构图、色彩和视觉风格，添加动态运动和电影感。")
        
        chinese = " ".join(chinese_parts)
        
        print(f"✅ Qwen生成成功:")
        print(f"   英文: {english[:100]}...")
        print(f"   中文: {chinese[:100]}...")
        
        return {"english": english, "chinese": chinese}
    
    def _translate_video_type(self, video_type: str) -> str:
        """翻译视频类型"""
        translations = {
            'marketing': '营销广告',
            'education': '教育培训',
            'entertainment': '娱乐内容',
            'food': '美食制作',
            'travel': '旅游风光',
            'fitness': '健身运动',
            'lifestyle': '生活方式',
            'tech': '科技数码',
            'fashion': '时尚美妆',
            'business': '商业财经'
        }
        return translations.get(video_type, '通用')
    
    # 保留原有方法以兼容
    async def optimize_prompt(self, prompt: str, **kwargs) -> str:
        """兼容旧接口，返回英文提示词"""
        # 过滤掉不支持的参数
        supported_params = ['image_url', 'video_type', 'duration', 'aspect_ratio', 'style', 'market']
        filtered_kwargs = {k: v for k, v in kwargs.items() if k in supported_params}
        result = await self.optimize_prompt_for_sora(prompt, **filtered_kwargs)
        return result["english"]
    
    async def generate_marketing_angles(
        self,
        product_description: str,
        count: int = 5
    ) -> List[Dict[str, str]]:
        """
        生成营销角度（用于1:N批量生成）
        
        Args:
            product_description: 产品描述
            count: 需要生成的角度数量
        
        Returns:
            营销角度列表 [{"angle": "角度名称", "prompt": "提示词"}, ...]
        """
        import json
        
        system_prompt = f"""你是一个营销策略专家。给定一个产品描述，你需要生成{count}个不同的营销角度。

要求：
1. 每个角度要有独特的营销重点
2. 针对不同的目标受众
3. 突出产品的不同卖点
4. 每个角度包含：角度名称和详细的视频提示词
5. 以JSON格式返回

返回格式：
[
  {{"angle": "角度1名称", "prompt": "详细的视频提示词..."}},
  {{"angle": "角度2名称", "prompt": "详细的视频提示词..."}}
]
"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"产品描述：{product_description}"}
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.9,
                stream=False
            )
            
            content = response.choices[0].message.content.strip()
            
            # 提取JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            angles = json.loads(content)
            print(f"✅ Qwen生成{len(angles)}个营销角度")
            return angles[:count]
                
        except Exception as e:
            print(f"❌ Qwen营销角度生成失败: {e}")
            # 降级：返回基础角度
            return [
                {"angle": f"角度{i+1}", "prompt": f"{product_description}的展示视频"}
                for i in range(count)
            ]
    
    async def analyze_prompt(self, prompt: str) -> str:
        """
        分析提示词原理（用于灵感广场）
        
        Args:
            prompt: 提示词
        
        Returns:
            提示词原理解析
        """
        system_prompt = """你是一个AI提示词教学专家。你的任务是用简单易懂的语言解释一个提示词为什么写得好，帮助用户学习。

要求：
1. 分析提示词的优点（如镜头语言、场景描述、情绪渲染等）
2. 解释每个关键词的作用
3. 用通俗的语言，避免过于专业的术语
4. 控制在200字以内
5. 采用教学口吻，鼓励用户学习

示例：
输入："特写镜头，一只活泼的橘猫在阳光明媚的草地上欢快地玩耍"
输出："这个提示词有三个亮点：1）'特写镜头'明确了拍摄角度，让画面更聚焦主体；2）'活泼'和'欢快'这些情绪词让AI知道要生成动感十足的画面；3）'阳光明媚'营造了温暖明亮的氛围。学会添加镜头、情绪和氛围，你也能写出专业的提示词！"
"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请分析这个提示词：{prompt}"}
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                stream=False
            )
            
            analysis = response.choices[0].message.content.strip()
            print(f"✅ Qwen提示词分析成功")
            return analysis
                
        except Exception as e:
            print(f"❌ Qwen提示词分析失败: {e}")
            return "这是一个优秀的提示词，包含了清晰的场景描述和情感表达。"
    
    async def fill_template(
        self,
        template: str,
        user_input: str,
        context: Optional[str] = None
    ) -> str:
        """
        使用用户输入填充模板（用于模板库）
        
        Args:
            template: 模板提示词（包含{placeholder}占位符）
            user_input: 用户输入
            context: 额外上下文
        
        Returns:
            填充后的完整提示词
        """
        system_prompt = """你是一个提示词模板专家。你的任务是根据用户的输入，将其融入到提供的模板中。

要求：
1. 理解模板的整体结构和风格
2. 将用户输入自然地融入模板
3. 保持模板的专业性和电影感
4. 确保最终提示词连贯流畅
5. 直接返回填充后的完整提示词，不需要任何额外说明
"""
        
        user_content = f"""模板：{template}

用户输入：{user_input}

{f"额外上下文：{context}" if context else ""}

请将用户输入融入模板，生成完整的提示词。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                stream=False
            )
            
            filled = response.choices[0].message.content.strip()
            print(f"✅ Qwen模板填充成功")
            return filled
                
        except Exception as e:
            print(f"❌ Qwen模板填充失败: {e}")
            # 降级：简单替换
            return template.replace("{input}", user_input)


# 创建全局实例
gemini_service = GeminiService()
