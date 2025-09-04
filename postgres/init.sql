CREATE TABLE IF NOT EXISTS balances (
  ext        VARCHAR(20) PRIMARY KEY,
  credit_ar  BIGINT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS cdrs (
  id        BIGSERIAL PRIMARY KEY,
  ts        TIMESTAMP NOT NULL DEFAULT NOW(),
  caller    VARCHAR(20) NOT NULL,
  callee    VARCHAR(20) NOT NULL,
  billsec   INTEGER NOT NULL DEFAULT 0,
  cost_ar   BIGINT  NOT NULL DEFAULT 0
);

-- Quelques comptes de départ
INSERT INTO balances(ext, credit_ar) VALUES
('101', 0),('102',0),('103',0),('104',0),('105',0)
ON CONFLICT (ext) DO NOTHING;
