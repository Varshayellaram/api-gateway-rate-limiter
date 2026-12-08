
# API Gateway & Rate Limiting Service

A lightweight API Gateway built using FastAPI, MongoDB, and Redis that provides API key authentication and rate limiting for client requests.

## Problem Statement

When multiple clients access an API, the service needs a way to authenticate requests and prevent excessive traffic.

This project addresses that problem by implementing:

- API key-based client authentication.
- Client-specific rate limits.
- Redis-based request counting.
- Atomic rate-limit enforcement using Lua scripts.
- HTTP 429 responses when clients exceed their limits.
- HTTP 503 responses when the rate-limiting service is unavailable.


## Architecture

```text
                  Client Request
                       |
                       v
                FastAPI Gateway
                       |
                       v
               API Key Validation
                       |
                       v
                  MongoDB
             (Client & API Key Data)
                       |
                       v
                Rate Limiter
                       |
                       v
                    Redis
             (Request Counters)
                       |
              +--------+--------+
              |                 |
           Allowed           Rejected
              |                 |
              v                 v
        Protected API       HTTP 429
          Endpoint
              |
              v
         HTTP 200
```

### Request Flow

1. Client sends a request with an API key in the `X-API-Key` header.
2. FastAPI middleware validates the API key against MongoDB.
3. The gateway retrieves the client's rate-limit policy.
4. Redis tracks request counts using an atomic Lua script.
5. If the request is within the limit, it reaches the protected endpoint.
6. If the limit is exceeded, the gateway returns HTTP 429.
7. If Redis is unavailable, the gateway fails closed and returns HTTP 503.


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | API development and middleware |
| MongoDB | Stores client information and API key hashes |
| Redis | Stores request counters and expiration times |
| PyMongo | MongoDB integration |
| Redis-py | Redis integration |
| Lua | Atomic rate-limit operations |
| Pytest | Automated testing |
| Docker | Containerization |
| Docker Compose | Runs application and databases together |
| GitHub Actions | Continuous Integration (CI) |

## Key Design Decisions

### 1. API Key Hashing
- API keys are generated using Python's `secrets` module.
- SHA-256 hashes are stored in MongoDB instead of plaintext API keys.

### 2. Fixed Window Rate Limiting
- Each client has an independent request counter.
- Redis automatically expires counters after the configured time window.

### 3. Atomic Operations
- Redis Lua scripts execute increment and initial expiration together.
- This prevents concurrent requests from bypassing the rate limit due to separate counter operations.

### 4. Fail-Closed Strategy
- If Redis becomes unavailable, the gateway returns HTTP 503.
- Requests are not allowed through without successful rate-limit enforcement.


## API Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/` | Root endpoint | Not required |
| GET | `/health` | Health check | Not required |
| GET | `/protected` | Access protected resource | API key required |
| GET | `/docs` | Interactive Swagger documentation | Not required |

## Authentication

Clients must provide their API key using the `X-API-Key` HTTP header.

Example:

```http
GET /protected HTTP/1.1
Host: localhost:8000
X-API-Key: YOUR_API_KEY
```

## Response Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 401 | Missing or invalid API key |
| 403 | API key is disabled |
| 429 | Rate limit exceeded |
| 503 | Rate-limiting service unavailable |

## Rate Limit Response

When a client exceeds its configured limit, the gateway returns:

```json
{
  "detail": "Rate limit exceeded"
}
```

The response also includes:

- `Retry-After`
- `X-RateLimit-Limit`
- `X-RateLimit-Remaining`

These headers communicate the rate-limit policy and when the client can retry.


## Installation and Setup

### Prerequisites

- Python 3.11+
- Docker Desktop
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/api-gateway-rate-limiter.git

cd api-gateway-rate-limiter
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=api_gateway
REDIS_HOST=localhost
REDIS_PORT=6379
```

### 3. Start the Application

Build and start all services:

```bash
docker compose up --build -d
```

This starts:
- FastAPI application
- MongoDB
- Redis

### 4. Verify Running Containers

```bash
docker compose ps
```

### 5. Access API Documentation

Open:

http://localhost:8000/docs

### 6. Stop the Application

```bash
docker compose down
```


## Testing

The project uses Pytest for automated testing.

Run all tests locally:

```bash
python -m pytest -v
```

### Test Coverage

| Test Area | What is Tested |
|---|---|
| API Key Security | Key generation and hashing |
| Rate Limiting | Request limits and enforcement |
| Authentication | Missing, invalid and disabled API keys |
| API Access | Successful authenticated requests |
| Failure Handling | Redis unavailability |
| HTTP Responses | 401, 403, 429 and 503 status codes |

### Continuous Integration

GitHub Actions automatically runs the test suite when code is pushed to the `main` branch or a pull request targets `main`.

The workflow:
1. Checks out the repository.
2. Sets up Python 3.11.
3. Starts MongoDB and Redis services.
4. Installs project dependencies.
5. Runs the complete Pytest suite.

## Project Status

- [x] API key authentication
- [x] Client-specific rate limiting
- [x] Redis atomic operations using Lua
- [x] Fixed-window expiration
- [x] Concurrent request handling
- [x] Failure handling
- [x] Automated tests
- [x] Docker Compose
- [x] GitHub Actions CI


## Limitations and Future Improvements

This project implements a learning-scale API gateway. The following improvements could make it more production-ready:

- **Advanced Rate Limiting:** Implement sliding-window and token-bucket algorithms.
- **Distributed Deployment:** Support multiple gateway instances behind a load balancer.
- **Monitoring:** Add Prometheus metrics and Grafana dashboards.
- **Health Checks:** Monitor MongoDB and Redis availability independently.
- **API Key Management:** Add key rotation, expiration and revocation workflows.
- **Database Optimization:** Add indexes and improve client lookup performance.
- **Security:** Add HTTPS, request logging and stronger operational safeguards.

## Learning Outcomes

Through this project, I gained practical experience with:

- Building API middleware using FastAPI.
- Implementing API key authentication.
- Designing client-specific rate-limiting policies.
- Using Redis Lua scripts for atomic operations.
- Handling concurrent requests and service failures.
- Writing automated tests with Pytest.
- Containerizing applications using Docker.
- Automating tests through GitHub Actions.
