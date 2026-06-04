-- AutoContentAI Database Schema
-- Migration: 001_initial_schema.sql

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) DEFAULT 'user' CHECK (role IN ('admin', 'user', 'viewer')),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Niches
CREATE TABLE niches (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT true,
    keywords TEXT[],
    created_at TIMESTAMP DEFAULT NOW()
);

-- Trends
CREATE TABLE trends (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    niche_id INTEGER REFERENCES niches(id),
    title VARCHAR(500) NOT NULL,
    source VARCHAR(50) NOT NULL,
    score FLOAT DEFAULT 0,
    url TEXT,
    metadata JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'used', 'rejected')),
    fetched_at TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_trends_niche ON trends(niche_id);
CREATE INDEX idx_trends_status ON trends(status);
CREATE INDEX idx_trends_score ON trends(score DESC);

-- Scripts
CREATE TABLE scripts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    trend_id UUID REFERENCES trends(id),
    niche_id INTEGER REFERENCES niches(id),
    title VARCHAR(500) NOT NULL,
    hook TEXT,
    body TEXT NOT NULL,
    cta TEXT,
    video_type VARCHAR(20) CHECK (video_type IN ('short', 'reel', 'long')),
    duration_seconds INTEGER,
    language VARCHAR(10) DEFAULT 'en',
    model_used VARCHAR(50),
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'approved', 'used', 'rejected')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_scripts_status ON scripts(status);

-- Voiceovers
CREATE TABLE voiceovers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    script_id UUID REFERENCES scripts(id) ON DELETE CASCADE,
    s3_key VARCHAR(500) NOT NULL,
    duration_seconds FLOAT,
    voice_name VARCHAR(50),
    language VARCHAR(10) DEFAULT 'en',
    engine VARCHAR(20),
    file_size_bytes BIGINT,
    status VARCHAR(20) DEFAULT 'processing' CHECK (status IN ('processing', 'ready', 'failed')),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Images
CREATE TABLE images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    script_id UUID REFERENCES scripts(id) ON DELETE CASCADE,
    s3_key VARCHAR(500) NOT NULL,
    prompt TEXT,
    source VARCHAR(30),
    aspect_ratio VARCHAR(10) DEFAULT '16:9',
    scene_index INTEGER DEFAULT 0,
    file_size_bytes BIGINT,
    status VARCHAR(20) DEFAULT 'processing' CHECK (status IN ('processing', 'ready', 'failed')),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_images_script ON images(script_id);

-- Videos
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    script_id UUID REFERENCES scripts(id),
    voiceover_id UUID REFERENCES voiceovers(id),
    s3_key VARCHAR(500),
    title VARCHAR(500),
    description TEXT,
    tags TEXT[],
    hashtags TEXT[],
    video_type VARCHAR(20) CHECK (video_type IN ('short', 'reel', 'long')),
    resolution VARCHAR(20) DEFAULT '1080x1920',
    duration_seconds FLOAT,
    file_size_bytes BIGINT,
    has_subtitles BOOLEAN DEFAULT false,
    subtitle_s3_key VARCHAR(500),
    status VARCHAR(20) DEFAULT 'processing' CHECK (status IN ('processing', 'ready', 'published', 'failed')),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_videos_status ON videos(status);

-- Thumbnails
CREATE TABLE thumbnails (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    s3_key VARCHAR(500) NOT NULL,
    variant INTEGER DEFAULT 1,
    is_selected BOOLEAN DEFAULT false,
    file_size_bytes BIGINT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Schedules
CREATE TABLE schedules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    platform VARCHAR(20) NOT NULL CHECK (platform IN ('youtube', 'instagram')),
    scheduled_at TIMESTAMP NOT NULL,
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata',
    frequency VARCHAR(20) DEFAULT 'once' CHECK (frequency IN ('once', 'daily', 'weekly', 'monthly')),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'published', 'failed', 'cancelled')),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_schedules_status ON schedules(status);
CREATE INDEX idx_schedules_time ON schedules(scheduled_at);

-- Uploads
CREATE TABLE uploads (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id),
    schedule_id UUID REFERENCES schedules(id),
    platform VARCHAR(20) NOT NULL,
    platform_video_id VARCHAR(200),
    platform_url TEXT,
    privacy VARCHAR(20) DEFAULT 'public',
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'uploading', 'published', 'failed')),
    error_message TEXT,
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_uploads_platform ON uploads(platform);

-- Analytics
CREATE TABLE analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    upload_id UUID REFERENCES uploads(id),
    platform VARCHAR(20) NOT NULL,
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    watch_time_seconds FLOAT DEFAULT 0,
    subscribers_gained INTEGER DEFAULT 0,
    engagement_rate FLOAT DEFAULT 0,
    fetched_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_analytics_upload ON analytics(upload_id);

-- Logs
CREATE TABLE logs (
    id BIGSERIAL PRIMARY KEY,
    service VARCHAR(50) NOT NULL,
    level VARCHAR(10) DEFAULT 'info',
    message TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_logs_service ON logs(service);
CREATE INDEX idx_logs_level ON logs(level);
CREATE INDEX idx_logs_time ON logs(created_at DESC);

-- Seed niches
INSERT INTO niches (name, keywords) VALUES
('AI', ARRAY['artificial intelligence', 'machine learning', 'deep learning', 'LLM', 'GPT']),
('DevOps', ARRAY['CI/CD', 'docker', 'kubernetes', 'jenkins', 'automation']),
('AWS', ARRAY['amazon web services', 'EC2', 'S3', 'Lambda', 'cloud']),
('Cloud Computing', ARRAY['cloud', 'SaaS', 'PaaS', 'IaaS', 'serverless']),
('Linux', ARRAY['linux', 'ubuntu', 'RHEL', 'kernel', 'bash']),
('Kubernetes', ARRAY['k8s', 'pods', 'containers', 'helm', 'orchestration']),
('Cyber Security', ARRAY['security', 'hacking', 'penetration testing', 'vulnerabilities']),
('Programming', ARRAY['python', 'javascript', 'golang', 'rust', 'coding']),
('Technology News', ARRAY['tech news', 'startups', 'gadgets', 'innovation']),
('Motivation', ARRAY['motivation', 'success', 'productivity', 'mindset']),
('Finance', ARRAY['investing', 'stocks', 'crypto', 'money', 'wealth']),
('Health', ARRAY['fitness', 'nutrition', 'mental health', 'wellness']),
('Education', ARRAY['learning', 'courses', 'tutorials', 'skills']);
