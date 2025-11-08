-- ===================================
-- 流光艺境 LumiArt - PostgreSQL数据库初始化脚本
-- 添加sora_前缀避免与现有表冲突
-- ===================================

-- 用户表
CREATE TABLE IF NOT EXISTS sora_users (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(100) UNIQUE,
  phone VARCHAR(20) UNIQUE,
  credits INTEGER DEFAULT 100,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_sora_users_email ON sora_users(email);
CREATE INDEX IF NOT EXISTS idx_sora_users_phone ON sora_users(phone);

-- 视频表
CREATE TABLE IF NOT EXISTS sora_videos (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  prompt TEXT NOT NULL,
  reference_image_url VARCHAR(500),
  aspect_ratio VARCHAR(10) DEFAULT '9:16',
  duration INTEGER DEFAULT 10,
  size VARCHAR(20) DEFAULT 'small',
  video_url VARCHAR(500),
  oss_url VARCHAR(500),
  task_id VARCHAR(100),
  status VARCHAR(20) DEFAULT 'pending',
  progress INTEGER DEFAULT 0,
  failure_reason VARCHAR(200),
  error_message TEXT,
  likes_count INTEGER DEFAULT 0,
  favorites_count INTEGER DEFAULT 0,
  comments_count INTEGER DEFAULT 0,
  is_public INTEGER DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES sora_users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_sora_videos_user_id ON sora_videos(user_id);
CREATE INDEX IF NOT EXISTS idx_sora_videos_status ON sora_videos(status);
CREATE INDEX IF NOT EXISTS idx_sora_videos_created_at ON sora_videos(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sora_videos_is_public ON sora_videos(is_public);

-- 点赞表
CREATE TABLE IF NOT EXISTS sora_likes (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES sora_users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES sora_videos(id) ON DELETE CASCADE,
  UNIQUE (user_id, video_id)
);

CREATE INDEX IF NOT EXISTS idx_sora_likes_video_id ON sora_likes(video_id);
CREATE INDEX IF NOT EXISTS idx_sora_likes_user_id ON sora_likes(user_id);

-- 收藏表
CREATE TABLE IF NOT EXISTS sora_favorites (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES sora_users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES sora_videos(id) ON DELETE CASCADE,
  UNIQUE (user_id, video_id)
);

CREATE INDEX IF NOT EXISTS idx_sora_favorites_video_id ON sora_favorites(video_id);
CREATE INDEX IF NOT EXISTS idx_sora_favorites_user_id ON sora_favorites(user_id);

-- 评论表
CREATE TABLE IF NOT EXISTS sora_comments (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  video_id BIGINT NOT NULL,
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES sora_users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES sora_videos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_sora_comments_video_id ON sora_comments(video_id);
CREATE INDEX IF NOT EXISTS idx_sora_comments_user_id ON sora_comments(user_id);
CREATE INDEX IF NOT EXISTS idx_sora_comments_created_at ON sora_comments(created_at DESC);

-- 验证码表
CREATE TABLE IF NOT EXISTS sora_verification_codes (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(100),
  phone VARCHAR(20),
  code VARCHAR(6) NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_sora_verification_codes_email ON sora_verification_codes(email);
CREATE INDEX IF NOT EXISTS idx_sora_verification_codes_phone ON sora_verification_codes(phone);
CREATE INDEX IF NOT EXISTS idx_sora_verification_codes_expires_at ON sora_verification_codes(expires_at);

-- 交易记录表（积分系统）
CREATE TABLE IF NOT EXISTS sora_transactions (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  type VARCHAR(20) NOT NULL,
  amount INTEGER NOT NULL,
  balance_after INTEGER NOT NULL,
  description TEXT,
  video_id BIGINT,
  payment_order_id VARCHAR(100),
  payment_method VARCHAR(50),
  payment_status VARCHAR(20) DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES sora_users(id) ON DELETE CASCADE,
  FOREIGN KEY (video_id) REFERENCES sora_videos(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_sora_transactions_user_id ON sora_transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_sora_transactions_created_at ON sora_transactions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sora_transactions_type ON sora_transactions(type);

-- 创建触发器函数
CREATE OR REPLACE FUNCTION update_sora_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 创建触发器
DROP TRIGGER IF EXISTS update_sora_users_updated_at ON sora_users;
CREATE TRIGGER update_sora_users_updated_at
BEFORE UPDATE ON sora_users
FOR EACH ROW
EXECUTE FUNCTION update_sora_updated_at_column();

DROP TRIGGER IF EXISTS update_sora_videos_updated_at ON sora_videos;
CREATE TRIGGER update_sora_videos_updated_at
BEFORE UPDATE ON sora_videos
FOR EACH ROW
EXECUTE FUNCTION update_sora_updated_at_column();

DROP TRIGGER IF EXISTS update_sora_comments_updated_at ON sora_comments;
CREATE TRIGGER update_sora_comments_updated_at
BEFORE UPDATE ON sora_comments
FOR EACH ROW
EXECUTE FUNCTION update_sora_updated_at_column();

DROP TRIGGER IF EXISTS update_sora_transactions_updated_at ON sora_transactions;
CREATE TRIGGER update_sora_transactions_updated_at
BEFORE UPDATE ON sora_transactions
FOR EACH ROW
EXECUTE FUNCTION update_sora_updated_at_column();


