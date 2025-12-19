# n8n Workflow Popularity System

## Overview
This system identifies popular n8n workflows by aggregating data from:
1. **YouTube**: Search results for "n8n workflow", "n8n automation", etc.
2. **n8n Community Forum**: Popular topics tagged with "workflow".
3. **Google Trends**: Rising and top queries related to "n8n".

## Features
- **REST API**: Built with FastAPI, serving JSON data.
- **Automation**: `scripts/update_data.py` can be scheduled via cron.
- **Data Persistence**: Saves aggregated data to `data/workflows.json`.
- **Robustness**: Includes fallback mechanisms for data fetching.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Data Update**:
   ```bash
   python scripts/update_data.py
   ```

3. **Start API Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Access API**:
   - List workflows: `http://localhost:8000/workflows`
   - Filter by platform: `http://localhost:8000/workflows?platform=YouTube`
   - Filter by country: `http://localhost:8000/workflows?country=US`
   - API Docs: `http://localhost:8000/docs`

## Data Sources & Evidence
- **YouTube**: Scrapes video titles and view counts. (Note: Likes/Comments are limited without official API key).
- **Discourse**: Uses the official Discourse API (public endpoints) to fetch view counts, replies, and likes.
- **Google Trends**: Uses `pytrends` to fetch relative search interest.

## Automation
To run daily, add to crontab:
```bash
0 0 * * * cd /path/to/project && python scripts/update_data.py
```

## Project Structure
- `app/`: Application code (API, models, services).
- `data/`: JSON data storage.
- `scripts/`: Automation scripts.
