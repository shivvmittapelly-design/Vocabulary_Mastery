-- ============================================
-- VocabularyMaster Supabase Schema
-- Run this in your Supabase SQL Editor
-- ============================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- VOCABULARY WORDS TABLE
-- ============================================
CREATE TABLE vocabulary_words (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    word TEXT NOT NULL UNIQUE,
    meaning TEXT NOT NULL,
    example TEXT,
    level TEXT DEFAULT 'beginner',
    category TEXT DEFAULT 'general',
    pronunciation TEXT,
    part_of_speech TEXT,
    synonyms TEXT[],
    antonyms TEXT[],
    source TEXT DEFAULT 'core',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_vocab_word ON vocabulary_words(word);
CREATE INDEX idx_vocab_level ON vocabulary_words(level);
CREATE INDEX idx_vocab_category ON vocabulary_words(category);
CREATE INDEX idx_vocab_source ON vocabulary_words(source);

-- ============================================
-- VOCABULARY CATEGORIES TABLE
-- ============================================
CREATE TABLE vocabulary_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    icon TEXT,
    color TEXT DEFAULT '#6366f1',
    description TEXT,
    word_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- USER PROGRESS TABLE (SRS Data)
-- ============================================
CREATE TABLE user_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    word_id UUID NOT NULL,
    ease_factor DECIMAL(3,2) DEFAULT 2.50,
    interval_days INTEGER DEFAULT 0,
    repetitions INTEGER DEFAULT 0,
    next_review_date TIMESTAMPTZ DEFAULT NOW(),
    last_review_date TIMESTAMPTZ,
    is_learned BOOLEAN DEFAULT FALSE,
    times_reviewed INTEGER DEFAULT 0,
    times_correct INTEGER DEFAULT 0,
    times_incorrect INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, word_id)
);

CREATE INDEX idx_user_progress_user ON user_progress(user_id);
CREATE INDEX idx_user_progress_next_review ON user_progress(next_review_date);
CREATE INDEX idx_user_progress_learned ON user_progress(is_learned);

-- ============================================
-- USER STATS TABLE (Gamification)
-- ============================================
CREATE TABLE user_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE,
    xp INTEGER DEFAULT 0,
    level INTEGER DEFAULT 1,
    xp_to_next_level INTEGER DEFAULT 100,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_activity_date DATE,
    words_learned INTEGER DEFAULT 0,
    words_reviewed INTEGER DEFAULT 0,
    quizzes_completed INTEGER DEFAULT 0,
    daily_challenges_completed INTEGER DEFAULT 0,
    preferred_voice TEXT DEFAULT 'en-US',
    auto_dark_mode BOOLEAN DEFAULT TRUE,
    notifications_enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- ACTIVITY LOG TABLE
-- ============================================
CREATE TABLE activity_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    word_id UUID,
    activity_type TEXT DEFAULT 'learned',
    xp_gained INTEGER DEFAULT 0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_activity_user_date ON activity_log(user_id, created_at DESC);
CREATE INDEX idx_activity_type ON activity_log(activity_type);

-- ============================================
-- USER BADGES TABLE
-- ============================================
CREATE TABLE user_badges (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    badge_id TEXT NOT NULL,
    earned_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB DEFAULT '{}',
    UNIQUE(user_id, badge_id)
);

-- ============================================
-- ADMIN WORDS TABLE
-- ============================================
CREATE TABLE admin_words (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    word_id UUID NOT NULL,
    added_by UUID NOT NULL,
    import_batch_id UUID,
    import_source TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- ADMIN USERS TABLE
-- ============================================
CREATE TABLE admin_users (
    user_id UUID PRIMARY KEY UNIQUE,
    email TEXT NOT NULL,
    full_name TEXT,
    role TEXT DEFAULT 'admin',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    assigned_by UUID
);

CREATE INDEX idx_admin_users_email ON admin_users(email);

-- ============================================
-- TRIGGER for updated_at
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE 'plpgsql';

CREATE TRIGGER update_vocab_updated_at BEFORE UPDATE ON vocabulary_words
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_progress_updated_at BEFORE UPDATE ON user_progress
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_stats_updated_at BEFORE UPDATE ON user_stats
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================

-- Enable RLS on all tables
ALTER TABLE vocabulary_words ENABLE ROW LEVEL SECURITY;
ALTER TABLE vocabulary_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_stats ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_badges ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_words ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_users ENABLE ROW LEVEL SECURITY;

-- Vocabulary words: Public read
CREATE POLICY "Public read vocabulary" ON vocabulary_words
    FOR SELECT USING (true);

-- Categories: Public read
CREATE POLICY "Public read categories" ON vocabulary_categories
    FOR SELECT USING (true);

-- User progress: Users can only see/edit their own
CREATE POLICY "Users manage own progress" ON user_progress
    FOR ALL USING (auth.uid() = user_id);

-- User stats: Users can only see/edit their own
CREATE POLICY "Users manage own stats" ON user_stats
    FOR ALL USING (auth.uid() = user_id);

-- Activity log: Users can only see their own
CREATE POLICY "Users read own activity" ON activity_log
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "System inserts activity" ON activity_log
    FOR INSERT WITH CHECK (true);

-- User badges: Users can only see their own
CREATE POLICY "Users read own badges" ON user_badges
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "System awards badges" ON user_badges
    FOR INSERT WITH CHECK (true);

-- Admin words: Admins only
CREATE POLICY "Admins manage admin words" ON admin_words
    FOR ALL USING (
        auth.jwt() ->> 'role' = 'admin' OR
        auth.uid() IN (SELECT user_id FROM admin_users)
    );

-- Admin users: Admins only
CREATE POLICY "Admin can read all admins" ON admin_users
    FOR SELECT USING (
        auth.jwt() ->> 'role' = 'admin' OR
        auth.uid() IN (SELECT user_id FROM admin_users)
    );
CREATE POLICY "System manages admin users" ON admin_users
    FOR ALL USING (
        auth.jwt() ->> 'role' = 'admin' OR
        auth.uid() IN (SELECT user_id FROM admin_users)
    );

-- ============================================
-- INITIAL DATA - Categories
-- ============================================
INSERT INTO vocabulary_categories (name, display_name, icon, color, description) VALUES
('general', 'General', 'book', '#6366f1', 'General vocabulary words'),
('technology', 'Technology', 'cpu', '#06b6d4', 'Tech, programming, and digital terms'),
('science', 'Science', 'flask-conical', '#10b981', 'Scientific and academic terms'),
('business', 'Business', 'briefcase', '#f59e0b', 'Business and finance vocabulary'),
('medicine', 'Medicine', 'heart-pulse', '#ef4444', 'Medical and health terminology'),
('law', 'Law', 'scale', '#8b5cf6', 'Legal terms and concepts'),
('arts', 'Arts', 'palette', '#ec4899', 'Arts, literature, and creative terms'),
('nature', 'Nature', 'leaf', '#22c55e', 'Environment and natural world'),
('education', 'Education', 'graduation-cap', '#3b82f6', 'Academic and learning vocabulary'),
('psychology', 'Psychology', 'brain', '#a855f7', 'Psychology and mental health terms')
ON CONFLICT (name) DO NOTHING;