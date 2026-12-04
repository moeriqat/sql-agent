CREATE ROLE agent LOGIN PASSWORD 'agent_dev_only';
GRANT USAGE ON SCHEMA public TO agent;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent;
ALTER ROLE agent SET default_transaction_read_only = on;
ALTER ROLE agent SET statement_timeout = '10s';
