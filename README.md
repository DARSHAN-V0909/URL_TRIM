# 🔗 Distributed URL Shortener

A lightweight, production-ready URL shortening service built with **FastAPI**, **SQLAlchemy**, and **SQLite**. Inspired by services like Bitly, it converts long URLs into short, shareable links and tracks click analytics.

---

## 📐 Architecture

```
distributed-url-shortener/
│
├── app/
│   ├── __init__.py       # Package marker
│   ├── main.py           # FastAPI app, route handlers
│   ├── database.py       # SQLAlchemy engine, session factory, Base
│   ├── models.py         # ORM model: URL table
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── crud.py           # Database CRUD operations
│   └── utils.py          # Short-code generator
│
├── requirements.txt      # Python dependencies
├── README.md             # This file
└── .gitignore
```

### How It Works

```
Client                     FastAPI App                    SQLite DB
  │                             │                              │
  │  POST /shorten              │                              │
  │ ─────────────────────────►  │                              │
  │                             │  INSERT url record           │
  │                             │ ────────────────────────►    │
  │  { short_url: "…/aB3kX9q" } │                              │
  │ ◄─────────────────────────  │                              │
  │                             │                              │
  │  GET /aB3kX9q               │                              │
  │ ─────────────────────────►  │  SELECT + increment visits   │
  │                             │ ────────────────────────►    │
  │  HTTP 307 → original URL    │                              │
  │ ◄─────────────────────────  │                              │
```

**Key design decisions:**

| Decision | Rationale |
|---|---|
| SQLite | Zero-config, file-based; swap for PostgreSQL via `DATABASE_URL` env var |
| 7-char alphanumeric codes | 62^7 ≈ 3.5 trillion possible codes |
| Idempotent `POST /shorten` | Re-submitting the same long URL returns the existing record |
| Stats route before redirect | FastAPI route order ensures `/stats/{code}` isn't swallowed by `/{code}` |

---

## ⚙️ Installation

### Prerequisites

- Python 3.10+
- `pip`

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-username/distributed-url-shortener.git
cd distributed-url-shortener

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Running the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server starts at **http://localhost:8000**.

Interactive API docs (Swagger UI) are available at **http://localhost:8000/docs**.

---

## 📡 API Reference

### `POST /shorten` — Create a short URL

**Request body:**

```json
{
  "url": "https://www.example.com/some/very/long/path?query=param",
  "custom_code": "mylink"   // optional
}
```

**Response `201 Created`:**

```json
{
  "short_code": "mylink",
  "short_url": "http://localhost:8000/mylink",
  "original_url": "https://www.example.com/some/very/long/path?query=param",
  "created_at": "2024-11-01T10:30:00Z"
}
```

---

### `GET /{short_code}` — Redirect to original URL

Performs an HTTP **307 Temporary Redirect** to the original URL and increments the visit counter.

---

### `GET /stats/{short_code}` — Get link analytics

**Response `200 OK`:**

```json
{
  "short_code": "mylink",
  "original_url": "https://www.example.com/some/very/long/path?query=param",
  "visit_count": 42,
  "created_at": "2024-11-01T10:30:00Z"
}
```

---

## 🧪 Example Requests (curl)

```bash
# Create a short URL (auto-generated code)
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.wikipedia.org/wiki/URL_shortening"}'

# Create a short URL with a custom code
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://fastapi.tiangolo.com", "custom_code": "fastapi"}'

# Follow a redirect (use -L to follow)
curl -L http://localhost:8000/fastapi

# Check visit statistics
curl http://localhost:8000/stats/fastapi
```

---

## 🛠 Error Codes

| Status | Meaning |
|---|---|
| `201` | Short URL created successfully |
| `307` | Redirect to original URL |
| `400` | Invalid URL format or validation error |
| `404` | Short code not found |
| `409` | Custom short code already in use |
| `422` | Pydantic validation error |
| `500` | Could not generate a unique code (retry) |

---

## 🔮 Potential Enhancements

- **Expiry dates** — auto-delete links after N days
- **Rate limiting** — prevent abuse with `slowapi`
- **Authentication** — per-user link management
- **PostgreSQL** — replace SQLite for production concurrency by changing `DATABASE_URL`
- **Caching** — Redis lookup cache to reduce DB reads on hot links
- **Analytics** — track referrer, user-agent, geo-location per visit

---

## 📄 License

MIT
