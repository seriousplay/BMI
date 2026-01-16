-- ==========================================
-- 双轨能量回观系统 - 能量节点表
-- ==========================================

CREATE TABLE IF NOT EXISTS energy_nodes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  year INTEGER NOT NULL,
  age INTEGER NOT NULL,
  title TEXT NOT NULL,
  description TEXT,
  energy_score INTEGER NOT NULL CHECK (energy_score >= 0 AND energy_score <= 100),
  category TEXT NOT NULL CHECK (category IN ('career', 'wealth', 'relationship', 'health', 'general')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_energy_nodes_user_year ON energy_nodes(user_id, year);
CREATE INDEX IF NOT EXISTS idx_energy_nodes_user_created ON energy_nodes(user_id, created_at);

-- 添加注释
COMMENT ON TABLE energy_nodes IS '能量感知节点表：存储用户对自己生命状态的能量感知评分';
COMMENT ON COLUMN energy_nodes.energy_score IS '能量评分：0-100，波峰代表最高光，波谷代表最低谷';
COMMENT ON COLUMN energy_nodes.year IS '事件发生的年份';
COMMENT ON COLUMN energy_nodes.age IS '事件发生时的年龄';
COMMENT ON COLUMN energy_nodes.category IS '事件领域：事业、财富、情感、健康、其他';
