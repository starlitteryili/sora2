-- ===================================
-- 流光艺境 LumiArt - 创建独立Schema
-- ===================================

-- 创建独立的schema，与其他项目隔离
CREATE SCHEMA IF NOT EXISTS lumiart;

-- 设置搜索路径（让后续操作默认在此schema下）
SET search_path TO lumiart, public;

-- 授权给postgres用户
GRANT ALL ON SCHEMA lumiart TO postgres;
GRANT ALL ON ALL TABLES IN SCHEMA lumiart TO postgres;
GRANT ALL ON ALL SEQUENCES IN SCHEMA lumiart TO postgres;

-- 设置默认权限
ALTER DEFAULT PRIVILEGES IN SCHEMA lumiart GRANT ALL ON TABLES TO postgres;
ALTER DEFAULT PRIVILEGES IN SCHEMA lumiart GRANT ALL ON SEQUENCES TO postgres;

-- 输出确认信息
DO $$
BEGIN
    RAISE NOTICE '✅ Schema lumiart 创建成功！';
    RAISE NOTICE '📊 所有表将在 lumiart schema 下创建';
END $$;

