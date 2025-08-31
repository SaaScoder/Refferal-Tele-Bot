CREATE TABLE IF NOT EXISTS referrals (
    user_id BIGINT PRIMARY KEY,
    count INT DEFAULT 0,
    refs BIGINT[]
);
