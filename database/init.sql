CREATE TABLE IF NOT EXISTS tasks (
    id         SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    done       BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP    NOT NULL DEFAULT NOW(),
    priority   VARCHAR(50)  NOT NULL DEFAULT 'medium',
    owner      VARCHAR(50)  NOT NULL DEFAULT '',
    release    VARCHAR(50)  NOT NULL DEFAULT 'v1.0'
);

INSERT INTO tasks (title, done) VALUES
    ('Build the Docker images', TRUE),
    ('Run the stack with Docker Compose', FALSE),
    ('Put the app behind the Load Balancer', FALSE);

ALTER TABLE tasks ADD COLUMN IF NOT EXISTS due_date VARCHAR(50) NOT NULL DEFAULT '';
CREATE TABLE IF NOT EXISTS projects (id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, info VARCHAR(200) NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS members (id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, info VARCHAR(200) NOT NULL DEFAULT '');
INSERT INTO projects (name, info) VALUES ('v1.0', 'First release');
INSERT INTO members (name, info) VALUES ('Ali', 'Developer'), ('Sara', 'Tester');
