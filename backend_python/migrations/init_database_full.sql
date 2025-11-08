-- ===================================
-- 流光艺境 LumiArt - 完整数据库初始化脚本
-- Schema: lumiart (独立隔离)
-- ===================================

-- 设置搜索路径
SET search_path TO lumiart, public;

-- 1. 用户表
CREATE TABLE IF NOT EXISTS lumiart.users (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(20) UNIQUE,
  username VARCHAR(100),
  avatar_url VARCHAR(500),
  password_hash VARCHAR(255),
  credits INT DEFAULT 100,
  free_quota INT DEFAULT 2,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_login TIMESTAMP
);

-- 2. 验证码表
CREATE TABLE IF NOT EXISTS lumiart.verification_codes (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(255) NOT NULL,
  code VARCHAR(10) NOT NULL,
  type VARCHAR(20) DEFAULT 'login',
  expires_at TIMESTAMP NOT NULL,
  used BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_verification_codes_email ON lumiart.verification_codes(email);
CREATE INDEX IF NOT EXISTS idx_verification_codes_expires_at ON lumiart.verification_codes(expires_at);

-- 3. 视频表
CREATE TABLE IF NOT EXISTS lumiart.videos (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  prompt TEXT NOT NULL,
  reference_image_url VARCHAR(500),
  video_url VARCHAR(500),
  oss_url VARCHAR(500),
  thumbnail_url VARCHAR(500),
  task_id VARCHAR(100),
  status VARCHAR(20) DEFAULT 'pending',
  progress INT DEFAULT 0,
  aspect_ratio VARCHAR(10) DEFAULT '9:16',
  duration INT DEFAULT 15,
  size VARCHAR(20) DEFAULT 'large',
  failure_reason TEXT,
  error_message TEXT,
  is_public BOOLEAN DEFAULT FALSE,
  likes_count INT DEFAULT 0,
  favorites_count INT DEFAULT 0,
  comments_count INT DEFAULT 0,
  views_count INT DEFAULT 0,
  batch_task_id BIGINT,
  batch_index INT,
  download_expires_at TIMESTAMP,
  is_featured BOOLEAN DEFAULT FALSE,
  template_id BIGINT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_videos_user_id ON lumiart.videos(user_id);
CREATE INDEX IF NOT EXISTS idx_videos_status ON lumiart.videos(status);
CREATE INDEX IF NOT EXISTS idx_videos_is_public ON lumiart.videos(is_public);
CREATE INDEX IF NOT EXISTS idx_videos_batch_task_id ON lumiart.videos(batch_task_id);

-- 4. 积分记录表
CREATE TABLE IF NOT EXISTS lumiart.credits (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  amount INT NOT NULL,
  balance_after INT NOT NULL,
  type VARCHAR(20) NOT NULL,
  description TEXT,
  video_id BIGINT,
  order_id BIGINT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_credits_user_id ON lumiart.credits(user_id);
CREATE INDEX IF NOT EXISTS idx_credits_type ON lumiart.credits(type);

-- 5. 点赞表
CREATE TABLE IF NOT EXISTS lumiart.likes (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE CASCADE,
  UNIQUE(user_id, video_id)
);

CREATE INDEX IF NOT EXISTS idx_likes_user_id ON lumiart.likes(user_id);
CREATE INDEX IF NOT EXISTS idx_likes_video_id ON lumiart.likes(video_id);

-- 6. 收藏表
CREATE TABLE IF NOT EXISTS lumiart.favorites (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE CASCADE,
  UNIQUE(user_id, video_id)
);

CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON lumiart.favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_video_id ON lumiart.favorites(video_id);

-- 7. 评论表
CREATE TABLE IF NOT EXISTS lumiart.comments (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_comments_video_id ON lumiart.comments(video_id);
CREATE INDEX IF NOT EXISTS idx_comments_user_id ON lumiart.comments(user_id);

-- 8. 批量任务表
CREATE TABLE IF NOT EXISTS lumiart.batch_tasks (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  task_name VARCHAR(200) NOT NULL,
  mode VARCHAR(20) NOT NULL,
  total_count INT NOT NULL,
  completed_count INT DEFAULT 0,
  failed_count INT DEFAULT 0,
  status VARCHAR(20) DEFAULT 'pending',
  progress INT DEFAULT 0,
  credits_consumed INT NOT NULL,
  aspect_ratio VARCHAR(10),
  duration INT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP,
  expires_at TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_batch_tasks_user_id ON lumiart.batch_tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_batch_tasks_status ON lumiart.batch_tasks(status);

-- 9. 批量任务项表
CREATE TABLE IF NOT EXISTS lumiart.batch_task_items (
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
  FOREIGN KEY (batch_task_id) REFERENCES lumiart.batch_tasks(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_batch_task_items_batch_task_id ON lumiart.batch_task_items(batch_task_id);

-- 10. 视频模板表
CREATE TABLE IF NOT EXISTS lumiart.video_templates (
  id BIGSERIAL PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  description TEXT,
  category VARCHAR(50) NOT NULL,
  preview_image_url VARCHAR(500),
  preview_video_url VARCHAR(500),
  prompt_template TEXT NOT NULL,
  aspect_ratio VARCHAR(10) DEFAULT '9:16',
  duration INT DEFAULT 15,
  usage_count INT DEFAULT 0,
  is_featured BOOLEAN DEFAULT FALSE,
  tags TEXT[],
  created_by_user_id BIGINT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (created_by_user_id) REFERENCES lumiart.users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_video_templates_category ON lumiart.video_templates(category);
CREATE INDEX IF NOT EXISTS idx_video_templates_featured ON lumiart.video_templates(is_featured);

-- 11. 模板变量表
CREATE TABLE IF NOT EXISTS lumiart.template_variables (
  id BIGSERIAL PRIMARY KEY,
  template_id BIGINT NOT NULL,
  variable_name VARCHAR(100) NOT NULL,
  variable_label VARCHAR(200) NOT NULL,
  variable_type VARCHAR(50) NOT NULL,
  default_value TEXT,
  is_required BOOLEAN DEFAULT TRUE,
  options TEXT[],
  placeholder TEXT,
  display_order INT DEFAULT 0,
  FOREIGN KEY (template_id) REFERENCES lumiart.video_templates(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_template_variables_template_id ON lumiart.template_variables(template_id);

-- 12. 灵感广场作品表
CREATE TABLE IF NOT EXISTS lumiart.inspiration_posts (
  id BIGSERIAL PRIMARY KEY,
  video_id BIGINT NOT NULL UNIQUE,
  title VARCHAR(200) NOT NULL,
  description TEXT,
  final_prompt TEXT NOT NULL,
  prompt_analysis TEXT,
  view_count INT DEFAULT 0,
  share_count INT DEFAULT 0,
  is_approved BOOLEAN DEFAULT FALSE,
  featured_order INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_inspiration_posts_video_id ON lumiart.inspiration_posts(video_id);
CREATE INDEX IF NOT EXISTS idx_inspiration_posts_approved ON lumiart.inspiration_posts(is_approved);

-- 13. 免费额度使用记录表
CREATE TABLE IF NOT EXISTS lumiart.free_quota_usage (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES lumiart.videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_free_quota_usage_user_id ON lumiart.free_quota_usage(user_id);

-- 14. 营销角度表
CREATE TABLE IF NOT EXISTS lumiart.marketing_angles (
  id BIGSERIAL PRIMARY KEY,
  category VARCHAR(50) NOT NULL,
  angle_name VARCHAR(200) NOT NULL,
  angle_description TEXT,
  prompt_template TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_marketing_angles_category ON lumiart.marketing_angles(category);

-- 15. 支付订单表
CREATE TABLE IF NOT EXISTS lumiart.payment_orders (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  order_no VARCHAR(64) UNIQUE NOT NULL,
  trade_no VARCHAR(64) UNIQUE,
  amount DECIMAL(10, 2) NOT NULL,
  credits_amount INT NOT NULL,
  payment_method VARCHAR(20) DEFAULT 'alipay',
  status VARCHAR(20) DEFAULT 'pending',
  paid_at TIMESTAMP,
  callback_data TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES lumiart.users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_payment_orders_user_id ON lumiart.payment_orders(user_id);
CREATE INDEX IF NOT EXISTS idx_payment_orders_order_no ON lumiart.payment_orders(order_no);
CREATE INDEX IF NOT EXISTS idx_payment_orders_status ON lumiart.payment_orders(status);

-- 16. 创建触发器函数
CREATE OR REPLACE FUNCTION lumiart.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为需要的表添加触发器
DROP TRIGGER IF EXISTS update_users_updated_at ON lumiart.users;
CREATE TRIGGER update_users_updated_at
BEFORE UPDATE ON lumiart.users
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

DROP TRIGGER IF EXISTS update_videos_updated_at ON lumiart.videos;
CREATE TRIGGER update_videos_updated_at
BEFORE UPDATE ON lumiart.videos
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

DROP TRIGGER IF EXISTS update_batch_tasks_updated_at ON lumiart.batch_tasks;
CREATE TRIGGER update_batch_tasks_updated_at
BEFORE UPDATE ON lumiart.batch_tasks
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

DROP TRIGGER IF EXISTS update_video_templates_updated_at ON lumiart.video_templates;
CREATE TRIGGER update_video_templates_updated_at
BEFORE UPDATE ON lumiart.video_templates
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

DROP TRIGGER IF EXISTS update_inspiration_posts_updated_at ON lumiart.inspiration_posts;
CREATE TRIGGER update_inspiration_posts_updated_at
BEFORE UPDATE ON lumiart.inspiration_posts
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

DROP TRIGGER IF EXISTS update_payment_orders_updated_at ON lumiart.payment_orders;
CREATE TRIGGER update_payment_orders_updated_at
BEFORE UPDATE ON lumiart.payment_orders
FOR EACH ROW
EXECUTE FUNCTION lumiart.update_updated_at_column();

-- 17. 插入预设营销角度数据
INSERT INTO lumiart.marketing_angles (category, angle_name, angle_description, prompt_template) VALUES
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

-- 18. 插入示例模板数据
INSERT INTO lumiart.video_templates (name, description, category, prompt_template, aspect_ratio, duration, is_featured, tags) VALUES
('健身房燃脂', '适合健身房、私教课程的宣传视频', '健身', '动感镜头，{场景}，人物在{健身器材}上挥汗如雨，快速剪辑，激昂的音乐，充满力量感', '9:16', 15, TRUE, ARRAY['健身', '运动', '活力']),
('美食诱惑', '适合餐厅、美食博主的产品展示', '美食', '特写镜头，{美食名称}缓缓旋转，蒸汽升起，金黄色泽，温暖的灯光，诱人的音效', '9:16', 15, TRUE, ARRAY['美食', '餐饮', '诱人']),
('旅行风光', '适合旅游景点、旅行社的宣传', '旅行', '航拍镜头，{景点名称}的壮丽全景，日出/日落时分，云彩流动，配以舒缓的背景音乐', '16:9', 15, TRUE, ARRAY['旅行', '风景', '度假']),
('产品开箱', '适合电商、产品评测的开箱展示', '广告营销', '俯视镜头，手缓缓打开包装盒，展示{产品名称}，细节特写，简洁现代的背景', '9:16', 15, TRUE, ARRAY['开箱', '电商', '产品']),
('科普动画', '适合教育、科普内容的动画展示', '科普动画', '动画风格，{科普主题}的可视化展示，图表数据动态呈现，清晰的解说配音', '16:9', 15, TRUE, ARRAY['科普', '教育', '动画']),
('瑜伽冥想', '适合瑜伽馆、冥想课程的宣传', '健身', '柔和灯光，{瑜伽导师}在{场景}做瑜伽动作，慢镜头，平静祥和的氛围，舒缓音乐', '9:16', 15, FALSE, ARRAY['瑜伽', '冥想', '放松'])
ON CONFLICT DO NOTHING;

-- 输出成功信息
DO $$
BEGIN
    RAISE NOTICE '✅ 数据库初始化成功！';
    RAISE NOTICE '📊 Schema: lumiart';
    RAISE NOTICE '📋 已创建 16 个表';
    RAISE NOTICE '🎯 已插入预设数据';
END $$;

