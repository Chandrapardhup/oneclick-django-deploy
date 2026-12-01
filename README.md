# OneClick Django Deploy

Production-ready **Django + Django REST Framework + PostgreSQL** service containerized with **Docker Compose** (Gunicorn, non-root user, health checks, persistent storage) and configured for **AWS ECS Fargate** + **GitHub Actions CI/CD** (OIDC, Trivy scan, ECR, approval-gated deploy).

## Architecture

```mermaid
flowchart LR
    Client["Client"] -->|HTTPS| ALB["AWS Application Load Balancer"]
    ALB --> ECS["ECS Fargate (Django + Gunicorn, non-root)"]
    ECS -->|PostgreSQL| RDS["Amazon RDS PostgreSQL"]
    ECS -->|Secrets| SM["AWS Secrets Manager"]
    ECS -->|Logs| CW["Amazon CloudWatch"]
```

## Local & Docker Setup

1. Copy `.env.example` to `.env` and set strong values for `SECRET_KEY` and `DB_PASSWORD`:
   ```bash
   cp .env.example .env
   ```
2. Build and start the stack:
   ```bash
   docker compose up -d --build
   ```
3. Verify endpoints:
   - `GET http://localhost:8006/` -> `{"status": "Vachesanu ra Bulloda "}`
   - `GET http://localhost:8006/health/` -> `{"status": "healthy", "database": "connected"}`

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DJANGO_ENV` | `development` or `production` | `production` |
| `SECRET_KEY` | Django secret key (required in production) | — |
| `DEBUG` | Enable debug mode | `False` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins | `http://localhost:8006` |
| `DB_NAME` | PostgreSQL database name | `oneclick_django` |
| `DB_USER` | PostgreSQL user | `postgres` |
| `DB_PASSWORD` | PostgreSQL password (required) | — |
| `DB_HOST` | PostgreSQL host | `db` |
| `DB_PORT` | PostgreSQL port | `5432` |

## Testing

Run tests inside the running container:
```bash
docker compose exec web python manage.py test --verbosity=2
```
Or locally with SQLite:
```bash
DJANGO_ENV=development DB_ENGINE=sqlite SECRET_KEY=test python manage.py test --verbosity=2
```

## CI/CD & AWS Deployment

- `.github/workflows/deploy.yml` runs `flake8` linting, `python manage.py test`, Docker build, Trivy vulnerability scan (`CRITICAL,HIGH`), and (on `main` push after `production` environment approval) authenticates via **GitHub OIDC** (`AWS_DEPLOY_ROLE_ARN`), pushes to **Amazon ECR**, and updates **ECS Fargate**.
- `aws/ecs-task-definition.json` configures ECS Fargate with **Amazon RDS PostgreSQL**, **AWS Secrets Manager** (`oneclick-django/prod`), **CloudWatch Logs** (`/ecs/oneclick-django-deploy`), and an **HTTPS Application Load Balancer** target health check on `/health/`.

## Troubleshooting & Rollback

- **View logs**: `docker compose logs -f web db`
- **Restart stack**: `docker compose restart`
- **Rollback**: Redeploy the previous ECR image tag in ECS or `git revert <commit>` and push to `main`.
