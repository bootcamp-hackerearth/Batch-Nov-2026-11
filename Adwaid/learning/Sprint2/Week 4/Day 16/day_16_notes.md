# Flask Basics and HTTP Essentials

## Introduction

HTTP (HyperText Transfer Protocol) is the communication protocol used between clients and servers. Flask is a lightweight Python web framework used to build web applications and REST APIs.

---

# HTTP Basics

## What is HTTP?

HTTP is a request-response protocol.

```text
Client  ----Request---->  Server
Client  <---Response----  Server
```

Example:

```http
GET /users/1 HTTP/1.1
```

Response:

```http
HTTP/1.1 200 OK
```

---

# Anatomy of an HTTP Request

An HTTP request consists of:

## 1. Method

Specifies the action.

Examples:

- GET
- POST
- PUT
- PATCH
- DELETE

## 2. Path

Resource location.

Example:

```text
/api/v1/trainees
```

## 3. Query Parameters

Example:

```text
/api/v1/trainees?status=active
```

## 4. Headers

Metadata about the request.

Example:

```http
Accept: application/json
Authorization: Bearer token
```

## 5. Body

Data sent to the server.

Example:

```json
{
    "name": "Alice",
    "score": 90
}
```

---

# Anatomy of an HTTP Response

A response contains:

## 1. Status Line

```http
HTTP/1.1 200 OK
```

## 2. Headers

```http
Content-Type: application/json
```

## 3. Body

```json
{
    "id": 1,
    "name": "Alice"
}
```

---

# Statelessness

HTTP is stateless.

This means:

- Server does not remember previous requests.
- Every request must contain all required information.
- Authentication tokens are usually sent with each request.

Example:

```http
Authorization: Bearer token
```

---

# HTTP Methods

## GET

Retrieve resources.

Example:

```http
GET /api/v1/trainees
```

Idempotent: ✅ Yes

---

## POST

Create a new resource.

Example:

```http
POST /api/v1/trainees
```

Idempotent: ❌ No

---

## PUT

Replace an entire resource.

Example:

```http
PUT /api/v1/trainees/1
```

Idempotent: ✅ Yes

---

## PATCH

Update part of a resource.

Example:

```http
PATCH /api/v1/trainees/1
```

Idempotent: ❌ Usually No

---

## DELETE

Delete a resource.

Example:

```http
DELETE /api/v1/trainees/1
```

Idempotent: ✅ Yes

---

# Idempotency

Idempotent means performing the same request multiple times results in the same final state.

Example:

```http
DELETE /trainees/5
DELETE /trainees/5
```

Resource remains deleted.

Not idempotent:

```http
POST /trainees
POST /trainees
```

Creates multiple resources.

---

# HTTP Status Codes

## 2xx Success

### 200 OK

Request succeeded.

### 201 Created

Resource created successfully.

### 204 No Content

Success but no response body.

---

## 4xx Client Errors

### 400 Bad Request

Invalid request.

### 401 Unauthorized

Authentication missing or invalid.

### 403 Forbidden

Access denied.

### 404 Not Found

Resource not found.

### 409 Conflict

Conflict with existing data.

### 422 Unprocessable Entity

Validation failed.

---

## 5xx Server Errors

### 500 Internal Server Error

Server-side failure.

---

# HTTP Headers

## Content-Type

Specifies body format.

```http
Content-Type: application/json
```

## Accept

Specifies expected response format.

```http
Accept: application/json
