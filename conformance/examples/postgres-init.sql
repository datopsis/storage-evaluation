-- Source: datopsis/lakekeeper-ubi
-- Path: examples/postgres-init.sql
-- Commit: 9f6f0f663f6cee0e550e5358e9ed5504e18c6bc8
-- Changes: Provenance header only; fixture permissions and assertions unchanged.
-- Explicit one-time provisioning of a fresh development database, as postgres.
-- The password is read inside the container; never put it in SQL or argv.
\set ON_ERROR_STOP on
\set lakekeeper_password `cat /run/secrets/lakekeeper-password`
BEGIN;
CREATE ROLE lakekeeper LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
    NOREPLICATION NOBYPASSRLS PASSWORD :'lakekeeper_password';
ALTER DATABASE lakekeeper OWNER TO lakekeeper;
COMMIT;
\unset lakekeeper_password
-- Use the database image's packaged, opt-in initialization path.
\i /usr/share/lakekeeper/init.sql
