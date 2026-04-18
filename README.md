<!-- markdownlint-disable-next-line -->
<p align="center">
  <h1>EmailAI</h1>
  <p>AI-powered professional email generator</p>
</p>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)

EmailAI generates professional emails in seconds using AI. Just enter your topic, tone, and key points — get a polished email ready to send.

## Features

- Generate professional emails from any topic
- Multiple tones: Professional, Friendly, Formal
- Bilingual: English and Arabic support
- Clean dark-themed web interface
- Copy to clipboard with one click
- REST API with CORS enabled
- Health check endpoint
- Docker & Docker Compose support
- Input validation & error handling

## Use Cases

- Business communications
- Client follow-ups
- Team announcements
- Meeting requests
- Project updates
- Any professional correspondence

## Screenshots

![EmailAI Interface](screenshot.png)

## Getting Started

### Prerequisites

- Python 3.11+
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Local Setup

```bash
# Clone and enter directory
git clone httpsgithub.com:yourusername/EmailAI.git
cd EmailAI

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Add your Groq API key
# Edit .env and set GROQ_API_KEY

# Run the app
python app.py
```

Open http://127.0.0.1:5000

### Docker

```bash
cp .env.example .env
# Add your GROQ_API_KEY to .env
docker-compose up --build
```

## API Usage

### POST /api/v1/generate

Generate an email:

```bash
curl -X POST http://localhost:5000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Project meeting",
    "tone": "professional",
    "points": "Discuss timeline and deliverables",
    "language": "en"
  }'
```

Response:

```json
{
  "subject": "Project Meeting - Timeline Discussion",
  "body": "Dear Team,\n\nI hope...",
  "word_count": 156
}
```

### GET /api/health

Check API status:

```bash
curl http://localhost:5000/api/health
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| GROQ_API_KEY | - | Required API key from Groq |
| FLASK_DEBUG | False | Enable debug mode |
| HOST | 0.0.0.0 | Server host |
| PORT | 5000 | Server port |
| MODEL | llama-3.1-8b-instant | Groq model |
| MAX_TOKENS | 1024 | Max response tokens |
| TEMPERATURE | 0.5 | Model temperature |