# Custom PostgreSQL image: official Postgres + our schema/seed data.
FROM postgres:16-alpine

# Any .sql file in this folder runs automatically the FIRST time the
# container starts with an empty data directory (i.e. an empty volume).
COPY init.sql /docker-entrypoint-initdb.d/init.sql

EXPOSE 5432
