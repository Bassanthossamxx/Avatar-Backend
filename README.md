# Avatar-Backend
A scalable Django + pgvector backend for storing and retrieving business knowledge in vector form.  
This service is designed as the core knowledge engine powering AI avatars, chatbots, and smart kiosks in a multi-tenant SaaS platform.

The backend exposes APIs for:
- Storing embeddings (upsert)
- Querying embeddings for relevant context
- Managing business clients (tenants)
- Linking kiosk devices to clients
- Providing client-specific configuration to frontend apps

## Overview

Modern AI systems require fast and accurate access to structured business knowledge.  
This backend acts as the Vector Store Layer in the AI pipeline:

1. AI Core extracts text from PDFs and documents  
2. AI Core generates embeddings  
3. Embeddings are upserted into this backend  
4. When a user asks a question, AI Core queries this service  
5. The service returns the most relevant content chunks  
6. AI Core uses them to generate accurate responses

This backend is the central knowledge engine behind AI-powered kiosks or avatars.

## Key Features

### Vector Store (pgvector)
- High-performance similarity search  
- Supports cosine, L2, and inner product  
- Fully compatible with NeonDB (serverless PostgreSQL)

### Multi-Tenant (SaaS-Ready)
- Each business (restaurant, hotel, hospital, etc.) has isolated data  
- Isolation via `client_id` and API keys  
- Each client uploads their own knowledge base

### Built for AI Agents
- Designed for real-time AI avatars, chatbots, and kiosk assistants  
- Backend handles only knowledge retrieval, not LLM processing

### Secure and Production-Ready
- API key authentication  
- Dockerized deployment  
- Gunicorn and Nginx setup  
- Production deployments on DigitalOcean  
- Supports NeonDB as the managed database layer

## Tech Stack

- Django + Django REST Framework  
- PostgreSQL (NeonDB)  
- pgvector extension  
- Docker, Gunicorn, Nginx  
- DigitalOcean deployment  
- Modular architecture for enterprise SaaS

## Environment Variables

Example `.env`:

```

DJANGO_SECRET_KEY=
DATABASE_URL=
DEBUG=False
API_KEY_SECRET=
ALLOWED_HOSTS=*
```

