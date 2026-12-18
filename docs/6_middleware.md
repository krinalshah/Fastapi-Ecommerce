# FastAPI Middleware

Middleware in FastAPI is a function or component that runs on every HTTP request before it reaches the endpoint and on every response before it is returned to the client.

It is commonly used for:
- Request and response logging.
- Authentication and authorization.
- Measuring API execution time.
- Adding custom response headers.
- CORS configuration.
- Request validation.

## Understand These Three Things

| Code | Meaning |
|---|---|
| `request` | Incoming HTTP request |
| `call_next(request)` | Pass request forward |
| `response` | Response returned from downstream processing |

**Important:** `await` is used because `call_next()` is asynchronous. It waits until downstream processing produces a response.

**Interview Answer:** `call_next()` is an asynchronous callable provided to HTTP middleware in FastAPI. It forwards the request to the next middleware or route handler and returns the response, allowing middleware to inspect or modify that response before sending it to the client.

## Basic Middleware Example

```python
from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start_time = time.time()

    # Before request reaches endpoint
    response = await call_next(request)

    # After endpoint returns response
    process_time = time.time() - start_time

    response.headers["X-Process-Time"] = str(process_time)

    return response


@app.get("/")
async def home():
    return {"message": "Hello World"}
```

## API Output

**Status Code:** `200 OK`

**Response Body:**

```json
{
  "message": "FastAPI is working!"
}
```

**Response Headers:**

```text
content-length: 33
content-type: application/json
date: Fri, 18 Dec 2026 06:33:24 GMT
server: uvicorn
x-process-time: 0.0006296634674072266
```

`X-Process-Time` represents the time taken to process the request.

---

## CORS Permission in FastAPI

**CORS (Cross-Origin Resource Sharing)** allows a frontend application running on a different origin (domain, port, or protocol) to access your FastAPI backend.

FastAPI provides `CORSMiddleware` to configure CORS permissions.

### 1. CORS Configuration

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def home():
    return {"message": "Hello World"}
```

### 2. Understanding CORS Parameters

| Parameter | Meaning |
|---|---|
| `allow_origins` | Specifies which frontend URLs can access the backend. |
| `allow_credentials` | Allows cookies and credentials. |
| `allow_methods` | Specifies permitted HTTP methods (GET, POST, PUT, DELETE, etc.). |
| `allow_headers` | Specifies which request headers are permitted. |

### 3. Allow All Origins

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. Example Frontend and Backend

- React frontend: `http://localhost:3000`
- FastAPI backend: `http://localhost:8000`

Add this to FastAPI:

```python
allow_origins=["http://localhost:3000"]
```

Now the React frontend is permitted to make cross-origin requests to FastAPI.

### 5. Interview Answer

CORS middleware in FastAPI is used to allow or restrict cross-origin HTTP requests from frontend applications. We configure it using `CORSMiddleware` and specify allowed origins, methods, headers, and credentials.