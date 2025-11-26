# Deployment Guide - DigitalOcean App Platform

This guide covers deploying the Avatar-Backend Django application to DigitalOcean App Platform with Docker.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Local Docker Testing](#local-docker-testing)
- [DigitalOcean App Platform Setup](#digitalocean-app-platform-setup)
- [Environment Variables](#environment-variables)
- [Database Setup](#database-setup)
- [Deployment Steps](#deployment-steps)
- [Post-Deployment Verification](#post-deployment-verification)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

- ✅ DigitalOcean account
- ✅ GitHub repository connected to DigitalOcean
- ✅ Docker installed locally (for testing)
- ✅ Git installed

---

## Local Docker Testing

Before deploying to DigitalOcean, test your Docker setup locally:

### 1. Build the Docker Image

```bash
docker build -t avatar-backend .
```

### 2. Run with Docker Compose

```bash
docker-compose up
```

This will start:
- PostgreSQL database with pgvector extension (port 5432)
- Django application (port 8000)

### 3. Test the Application

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/
- **Health Check**: http://localhost:8000/health/
- **Admin Panel**: http://localhost:8000/admin/

### 4. Run Migrations

```bash
# In a new terminal
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### 5. Stop the Containers

```bash
docker-compose down
```

---

## DigitalOcean App Platform Setup

### Step 1: Create New App

1. Log in to [DigitalOcean](https://cloud.digitalocean.com/)
2. Navigate to **Apps** in the left sidebar
3. Click **Create App**
4. Select **GitHub** as the source
5. Choose your repository: `Bassanthossamxx/Avatar-Backend`
6. Select the branch: `main`
7. Click **Next**

### Step 2: Configure Resources

DigitalOcean will auto-detect your app. You have two options:

#### Option A: Use the App Spec File (Recommended)

1. Click **Edit App Spec**
2. Replace the content with the contents of `.do/app.yaml`
3. Click **Save**

#### Option B: Manual Configuration

1. **Web Service**:
   - Name: `web`
   - Build Command: 
     ```bash
     pip install -r requirements.txt && python manage.py collectstatic --noinput
     ```
   - Run Command:
     ```bash
     gunicorn --bind 0.0.0.0:8000 --workers 4 --timeout 120 config.wsgi:application
     ```
   - HTTP Port: `8000`
   - Instance Size: `Basic XXS` (or higher based on needs)

2. **Database** (if using DigitalOcean managed database):
   - Click **Add Resource** → **Database**
   - Engine: **PostgreSQL**
   - Version: **16**
   - Name: `avatar-db`
   - Cluster: Create new cluster `avatar-postgres`

### Step 3: Configure Environment Variables

Click on the **web** service, then go to **Environment Variables**:

| Variable | Value | Type |
|----------|-------|------|
| `SECRET_KEY` | Generate a secure random key | Secret |
| `DEBUG` | `False` | Plain Text |
| `ALLOWED_HOSTS` | `*` | Plain Text |
| `DATABASE_URL` | Auto-filled if using DO database | Secret |

**Generate SECRET_KEY**:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

> [!IMPORTANT]
> If using DigitalOcean managed database, the `DATABASE_URL` will be automatically set. If using external database (like NeonDB), manually add the connection string.

### Step 4: Review and Deploy

1. Review all settings
2. Click **Create Resources**
3. Wait for the build and deployment (5-10 minutes)

---

## Environment Variables

### Required Variables

```env
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=*
DATABASE_URL=postgresql://user:password@host:5432/database
```

### Optional Variables

```env
# If you need specific allowed hosts
ALLOWED_HOSTS=yourdomain.com,*.yourdomain.com

# Custom database settings (if not using DATABASE_URL)
DB_NAME=avatar_db
DB_USER=postgres
DB_PASSWORD=yourpassword
DB_HOST=db.example.com
DB_PORT=5432
```

---

## Database Setup

### Option 1: DigitalOcean Managed PostgreSQL (Recommended)

✅ Automatic backups
✅ Automatic updates
✅ High availability
✅ pgvector extension supported

The database will be automatically created and connected when you add it as a resource in App Platform.

### Option 2: External Database (NeonDB, etc.)

If using an external PostgreSQL database:

1. Ensure pgvector extension is installed:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

2. Add the `DATABASE_URL` to environment variables in this format:
   ```
   postgresql://username:password@host:5432/database?sslmode=require
   ```

### Run Migrations

After deployment, you need to run migrations:

1. Go to **Console** tab in your app
2. Select the `web` component
3. Click **Console** button
4. Run:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

---

## Deployment Steps

### Initial Deployment

1. ✅ Push your code to GitHub
2. ✅ Create App on DigitalOcean App Platform
3. ✅ Configure environment variables
4. ✅ Add database resource
5. ✅ Deploy
6. ✅ Run migrations via console
7. ✅ Create superuser

### Subsequent Deployments

App Platform automatically deploys when you push to the `main` branch.

```bash
git add .
git commit -m "Your changes"
git push origin main
```

DigitalOcean will automatically:
1. Pull the latest code
2. Build the Docker image
3. Run migrations (if configured)
4. Deploy the new version

---

## Post-Deployment Verification

### 1. Check Application Health

Visit your app URL (provided by DigitalOcean):
```
https://your-app-name.ondigitalocean.app/health/
```

Expected response:
```json
{
  "status": "healthy",
  "service": "avatar-backend"
}
```

### 2. Check Swagger Documentation

```
https://your-app-name.ondigitalocean.app/
```

### 3. Check Admin Panel

```
https://your-app-name.ondigitalocean.app/admin/
```

### 4. Test API Endpoints

Use the Swagger UI or curl:
```bash
curl https://your-app-name.ondigitalocean.app/health/
```

---

## Troubleshooting

### Build Failures

**Issue**: Build fails during `pip install`

**Solution**: 
- Check `requirements.txt` for syntax errors
- Ensure all package versions are compatible
- Check build logs in DigitalOcean dashboard

### Database Connection Issues

**Issue**: `could not connect to server`

**Solution**:
- Verify `DATABASE_URL` is correctly set
- Ensure database is in the same region as the app
- Check database firewall rules
- Verify pgvector extension is installed

### Static Files Not Loading

**Issue**: CSS/JS files return 404

**Solution**:
- Ensure `collectstatic` runs in build command
- Verify WhiteNoise is in `MIDDLEWARE`
- Check `STATIC_ROOT` and `STATIC_URL` settings

### Application Crashes

**Issue**: App keeps restarting

**Solution**:
- Check application logs in DigitalOcean dashboard
- Verify all environment variables are set
- Check for missing dependencies
- Ensure `SECRET_KEY` is set

### Health Check Failures

**Issue**: Health check endpoint returns errors

**Solution**:
- Verify `/health/` endpoint is accessible
- Check if gunicorn is running on correct port (8000)
- Review application logs

---

## Useful Commands

### View Logs
```bash
# In DigitalOcean Console
tail -f /var/log/app.log
```

### Run Django Management Commands
```bash
# In DigitalOcean Console
python manage.py migrate
python manage.py createsuperuser
python manage.py shell
```

### Restart Application
Go to DigitalOcean dashboard → Your App → Settings → Force Rebuild and Deploy

---

## Custom Domain Setup

1. Go to your app in DigitalOcean
2. Click **Settings** → **Domains**
3. Click **Add Domain**
4. Enter your domain name
5. Add the provided DNS records to your domain registrar
6. Update `ALLOWED_HOSTS` if needed:
   ```env
   ALLOWED_HOSTS=yourdomain.com,*.ondigitalocean.app
   ```

---

## Scaling

### Vertical Scaling (Increase Resources)
1. Go to app settings
2. Change instance size (Basic XXS → Basic XS → Professional)

### Horizontal Scaling (More Instances)
1. Go to app settings
2. Increase instance count

---

## Security Recommendations

- ✅ Use strong `SECRET_KEY`
- ✅ Set `DEBUG=False` in production
- ✅ Use managed database with automatic backups
- ✅ Enable SSL/HTTPS (automatic with App Platform)
- ✅ Regularly update dependencies
- ✅ Use environment variables for sensitive data
- ✅ Enable database connection pooling for better performance

---

## Support

- **DigitalOcean Docs**: https://docs.digitalocean.com/products/app-platform/
- **Django Deployment**: https://docs.djangoproject.com/en/stable/howto/deployment/
- **Gunicorn**: https://docs.gunicorn.org/

---

## Quick Reference

### App Platform Dashboard
```
https://cloud.digitalocean.com/apps
```

### Your App URL (after deployment)
```
https://your-app-name.ondigitalocean.app
```

### Important Endpoints
- Health: `/health/`
- Admin: `/admin/`
- API Docs: `/api/docs/`
- Swagger: `/`
