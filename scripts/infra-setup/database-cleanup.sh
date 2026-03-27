#!/bin/bash

# Database cleanup script for ECS task
# This script runs inside the ECS container to clean all database tables and data

set -euo pipefail

echo "🔷 Starting database cleanup task..."

# Install AWS CLI
echo "📦 Installing AWS CLI..."
apt-get update -qq
apt-get install -y -qq awscli

# Get database credentials from SSM
echo "🔑 Getting database credentials from SSM..."
DB_USER=$(aws ssm get-parameter --name '/db/user' --with-decryption --query 'Parameter.Value' --output text)
DB_PASSWORD=$(aws ssm get-parameter --name '/db/password' --with-decryption --query 'Parameter.Value' --output text)

# Validate credentials
echo "✅ DB_USER length: $(echo -n "$DB_USER" | wc -c)"
echo "✅ DB_PASSWORD length: $(echo -n "$DB_PASSWORD" | wc -c)"

# Set PostgreSQL password
export PGPASSWORD="$DB_PASSWORD"

# Test database connection
echo "🔌 Testing database connection..."
if ! psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c 'SELECT 1;' > /dev/null; then
    echo "❌ Database connection failed"
    exit 1
fi
echo "✅ Database connection successful"

# Show current tables
echo "📋 Listing current tables..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT 'Table: ' || tablename || ' (Schema: ' || schemaname || ')' as table_info
    FROM pg_tables 
    WHERE schemaname = 'public'
    ORDER BY tablename;
" || echo "No tables found"

# Execute database cleanup
echo "🧹 Executing database cleanup (tables and data only)..."

# First, terminate all other connections
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT pg_terminate_backend(pid)
    FROM pg_stat_activity
    WHERE datname = current_database() AND pid <> pg_backend_pid();
"

# Clean up database objects
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" << 'SQL_EOF'
DO $$ 
DECLARE
    r RECORD;
BEGIN
    -- Drop all tables in the public schema
    FOR r IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public') 
    LOOP
        EXECUTE format('DROP TABLE IF EXISTS public.%I CASCADE', r.tablename);
        RAISE NOTICE 'Dropped table: %', r.tablename;
    END LOOP;
    
    -- Drop all sequences in the public schema
    FOR r IN (SELECT sequencename FROM pg_sequences WHERE schemaname = 'public') 
    LOOP
        EXECUTE format('DROP SEQUENCE IF EXISTS public.%I CASCADE', r.sequencename);
        RAISE NOTICE 'Dropped sequence: %', r.sequencename;
    END LOOP;
    
    -- Drop all views in the public schema
    FOR r IN (SELECT viewname FROM pg_views WHERE schemaname = 'public') 
    LOOP
        EXECUTE format('DROP VIEW IF EXISTS public.%I CASCADE', r.viewname);
        RAISE NOTICE 'Dropped view: %', r.viewname;
    END LOOP;
    
    -- Drop all functions in the public schema
    FOR r IN (SELECT proname, pg_get_function_identity_arguments(oid) as args 
              FROM pg_proc 
              WHERE pronamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'public')) 
    LOOP
        EXECUTE format('DROP FUNCTION IF EXISTS public.%I(%s) CASCADE', r.proname, r.args);
        RAISE NOTICE 'Dropped function: %', r.proname;
    END LOOP;
    
    -- Drop all custom types in the public schema
    FOR r IN (SELECT typname FROM pg_type 
              WHERE typnamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'public') 
              AND typtype = 'c') 
    LOOP
        EXECUTE format('DROP TYPE IF EXISTS public.%I CASCADE', r.typname);
        RAISE NOTICE 'Dropped type: %', r.typname;
    END LOOP;
    
    -- Drop flyway schema history table if it exists
    DROP TABLE IF EXISTS public.flyway_schema_history CASCADE;
    
    RAISE NOTICE 'Database cleanup completed';
END $$;
SQL_EOF

# Verify cleanup
echo "🔍 Verifying database cleanup..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT 'Tables remaining: ' || count(*) as table_count
    FROM pg_tables 
    WHERE schemaname = 'public';
"

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT 'Sequences remaining: ' || count(*) as sequence_count
    FROM pg_sequences 
    WHERE schemaname = 'public';
"

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT 'Views remaining: ' || count(*) as view_count
    FROM pg_views 
    WHERE schemaname = 'public';
"

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "
    SELECT 'Database: ' || current_database() || ' (still exists)' as database_status;
"

echo "🎉 Database cleanup completed successfully!"
echo "✅ Database preserved, all tables and data removed"