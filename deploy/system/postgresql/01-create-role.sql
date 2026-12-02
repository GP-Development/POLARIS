-- POLARIS PostgreSQL 16: create the one login role, and nothing else.   [privileged file]
-- Run by docs/runbook.md, "Host hardening (M0)", step 7, as the postgres OS user.
--
-- Serves: supports S1. polaris_rw can log in (through the peer map) but holds no extra
-- rights: it cannot create databases or roles, is not a superuser, cannot replicate and
-- bypasses no row security. It has no password, so there is nothing to steal or leak.
-- It owns no database and no schema yet: those belong to M1's 0001_init.sql, which must
-- not create this role again (it already exists after this step).
CREATE ROLE polaris_rw WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
