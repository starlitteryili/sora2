-- ===================================
-- 流光艺境 LumiArt - 数据库升级脚本
-- 新增功能：批量生成、模板市场、灵感广场
-- ===================================

-- 1. 扩展users表 - 添加免费次数
ALTER TABLE users ADD COLUMN IF NOT EXISTS free_quota INT DEFAULT 2;

-- 2. 扩展videos表 - 添加批量任务相关字段
ALTER TABLE videos ADD COLUMN IF NOT EXISTS batch_task_id BIGINT;
ALTER TABLE videos ADD COLUMN IF NOT EXISTS batch_index INT;
ALTER TABLE videos ADD COLUMN IF NOT EXISTS download_expires_at TIMESTAMP;
ALTER TABLE videos ADD COLUMN IF NOT EXISTS is_featured BOOLEAN DEFAULT FALSE;
ALTER TABLE videos ADD COLUMN IF NOT EXISTS template_id BIGINT;

-- 3. 创建批量任务表
CREATE TABLE IF NOT EXISTS batch_tasks (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  task_name VARCHAR(200) NOT NULL,
  mode VARCHAR(20) NOT NULL, -- '1:N', 'N:N'
  total_count INT NOT NULL,
  completed_count INT DEFAULT 0,
  failed_count INT DEFAULT 0,
  status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'running', 'completed', 'failed', 'expired'
  progress INT DEFAULT 0,
  credits_consumed INT NOT NULL,
  aspect_ratio VARCHAR(10),
  duration INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP,
  expires_at TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_batch_tasks_user_id ON batch_tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_batch_tasks_status ON batch_tasks(status);
CREATE INDEX IF NOT EXISTS idx_batch_tasks_expires_at ON batch_tasks(expires_at);

-- 4. 创建批量任务项表（存储每个批量任务的详细配置）
CREATE TABLE IF NOT EXISTS batch_task_items (
  id BIGSERIAL PRIMARY KEY,
  batch_task_id BIGINT NOT NULL,
  item_index INT NOT NULL,
  prompt TEXT,
  image_url VARCHAR(500),
  marketing_angle TEXT,
  status VARCHAR(20) DEFAULT 'pending',
  video_id BIGINT,
  error_message TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (batch_task_id) REFERENCES batch_tasks(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_batch_task_items_batch_task_id ON batch_task_items(batch_task_id);

-- 5. 创建视频模板表
CREATE TABLE IF NOT EXISTS video_templates (
  id BIGSERIAL PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  description TEXT,
  category VARCHAR(50) NOT NULL, -- '旅行', '健身', '美食', '广告营销', '健康养生', '科普动画', '短剧小说'
  preview_image_url VARCHAR(500),
  preview_video_url VARCHAR(500),
  prompt_template TEXT NOT NULL, -- 提示词模板，包含变量占位符
  aspect_ratio VARCHAR(10) DEFAULT '9:16',
  duration INT DEFAULT 15,
  usage_count INT DEFAULT 0,
  is_featured BOOLEAN DEFAULT FALSE,
  tags TEXT[], -- 标签数组
  created_by_user_id BIGINT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_video_templates_category ON video_templates(category);
CREATE INDEX IF NOT EXISTS idx_video_templates_featured ON video_templates(is_featured);
CREATE INDEX IF NOT EXISTS idx_video_templates_usage ON video_templates(usage_count DESC);

-- 6. 创建模板变量表（存储每个模板需要的变量）
CREATE TABLE IF NOT EXISTS template_variables (
  id BIGSERIAL PRIMARY KEY,
  template_id BIGINT NOT NULL,
  variable_name VARCHAR(100) NOT NULL,
  variable_label VARCHAR(200) NOT NULL, -- 显示给用户的标签
  variable_type VARCHAR(50) NOT NULL, -- 'text', 'image', 'select'
  default_value TEXT,
  is_required BOOLEAN DEFAULT TRUE,
  options TEXT[], -- 如果是select类型，这里存储选项
  placeholder TEXT,
  display_order INT DEFAULT 0,
  FOREIGN KEY (template_id) REFERENCES video_templates(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_template_variables_template_id ON template_variables(template_id);

-- 7. 创建灵感广场作品表（扩展videos表的展示信息）
CREATE TABLE IF NOT EXISTS inspiration_posts (
  id BIGSERIAL PRIMARY KEY,
  video_id BIGINT NOT NULL UNIQUE,
  title VARCHAR(200) NOT NULL,
  description TEXT,
  final_prompt TEXT NOT NULL, -- 最终使用的提示词
  prompt_analysis TEXT, -- Gemini生成的提示词原理解析
  view_count INT DEFAULT 0,
  share_count INT DEFAULT 0,
  is_approved BOOLEAN DEFAULT FALSE, -- 是否审核通过
  featured_order INT DEFAULT 0, -- 推荐排序，0表示不推荐
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_inspiration_posts_video_id ON inspiration_posts(video_id);
CREATE INDEX IF NOT EXISTS idx_inspiration_posts_approved ON inspiration_posts(is_approved);
CREATE INDEX IF NOT EXISTS idx_inspiration_posts_featured ON inspiration_posts(featured_order);

-- 8. 创建免费额度使用记录表
CREATE TABLE IF NOT EXISTS free_quota_usage (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_free_quota_usage_user_id ON free_quota_usage(user_id);

-- 9. 创建营销角度表（用于1:N批量生成的营销策略）
CREATE TABLE IF NOT EXISTS marketing_angles (
  id BIGSERIAL PRIMARY KEY,
  category VARCHAR(50) NOT NULL, -- 商品类别
  angle_name VARCHAR(200) NOT NULL, -- 营销角度名称
  angle_description TEXT, -- 角度描述
  prompt_template TEXT, -- 该角度的提示词模板
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_marketing_angles_category ON marketing_angles(category);

-- 10. 为更新时间创建触发器
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 批量任务表触发器
DROP TRIGGER IF EXISTS update_batch_tasks_updated_at ON batch_tasks;
CREATE TRIGGER update_batch_tasks_updated_at
BEFORE UPDATE ON batch_tasks
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- 模板表触发器
DROP TRIGGER IF EXISTS update_video_templates_updated_at ON video_templates;
CREATE TRIGGER update_video_templates_updated_at
BEFORE UPDATE ON video_templates
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- 灵感广场触发器
DROP TRIGGER IF EXISTS update_inspiration_posts_updated_at ON inspiration_posts;
CREATE TRIGGER update_inspiration_posts_updated_at
BEFORE UPDATE ON inspiration_posts
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- 11. 插入预设营销角度数据
INSERT INTO marketing_angles (category, angle_name, angle_description, prompt_template) VALUES
('食品饮料', '突出清凉感', '强调产品的清凉解渴特性', '特写镜头，{product}在冰块包围中，水珠滑落，阳光透过液体，清凉夏日氛围'),
('食品饮料', '突出聚会氛围', '展现产品在社交场合的欢乐气氛', '中景镜头，朋友们围坐在一起，举起{product}碰杯，欢声笑语，温馨的派对灯光'),
('食品饮料', '突出原料品质', '强调产品的天然原料和制作工艺', '慢镜头，展示{product}的原材料，从农场到餐桌，强调天然有机'),
('服装配饰', '突出时尚感', '展现产品的时尚设计和潮流元素', '时尚T台风格，模特穿着{product}自信走秀，聚光灯下，现代都市背景'),
('服装配饰', '突出舒适度', '强调产品的舒适面料和穿着体验', '柔和灯光，特写面料质感，人物穿着{product}做各种舒适动作，温馨居家场景'),
('服装配饰', '突出性价比', '展示产品的高品质低价格优势', '简洁背景，多角度展示{product}，突出价格标签，对比其他品牌'),
('电子产品', '突出科技感', '强调产品的创新技术和未来感', '未来感场景，{product}悬浮展示，蓝色科技光线，全息投影效果'),
('电子产品', '突出实用性', '展示产品在日常生活中的实际应用', '日常场景，用户使用{product}解决实际问题，强调便捷高效'),
('美妆护肤', '突出效果', '展现产品使用前后的明显对比', '分屏展示，使用{product}前后对比，肤色改善，特写镜头'),
('美妆护肤', '突出成分', '强调产品的天然成分和科学配方', '实验室场景，展示{product}的天然成分，科学提取过程')
ON CONFLICT DO NOTHING;

-- 12. 插入示例模板数据
INSERT INTO video_templates (name, description, category, prompt_template, aspect_ratio, duration, is_featured, tags) VALUES
('健身房燃脂', '适合健身房、私教课程的宣传视频', '健身', '动感镜头，{场景}，人物在{健身器材}上挥汗如雨，快速剪辑，激昂的音乐，充满力量感', '9:16', 15, TRUE, ARRAY['健身', '运动', '活力']),
('美食诱惑', '适合餐厅、美食博主的产品展示', '美食', '特写镜头，{美食名称}缓缓旋转，蒸汽升起，金黄色泽，温暖的灯光，诱人的音效', '9:16', 15, TRUE, ARRAY['美食', '餐饮', '诱人']),
('旅行风光', '适合旅游景点、旅行社的宣传', '旅行', '航拍镜头，{景点名称}的壮丽全景，日出/日落时分，云彩流动，配以舒缓的背景音乐', '16:9', 15, TRUE, ARRAY['旅行', '风景', '度假']),
('产品开箱', '适合电商、产品评测的开箱展示', '广告营销', '俯视镜头，手缓缓打开包装盒，展示{产品名称}，细节特写，简洁现代的背景', '9:16', 15, TRUE, ARRAY['开箱', '电商', '产品']),
('科普动画', '适合教育、科普内容的动画展示', '科普动画', '动画风格，{科普主题}的可视化展示，图表数据动态呈现，清晰的解说配音', '16:9', 15, TRUE, ARRAY['科普', '教育', '动画']),
('瑜伽冥想', '适合瑜伽馆、冥想课程的宣传', '健身', '柔和灯光，{瑜伽导师}在{场景}做瑜伽动作，慢镜头，平静祥和的氛围，舒缓音乐', '9:16', 15, FALSE, ARRAY['瑜伽', '冥想', '放松'])
ON CONFLICT DO NOTHING;

-- 13. 为模板添加变量（以"健身房燃脂"为例）
INSERT INTO template_variables (template_id, variable_name, variable_label, variable_type, is_required, placeholder, display_order)
SELECT id, '场景', '请输入场景描述', 'text', TRUE, '例如：现代化健身房、户外运动场', 1
FROM video_templates WHERE name = '健身房燃脂'
ON CONFLICT DO NOTHING;

INSERT INTO template_variables (template_id, variable_name, variable_label, variable_type, is_required, placeholder, display_order)
SELECT id, '健身器材', '请输入使用的健身器材', 'text', TRUE, '例如：跑步机、哑铃、瑜伽垫', 2
FROM video_templates WHERE name = '健身房燃脂'
ON CONFLICT DO NOTHING;

-- 输出升级成功信息
DO $$
BEGIN
    RAISE NOTICE '✅ 数据库升级成功！';
    RAISE NOTICE '📊 已创建以下新表:';
    RAISE NOTICE '  - batch_tasks (批量任务表)';
    RAISE NOTICE '  - batch_task_items (批量任务项表)';
    RAISE NOTICE '  - video_templates (视频模板表)';
    RAISE NOTICE '  - template_variables (模板变量表)';
    RAISE NOTICE '  - inspiration_posts (灵感广场作品表)';
    RAISE NOTICE '  - free_quota_usage (免费额度使用记录表)';
    RAISE NOTICE '  - marketing_angles (营销角度表)';
    RAISE NOTICE '🎯 已添加示例数据';
END $$;

