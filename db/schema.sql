CREATE TABLE IF NOT EXISTS stav (id int PRIMARY KEY CHECK (id = 1), v bigint NOT NULL DEFAULT 1, stav jsonb NOT NULL DEFAULT '{}'::jsonb, tv jsonb NOT NULL DEFAULT '{}'::jsonb, tv_cas timestamptz);
INSERT INTO stav (id) VALUES (1) ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS denik (id uuid PRIMARY KEY, whisky text NOT NULL, datum date NOT NULL, znamka smallint CHECK (znamka BETWEEN 1 AND 10), s_kym text NOT NULL DEFAULT '', poznamka text NOT NULL DEFAULT '', vytvoreno timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS parovani (otisk text PRIMARY KEY, plati_do timestamptz NOT NULL);
CREATE TABLE IF NOT EXISTS pokusy (ip text NOT NULL, cas timestamptz NOT NULL DEFAULT now());
CREATE INDEX IF NOT EXISTS pokusy_ip_cas ON pokusy (ip, cas);
