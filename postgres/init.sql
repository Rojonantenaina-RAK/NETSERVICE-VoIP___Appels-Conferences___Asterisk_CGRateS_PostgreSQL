-- Comptes SIP (démo)
CREATE TABLE sip_accounts (
  ext VARCHAR(10) PRIMARY KEY,
  secret VARCHAR(64) NOT NULL,
  callerid VARCHAR(64) NOT NULL
);

INSERT INTO sip_accounts(ext, secret, callerid)
VALUES
 ('101','101pass','User 101 <101>'),
 ('102','102pass','User 102 <102>'),
 ('103','103pass','User 103 <103>'),
 ('104','104pass','User 104 <104>'),
 ('105','105pass','User 105 <105>');

-- Solde en Ariary (prépayé)
CREATE TABLE balances (
  ext VARCHAR(10) PRIMARY KEY REFERENCES sip_accounts(ext),
  credit_ar BIGINT NOT NULL DEFAULT 0
);
INSERT INTO balances(ext, credit_ar) VALUES
 ('101',0),('102',0),('103',0),('104',0),('105',0);

-- CDR/CEL (ODBC adaptatifs)
CREATE TABLE cdr (
  calldate timestamp, clid varchar(80), src varchar(80), dst varchar(80),
  dcontext varchar(80), channel varchar(80), dstchannel varchar(80),
  lastapp varchar(80), lastdata varchar(80),
  duration integer, billsec integer, disposition varchar(45),
  amaflags integer, accountcode varchar(20), uniqueid varchar(32),
  userfield varchar(255)
);

CREATE TABLE cel (
  id serial primary key,
  eventtime timestamp, eventtype varchar(30), userdeftype varchar(255),
  cid_name varchar(80), cid_num varchar(80),
  cid_ani varchar(80), cid_rdnis varchar(80), cid_dnid varchar(80),
  exten varchar(80), context varchar(80), channame varchar(80),
  appname varchar(80), appdata varchar(80), amaflags integer,
  accountcode varchar(20), uniqueid varchar(32),
  linkedid varchar(32), peer varchar(80), userfield varchar(255)
);

-- Fonctions simples de recharge
CREATE OR REPLACE FUNCTION topup(ext_in varchar, amount bigint)
RETURNS bigint AS $$
DECLARE newbal bigint;
BEGIN
  UPDATE balances SET credit_ar = credit_ar + amount WHERE ext = ext_in;
  SELECT credit_ar INTO newbal FROM balances WHERE ext = ext_in;
  RETURN newbal;
END; $$ LANGUAGE plpgsql;

-- Débit après appel (2 Ar / sec)
CREATE OR REPLACE FUNCTION debit_after_call(ext_in varchar, billsec integer)
RETURNS bigint AS $$
DECLARE newbal bigint; cost bigint;
BEGIN
  cost := billsec * 2;
  UPDATE balances SET credit_ar = GREATEST(credit_ar - cost, 0) WHERE ext = ext_in;
  SELECT credit_ar INTO newbal FROM balances WHERE ext = ext_in;
  RETURN newbal;
END; $$ LANGUAGE plpgsql;
