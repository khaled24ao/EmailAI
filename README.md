# EmailAI

AI-powered professional email generator — write perfect emails instantly.

![screenshot](screenshot.png)

## Features

- Generate professional emails from any topic in seconds
- Multiple tones: Professional, Friendly, Formal
- Bilingual: English and Arabic support
- Clean dark-themed web interface
- Copy to clipboard with one click
- REST API with CORS enabled
- Health check endpoint
- Docker & Docker Compose support
- Input validation & comprehensive error handling
- Production-ready with security headers (CSP, HSTS, etc.)

## Tech Stack

- **Backend**: Python 3.11, Flask 3.0+, Flask-CORS
- **AI**: Groq API (Llama 3.1 8B)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Container**: Docker & Docker Compose
- **Testing**: pytest
- **Deployment**: GitHub Actions

## How to Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/EmailAI.git
   cd EmailAI
   ```

2. **Copy the environment file**
   ```bash
   cp .env.example .env
   ```

3. **Add your Groq API key**
   Edit `.env` and set `GROQ_API_KEY` to your [Groq API key](https://console.groq.com)

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

   Open http://localhost:7860 in your browser.

## Docker

```bash
docker-compose up --build
```

The app will be available at http://localhost:7860.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GROQ_API_KEY` | - | **Required**. Your Groq API key |
| `FLASK_DEBUG` | `False` | Enable debug mode |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `7860` | Server port |
| `ENVIRONMENT` | `development` | Environment: `development`, `staging`, `production`, `testing` |
| `MODEL` | `llama-3.1-8b-instant` | Groq model to use |
| `MAX_TOKENS` | `1024` | Maximum response tokens |
| `TEMPERATURE` | `0.5` | Model temperature (0.0–2.0) |
| `REQUEST_MAX_SIZE` | `1048576` | Max request size in bytes (1MB) |
| `CORS_ORIGINS` | `*` | Allowed CORS origins (comma-separated) |
| `API_VERSION` | `v1` | API version prefix |
| `LOG_LEVEL` | `INFO` | Logging level |
| `PROFILE_TOKEN_MAX_AGE` | `3600` | Profile token max age in seconds |

## API Usage

### POST /api/v1/generate

Generate an email:

```bash
curl -X POST http://localhost:7860/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Project meeting",
    "tone": "professional",
    "points": "Discuss timeline and deliverables",
    "language": "en"
  }'
```

**Response:**
```json
{
  "success": true,
  "status": 200,
  "message": "Email generated successfully",
  "data": {
    "subject": "Project Meeting - Timeline Discussion",
    "body": "Dear Team,...",
    "word_count": 156
  }
}
```

### GET /api/health

Check API status:
```bash
curl http://localhost:7860/api/health
```

## Testing

```bash
python -m pytest tests/ -v
```

## License

MIT License — see LICENSE file for details.

---

Built with ❤️ for fast, professional communication.