# AutoContentAI

Fully automated AI-powered content creation and publishing platform.

**Developed by Krishna Yada**

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Admin Dashboard (React)                   │
└──────────────────────────────┬──────────────────────────────────┘
                               │ REST API
┌──────────────────────────────┼──────────────────────────────────┐
│                         API Gateway                              │
└──┬────┬────┬────┬────┬────┬──┴──┬────┬────┬────┬────┬──────────┘
   │    │    │    │    │    │     │    │    │    │    │
   v    v    v    v    v    v     v    v    v    v    v
┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐┌────┐
│Trnd││Scpt││Voic││Img ││Vid ││Thmb││SEO ││Pub ││Schd││Anlt││Notf│
└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘└──┬─┘
   │     │     │     │     │     │     │     │     │     │     │
   └─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┘
                               │
              ┌────────────────┼────────────────┐
              v                v                v
         ┌────────┐      ┌────────┐      ┌────────┐
         │PostgreSQL│     │ Redis  │      │RabbitMQ│
         └────────┘      └────────┘      └────────┘
              │
              v
         ┌────────┐
         │AWS S3  │
         └────────┘
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| Trend Discovery | 8001 | Fetches trending topics from multiple sources |
| Script Generation | 8002 | AI-powered script writing |
| Voice Generation | 8003 | Text-to-speech with multiple voices |
| Image Generation | 8004 | AI image generation for scenes |
| Video Assembly | 8005 | Combines assets into final video |
| Thumbnail Generator | 8006 | Creates clickable thumbnails |
| SEO Optimization | 8007 | Generates titles, tags, descriptions |
| Publishing | 8008 | Uploads to YouTube/Instagram |
| Scheduler | 8009 | Manages content calendar |
| Analytics | 8010 | Tracks performance metrics |
| Notification | 8011 | Alerts and status updates |
| Dashboard | 3000 | React admin frontend |

## Tech Stack

- **Backend**: Python 3.12, FastAPI
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Queue**: RabbitMQ + Celery
- **AI**: OpenAI API, Ollama
- **TTS**: Piper TTS, Coqui TTS
- **Video**: MoviePy, FFmpeg
- **Images**: Stable Diffusion, Flux
- **Frontend**: React, Tailwind CSS
- **Infra**: Docker, Kubernetes, Terraform
- **Cloud**: AWS (S3, RDS, ECS, ECR)
- **CI/CD**: GitHub Actions

## Pipeline Flow

```
Trend Discovery → Script Generation → Voice Generation
                                           ↓
Image Generation ──────────────────→ Video Assembly
                                           ↓
                                    Subtitle Engine
                                           ↓
                              Thumbnail Generation
                                           ↓
                              SEO Optimization
                                           ↓
                              Publishing (YT/IG)
                                           ↓
                              Analytics Tracking
```

## Quick Start

```bash
# Clone
git clone https://github.com/yadakrishna245/AutoContentAI.git
cd AutoContentAI

# Configure
cp .env.example .env
# Edit .env with your API keys

# Run
docker-compose up -d

# Access
# Dashboard: http://localhost:3000
# API Docs: http://localhost:8001/docs
```

## Supported Niches

AI, DevOps, AWS, Cloud Computing, Linux, Kubernetes, Cyber Security, Programming, Technology News, Motivation, Finance, Health, Education

## Content Types

- YouTube Shorts (9:16, 30-60s)
- Instagram Reels (9:16, 30-60s)
- Long-form YouTube (16:9, 3-10min)

## License

Proprietary - Krishna Yada
