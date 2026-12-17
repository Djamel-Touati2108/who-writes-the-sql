-- Base roles to create BEFORE restoring the dumps (the dumps carry the grants, not the roles).
-- agent_c1..c3 and agent_h are made by exp6/bin/capply and exp3/db/build_hybrid_db.py; acme_reader by exp10/db/load_acme.py.
-- Taken from the live cluster with pg_dumpall --roles-only on 2026-12-14. No passwords: access is trust on localhost.
CREATE ROLE agent;
ALTER ROLE agent WITH NOSUPERUSER INHERIT NOCREATEROLE NOCREATEDB LOGIN NOREPLICATION NOBYPASSRLS;
CREATE ROLE agent_ro;
ALTER ROLE agent_ro WITH NOSUPERUSER INHERIT NOCREATEROLE NOCREATEDB LOGIN NOREPLICATION NOBYPASSRLS;
CREATE ROLE w2_reader;
ALTER ROLE w2_reader WITH NOSUPERUSER INHERIT NOCREATEROLE NOCREATEDB LOGIN NOREPLICATION NOBYPASSRLS;
ALTER ROLE agent_ro SET statement_timeout TO '30s';
ALTER ROLE agent_ro SET default_transaction_read_only TO 'on';
ALTER ROLE w2_reader SET default_transaction_read_only TO 'on';
