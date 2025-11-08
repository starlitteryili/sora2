"""
Gemini 2.5服务 - 提示词优化
"""
import httpx
import json
from typing import Optional, Dict, List
from ..config.settings import get_settings

settings = get_settings()


class GeminiService:
    """Gemini 2.5服务类"""
    
    def __init__(self):
        self.api_url = "https://grsai.dakka.com.cn/v1/chat/completions"
        self.api_key = settings.SORA_API_KEY
    
    async def optimize_prompt_for_sora(
        self,
        prompt: str,
        image_url: str = None,
        context: str = None,
        video_type: str = None,
        duration: int = 15,
        style: str = None,
        market: str = None,
        aspect_ratio: str = "9:16"
    ) -> str:
        """
        优化提示词 - 根据视频类型、时长、风格、市场等综合生成
        
        Args:
            prompt: 原始提示词
            image_url: 参考图片URL（可选）
            context: 额外上下文（可选）
            video_type: 视频类型（marketing, education, entertainment等）
            duration: 视频时长（秒）
            style: 视频风格（cinematic, documentary, casual等）
            market: 目标市场（中国、国际、特定行业等）
        
        Returns:
            优化后的提示词
        """
        # 根据视频类型定制系统提示词
        type_instructions = {
            'marketing': '营销广告风格：突出产品卖点，使用吸引眼球的视觉元素，节奏明快，情绪积极向上',
            'education': '教育培训风格：清晰易懂的画面，循序渐进的展示，专业但不枯燥，适合学习记忆',
            'entertainment': '娱乐内容风格：轻松活泼，趣味性强，节奏紧凑，视觉冲击力强',
            'food': '美食制作风格：特写展示食材质感，色彩鲜艳诱人，慢镜头捕捉细节，温馨美味氛围',
            'travel': '旅游风光风格：广角展现壮丽景色，自然光线，移动镜头营造沉浸感，唯美浪漫',
            'fitness': '健身运动风格：动作标准清晰，多角度展示，节奏感强，励志激昂氛围',
            'lifestyle': '生活方式风格：自然真实，温馨舒适，细节丰富，情感共鸣',
            'tech': '科技数码风格：现代简洁，科技感强，细节突出，专业可信',
            'fashion': '时尚美妆风格：高级感，光影讲究，色彩协调，优雅精致',
            'business': '商业财经风格：专业权威，逻辑清晰，稳重大气，数据可视化'
        }
        
        # 根据时长调整节奏
        duration_hint = ""
        if duration <= 10:
            duration_hint = "视频时长较短，要求节奏紧凑，快速切入主题，每个镜头信息密度高"
        elif duration <= 20:
            duration_hint = "视频时长适中，节奏平稳，有起承转合，重点突出"
        else:
            duration_hint = "视频时长较长，可以展开叙事，包含多个场景转换，节奏有张有弛"
        
        # 风格指导
        style_guide = ""
        if style:
            style_hints = {
                'cinematic': '电影级画质：使用宽画幅，景深效果，专业打光，色彩分级明显',
                'documentary': '纪实风格：真实自然，手持镜头感，生活化场景，朴实无华',
                'casual': '随性风格：轻松自然，第一视角，生活化语言，亲切友好',
                'professional': '专业风格：稳定构图，精准打光，严谨细致，商业质感',
                'artistic': '艺术风格：创意构图，色彩表现力，意境营造，视觉冲击'
            }
            style_guide = style_hints.get(style, '')
        
        # 市场定制
        market_guide = ""
        if market:
            if market == '中国':
                market_guide = "符合中国审美：色彩温暖，情感细腻，注重人情味和文化内涵"
            elif market == '国际':
                market_guide = "国际化风格：简洁现代，文化包容，避免过度本土化元素"
        
        system_prompt = f"""你是一个专业的AI视频生成提示词优化专家。你的任务是将用户的描述转化为详细、专业的视频生成提示词。

**优化要求：**
1. **镜头语言**：添加具体的镜头类型（特写/中景/远景/航拍/跟随等）和运动方式（推拉摇移跟）
2. **场景细节**：描述光线（自然光/逆光/黄金时刻）、氛围、色彩、背景、环境
3. **动作描述**：主体的动作要生动具体，有节奏感和情绪
4. **情感氛围**：传达明确的情绪和氛围（温馨/激昂/宁静/紧张等）
5. **视觉风格**：使用专业的电影术语和视觉描述
6. **时长适配**：{duration_hint}

**视频类型**：{type_instructions.get(video_type, '通用风格：画面清晰，叙事流畅，视觉吸引力强')}

{f"**视觉风格**：{style_guide}" if style_guide else ""}

{f"**市场定位**：{market_guide}" if market_guide else ""}

**输出规范：**
- 长度控制在150-200字
- 只返回优化后的提示词，不要任何解释说明
- 提示词要流畅自然，不要生硬堆砌关键词

**示例：**
输入："一只猫在草地上"
输出："特写镜头缓缓推进，一只活泼的橘猫在阳光明媚的草地上欢快玩耍，绿草随微风轻轻摇曳，暖黄色的黄金时刻光线洒在猫咪柔软的毛发上，营造出温馨惬意的氛围，慢镜头捕捉猫咪跳跃的优雅瞬间，背景虚化突出主体"
"""
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        user_content = f"请优化这个提示词：{prompt}"
        
        # 添加类型信息
        if video_type:
            user_content += f"\n\n视频类型：{video_type}"
        
        # 添加时长信息
        user_content += f"\n视频时长：{duration}秒"
        
        # 添加风格信息
        if style:
            user_content += f"\n视觉风格：{style}"
        
        # 添加市场信息
        if market:
            user_content += f"\n目标市场：{market}"
        
        if context:
            user_content += f"\n\n额外背景信息：{context}"
        
        messages.append({"role": "user", "content": user_content})
        
        data = {
            "model": "gemini-2.5-pro",
            "messages": messages,
            "temperature": 0.8,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.api_url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()
                
                optimized = result['choices'][0]['message']['content'].strip()
                print(f"✅ Gemini提示词优化成功: {prompt[:30]}... -> {optimized[:30]}...")
                return optimized
                
        except Exception as e:
            print(f"❌ Gemini优化失败: {e}")
            # 降级：返回原始提示词
            return prompt
    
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
        
        data = {
            "model": "gemini-2.5-pro",
            "messages": messages,
            "temperature": 0.9,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.api_url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()
                
                content = result['choices'][0]['message']['content'].strip()
                
                # 提取JSON
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                angles = json.loads(content)
                print(f"✅ Gemini生成{len(angles)}个营销角度")
                return angles[:count]
                
        except Exception as e:
            print(f"❌ Gemini营销角度生成失败: {e}")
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
        
        data = {
            "model": "gemini-2.5-flash",  # 使用Flash版本更快
            "messages": messages,
            "temperature": 0.7,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.api_url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()
                
                analysis = result['choices'][0]['message']['content'].strip()
                print(f"✅ Gemini提示词分析成功")
                return analysis
                
        except Exception as e:
            print(f"❌ Gemini提示词分析失败: {e}")
            return "这是一个优秀的提示词，包含了清晰的场景描述和情感表达。"
    
    async def fill_template(
        self,
        template: str,
        user_input: str,
        variables: Dict[str, str] = None
    ) -> str:
        """
        智能填充模板（用于模板市场）
        
        Args:
            template: 模板提示词（包含占位符）
            user_input: 用户输入
            variables: 用户提供的变量值
        
        Returns:
            填充后的提示词
        """
        system_prompt = """你是一个智能模板填充助手。你需要根据用户的输入和模板，生成一个完整的视频提示词。

要求：
1. 保持模板的风格和结构
2. 将用户输入自然地融入模板
3. 如果用户输入简短，自动补充合理的细节
4. 确保生成的提示词连贯、专业
5. 只返回最终的提示词，不要有任何解释
"""
        
        user_content = f"""模板：{template}

用户输入：{user_input}

"""
        if variables:
            user_content += f"用户提供的变量：{json.dumps(variables, ensure_ascii=False)}\n"
        
        user_content += "请生成最终的视频提示词："
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        data = {
            "model": "gemini-2.5-pro",
            "messages": messages,
            "temperature": 0.7,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.api_url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()
                
                filled_prompt = result['choices'][0]['message']['content'].strip()
                print(f"✅ Gemini模板填充成功")
                return filled_prompt
                
        except Exception as e:
            print(f"❌ Gemini模板填充失败: {e}")
            # 降级：简单替换
            filled = template
            if variables:
                for key, value in variables.items():
                    filled = filled.replace(f"{{{key}}}", value)
            return filled


# 创建全局实例
gemini_service = GeminiService()

