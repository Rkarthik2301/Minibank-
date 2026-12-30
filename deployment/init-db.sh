#!/bin/bash

set -e

echo "Creating MiniBank database user..."

psql \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=app_user="$MINIBANK_DB_USER" \
    --set=app_password="$MINIBANK_DB_PASSWORD" \
    --set=app_db="$MINIBANK_DB_NAME" \
    <<'SQL'
CREATE ROLE :"app_user"
WITH LOGIN PASSWORD :'app_password';

CREATE DATABASE :"app_db"
OWNER :"app_user";
SQL

echo "Creating MiniBank tables..."

psql \
    --username "$MINIBANK_DB_USER" \
    --dbname "$MINIBANK_DB_NAME" \
    --set=ON_ERROR_STOP=1 \
    --file=/schema/schema.sql

echo "MiniBank database initialization completed."