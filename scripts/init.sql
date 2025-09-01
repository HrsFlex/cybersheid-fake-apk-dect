-- Guardian Droid Database Schema
-- Fake Banking APK Detection System

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS guardian_droid;

-- Use the database
\c guardian_droid;

-- Main analyses table
CREATE TABLE IF NOT EXISTS analyses (
    id UUID PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    source VARCHAR(100) DEFAULT 'manual',
    user_id VARCHAR(100),
    status VARCHAR(50) DEFAULT 'uploaded',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Static analysis results
CREATE TABLE IF NOT EXISTS static_analysis (
    analysis_id UUID PRIMARY KEY REFERENCES analyses(id) ON DELETE CASCADE,
    basic_info JSONB,
    permissions JSONB,
    certificate JSONB,
    manifest JSONB,
    code_analysis JSONB,
    string_analysis JSONB,
    api_analysis JSONB,
    obfuscation JSONB,
    banking_indicators JSONB,
    risk_score INTEGER DEFAULT 0,
    risk_factors JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dynamic analysis results
CREATE TABLE IF NOT EXISTS dynamic_analysis (
    analysis_id UUID PRIMARY KEY REFERENCES analyses(id) ON DELETE CASCADE,
    behavior_analysis JSONB,
    network_analysis JSONB,
    file_analysis JSONB,
    api_monitoring JSONB,
    overlay_detection JSONB,
    risk_score INTEGER DEFAULT 0,
    risk_factors JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ML results
CREATE TABLE IF NOT EXISTS ml_results (
    analysis_id UUID PRIMARY KEY REFERENCES analyses(id) ON DELETE CASCADE,
    prediction VARCHAR(50),
    confidence DECIMAL(5,4),
    malicious_probability DECIMAL(5,4),
    benign_probability DECIMAL(5,4),
    risk_score INTEGER DEFAULT 0,
    risk_factors JSONB,
    model_used VARCHAR(50),
    feature_importance JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Threat intelligence feeds
CREATE TABLE IF NOT EXISTS threat_intelligence (
    id SERIAL PRIMARY KEY,
    source VARCHAR(100) NOT NULL,
    indicator_type VARCHAR(50) NOT NULL,
    indicator_value TEXT NOT NULL,
    confidence DECIMAL(5,4) DEFAULT 0.0,
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tags JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Known malicious samples
CREATE TABLE IF NOT EXISTS malicious_samples (
    id SERIAL PRIMARY KEY,
    md5_hash VARCHAR(32) UNIQUE,
    sha256_hash VARCHAR(64) UNIQUE,
    package_name VARCHAR(255),
    malware_family VARCHAR(100),
    detection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source VARCHAR(100),
    tags JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Known benign samples
CREATE TABLE IF NOT EXISTS benign_samples (
    id SERIAL PRIMARY KEY,
    md5_hash VARCHAR(32) UNIQUE,
    sha256_hash VARCHAR(64) UNIQUE,
    package_name VARCHAR(255),
    app_name VARCHAR(255),
    developer VARCHAR(255),
    verification_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analysis queue
CREATE TABLE IF NOT EXISTS analysis_queue (
    id SERIAL PRIMARY KEY,
    analysis_id UUID REFERENCES analyses(id) ON DELETE CASCADE,
    queue_type VARCHAR(50) NOT NULL,
    priority INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP
);

-- System logs
CREATE TABLE IF NOT EXISTS system_logs (
    id SERIAL PRIMARY KEY,
    level VARCHAR(20) NOT NULL,
    service VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performance metrics
CREATE TABLE IF NOT EXISTS performance_metrics (
    id SERIAL PRIMARY KEY,
    service VARCHAR(50) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10,4),
    unit VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_analyses_status ON analyses(status);
CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at);
CREATE INDEX IF NOT EXISTS idx_analyses_source ON analyses(source);

CREATE INDEX IF NOT EXISTS idx_static_analysis_risk_score ON static_analysis(risk_score);
CREATE INDEX IF NOT EXISTS idx_dynamic_analysis_risk_score ON dynamic_analysis(risk_score);
CREATE INDEX IF NOT EXISTS idx_ml_results_prediction ON ml_results(prediction);
CREATE INDEX IF NOT EXISTS idx_ml_results_confidence ON ml_results(confidence);

CREATE INDEX IF NOT EXISTS idx_threat_intelligence_indicator ON threat_intelligence(indicator_value);
CREATE INDEX IF NOT EXISTS idx_threat_intelligence_type ON threat_intelligence(indicator_type);
CREATE INDEX IF NOT EXISTS idx_threat_intelligence_confidence ON threat_intelligence(confidence);

CREATE INDEX IF NOT EXISTS idx_malicious_samples_hash ON malicious_samples(md5_hash, sha256_hash);
CREATE INDEX IF NOT EXISTS idx_benign_samples_hash ON benign_samples(md5_hash, sha256_hash);

CREATE INDEX IF NOT EXISTS idx_analysis_queue_status ON analysis_queue(status);
CREATE INDEX IF NOT EXISTS idx_analysis_queue_priority ON analysis_queue(priority);

CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(level);
CREATE INDEX IF NOT EXISTS idx_system_logs_service ON system_logs(service);
CREATE INDEX IF NOT EXISTS idx_system_logs_created_at ON system_logs(created_at);

CREATE INDEX IF NOT EXISTS idx_performance_metrics_service ON performance_metrics(service);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_timestamp ON performance_metrics(timestamp);

-- Create views for common queries
CREATE OR REPLACE VIEW analysis_summary AS
SELECT 
    a.id,
    a.filename,
    a.status,
    a.created_at,
    sa.risk_score as static_risk_score,
    da.risk_score as dynamic_risk_score,
    mr.prediction,
    mr.confidence,
    mr.malicious_probability
FROM analyses a
LEFT JOIN static_analysis sa ON a.id = sa.analysis_id
LEFT JOIN dynamic_analysis da ON a.id = da.analysis_id
LEFT JOIN ml_results mr ON a.id = mr.analysis_id;

-- Create view for threat statistics
CREATE OR REPLACE VIEW threat_statistics AS
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_analyses,
    COUNT(CASE WHEN status = 'malicious' THEN 1 END) as malicious_count,
    COUNT(CASE WHEN status = 'benign' THEN 1 END) as benign_count,
    ROUND(
        COUNT(CASE WHEN status = 'malicious' THEN 1 END) * 100.0 / COUNT(*), 2
    ) as detection_rate
FROM analyses
GROUP BY DATE(created_at)
ORDER BY date DESC;

-- Insert sample data for testing
INSERT INTO threat_intelligence (source, indicator_type, indicator_value, confidence, tags) VALUES
('VirusTotal', 'domain', 'malicious-banking.com', 0.95, '["banking", "phishing"]'),
('AbuseIPDB', 'ip', '192.168.1.100', 0.87, '["c2", "malware"]'),
('URLVoid', 'url', 'https://fake-bank-login.com', 0.92, '["phishing", "banking"]');

-- Insert sample malicious samples
INSERT INTO malicious_samples (md5_hash, sha256_hash, package_name, malware_family, source) VALUES
('d41d8cd98f00b204e9800998ecf8427e', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 'com.fake.banking', 'BankingTrojan', 'VirusTotal'),
('a1b2c3d4e5f678901234567890123456', '1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef', 'com.malware.banker', 'Spyware', 'MalwareBazaar');

-- Insert sample benign samples
INSERT INTO benign_samples (md5_hash, sha256_hash, package_name, app_name, developer, source) VALUES
('f1e2d3c4b5a678901234567890123456', 'abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890', 'com.chase.sig.android', 'Chase Mobile', 'JPMorgan Chase', 'Google Play'),
('9876543210fedcba9876543210fedcba', 'fedcba0987654321fedcba0987654321fedcba0987654321fedcba0987654321', 'com.wellsfargo.mobile', 'Wells Fargo Mobile', 'Wells Fargo Bank', 'Google Play');

-- Create function to update timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at columns
CREATE TRIGGER update_analyses_updated_at BEFORE UPDATE ON analyses FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_static_analysis_updated_at BEFORE UPDATE ON static_analysis FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_dynamic_analysis_updated_at BEFORE UPDATE ON dynamic_analysis FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_ml_results_updated_at BEFORE UPDATE ON ml_results FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions (adjust as needed for your setup)
GRANT ALL PRIVILEGES ON DATABASE guardian_droid TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
