# Quick Start - Docker Testing

This guide helps you quickly test the Docker setup locally before deploying to DigitalOcean.

## Prerequisites

- Docker installed
- Docker Compose installed
- Database URL (from NeonDB, DigitalOcean, or any PostgreSQL with pgvector)

## Setup

### 1. Configure Environment Variables

Copy the example file and add your database URL:

```bash
cp .env.example .env
```

Edit `.env` and add your actual database connection:
```env
DATABASE_URL=postgresql://user:password@host:5432/database
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=*
```


### 2. Build and Run

```bash
# Build and start the application
docker-compose up --build
```

This will start the Django application on port 8000.

### 3. Run Migrations (First Time Only)

Open a new terminal and run:

```bash
# Run database migrations
docker-compose exec web python manage.py migrate

# Create superuser for admin access
docker-compose exec web python manage.py createsuperuser
```

### 4. Test the Application

Open your browser and visit:

- **Swagger UI**: http://localhost:8000/
- **Health Check**: http://localhost:8000/health/
- **Admin Panel**: http://localhost:8000/admin/

Expected health check response:
```json
{
  "status": "healthy",
  "service": "avatar-backend"
}
```

### 5. Stop the Application

```bash
# Stop and remove containers
docker-compose down
```

## Troubleshooting

### Port Already in Use

If port 8000 or 5432 is already in use:

```bash
# Check what's using the port
netstat -ano | findstr :8000

# Kill the process or change port in docker-compose.yml
```

### Database Connection Issues

```bash
# Check if database is healthy
docker-compose ps

# View database logs
docker-compose logs db

# View web app logs
docker-compose logs web
```

### Reset Everything

```bash
# Stop all containers and remove volumes
docker-compose down -v

# Rebuild from scratch
docker-compose up --build
```

## Next Steps

Once local testing is successful, proceed to [DEPLOYMENT.md](./DEPLOYMENT.md) for DigitalOcean App Platform deployment.
