.PHONY: run stop build test migrate seed shell logs

# Start all services
run:
	docker compose up -d

# Stop all services
stop:
	docker compose down

# Build/rebuild containers
build:
	docker compose build

# Run tests
test:
	docker compose exec web pytest tests/ -v

# Run database migrations
migrate:
	docker compose exec web flask db upgrade

# Create a new migration
migration:
	docker compose exec web flask db migrate -m "$(msg)"

# Seed the database
seed:
	docker compose exec web flask seed

# Open a shell in the web container
shell:
	docker compose exec web flask shell

# View logs
logs:
	docker compose logs -f

# View logs for a specific service
logs-%:
	docker compose logs -f $*

# Reset database
db-reset:
	docker compose exec web flask db downgrade base
	docker compose exec web flask db upgrade
	docker compose exec web flask seed

# Dev: run Flask locally (requires local Postgres + Redis)
dev:
	flask run --debug --port 5000
