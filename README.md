# Multi-Language Website Server

A lightweight Python web server that serves static pages with automatic translation support, sitemap generation, and SEO-friendly routing.

## Requirements

⚠️ **Use Python 3.12.9 or earlier**  
Python 3.13+ is not supported.

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Features

- Static website hosting
- Automatic page translation
- Translation caching
- Dynamic sitemap generation
- SEO-friendly routes
- Multi-language support
- JSON sitemap API

## Run

Start the server:

```bash
python main.py
```

The server runs on port **8080**.

## Access

Open:

```text
http://<your-ip>:8080/
```

Available pages:

- `/`
- `/sitemap`
- `/all`
- `/api/sitemap`
- `/admin`

## Supported Languages

English, French, German, Spanish, Italian, Portuguese, Russian, Chinese, Japanese, Korean, Arabic, Dutch, Polish, Swedish, and Turkish.