---
sidebar_position: 14
---

# Stance Tracker


:::warning Historical example
This repository does not contain the standalone Stance Tracker application or its code. The original application, scraping and third-party integrations have not been verified; the historical setup and deployment snippets cannot run it here. Test only with authorized synthetic data in an isolated deployment.
:::


A historical design described tracking candidates' stated positions using MemoraNexus and web search. The application is unavailable here; extracted statements, attribution, timestamps and model analysis may be wrong and require checking against primary sources.

## Features

- **Geographic Targeting**: Track stances by country, state/province, and city
- **Multi-Candidate Tracking**: Monitor multiple candidates simultaneously
- **Temporal Analysis**: Historical stance tracking with configurable time ranges
- **Automated Scraping**: Periodic content collection with configurable frequencies (hourly/daily/weekly)
- **Stance Change Detection**: Automatic detection and highlighting of position changes
- **Interactive Timeline**: Visual graph showing stance evolution with reference callouts
- **Source Attribution**: The design proposed source links and excerpts; their availability and correctness were not verified.

## Architecture

### Memory System (MemoraNexus Integration)

The historical design described the following use of MemoraNexus. Bank IDs alone do not provide identity authorization or user isolation; configure and verify server-side access controls:

1. **Banks**: Each scraper agent has its own memory bank
2. **Retain**: Stores candidate statements and web scraping results
3. **Recall**: Semantic search to retrieve relevant memories
4. **Reflect**: Generates contextual analysis using stored memories
5. **Temporal Search**: Uses time-related retrieval; it does not guarantee that all results outside a requested period are excluded

### Tech Stack

- **Frontend**: Next.js 16, React, TypeScript, TailwindCSS
- **Visualization**: Recharts for timeline graphs
- **Backend**: Next.js API routes
- **Memory**: MemoraNexus (from github.com/CalmBuilder/MemoraNexus)
- **Application storage**: The historical application described JSON files. The MemoraNexus service itself requires its configured database; JSON app storage does not replace PostgreSQL and pgvector.
- **Web Search**: Tavily API
- **LLM**: OpenAI/Anthropic/Groq (configurable)
- **Scheduling**: node-cron

## Prerequisites

1. **MemoraNexus API** running (from github.com/CalmBuilder/MemoraNexus)
2. **API Keys**:
   - Tavily API key (for web search)
   - LLM provider API key (OpenAI, Anthropic, or Groq)

## Setup

Except for the MemoraNexus service startup below, these commands document a missing historical application and cannot run it here. Do not copy them blindly: `cp .env.example .env` may overwrite an existing configuration. API and model calls may incur charges.

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
# MemoraNexus API (from github.com/CalmBuilder/MemoraNexus)
MEMORANEXUS_API_URL=http://localhost:8888

# Tavily API (for web search)
TAVILY_API_KEY=your_tavily_api_key_here

# LLM Provider
LLM_PROVIDER=openai  # or anthropic, groq
LLM_API_KEY=your_llm_api_key_here
LLM_MODEL=gpt-4-turbo-preview
```

### 3. Start MemoraNexus

To start this repository’s MemoraNexus service, replace the placeholder path with the actual repository root and use the existing launcher:

```bash
cd /path/to/memoranexus
./app.sh start
```

Check the actual configured API address and health, for example `http://localhost:8888` when that port belongs to this deployment. Starting the engine does not provide the missing Stance Tracker application.

### 4. Run the Application

```bash
npm run dev
```

Visit `http://localhost:3000`

## Usage

The following describes a historical interface and is not verified against a runnable application in this repository. Review sources and results before relying on them.

### Creating a Tracking Session

1. **Set Location**: Enter country (required), state/province, and city (optional)
2. **Choose Topic**: Specify the issue to track (e.g., "Climate Change Policy")
3. **Add Candidates**: Enter names of candidates/politicians to track
4. **Configure Time Range**: Set historical start/end dates for initial analysis
5. **Set Frequency**: Choose how often to check for updates (hourly/daily/weekly)
6. **Start Tracking**: Click "Start Tracking" to begin

### Viewing Results

- **Timeline Graph**: Shows confidence levels of each candidate's stance over time
- **Stance Changes**: The design used red circles for possible changes; an extracted change is not proof without checking the source.
- **Click Points**: Click any point to see detailed stance information and sources
- **Source Links**: Each stance includes links to original references

### Managing Sessions

- **Pause/Resume**: Temporarily stop or restart tracking
- **Run Now**: Trigger an immediate update outside the schedule
- **Status**: View current session status and frequency

## API Endpoints

These are historical endpoints of the missing application, not endpoints of the MemoraNexus server.

### Sessions

- `POST /api/sessions` - Create new tracking session
- `GET /api/sessions?id={id}` - Get session details
- `GET /api/sessions` - List all sessions
- `PATCH /api/sessions` - Update session status

### Stances

- `POST /api/stances` - Process candidate stance
- `GET /api/stances?sessionId={id}&candidate={name}` - Get stances

### Scheduler

- `POST /api/scheduler` - Control session scheduling
  - Actions: `start`, `stop`, `run`

## MemoraNexus Integration Examples

### 1. Storing Memories

```typescript
// Store web scraping results
await memoranexusClient.retain(bankId, articleContent, {
  context: 'web_search_result',
  timestamp: articleDate,
  metadata: { url: articleUrl }
});
```

### 2. Semantic Search

```typescript
// Search for relevant memories
const results = await memoranexusClient.recall(bankId, query, {
  budget: 'high',
  maxTokens: 8192
});
```

### 3. Temporal Filtering

The comment in this historical snippet is inaccurate for the current client: `queryTimestamp` supplies a query-time reference, not a hard cutoff. Even `temporal_window` affects the temporal retrieval arm and is not a global exclusion filter. Validate actual results and use an appropriate explicit filter where the application requires one.

```typescript
// Query memories up to a specific point in time
const results = await memoranexusClient.recall(bankId, query, {
  queryTimestamp: '2024-12-01T00:00:00Z'
});
```

### 4. Contextual Analysis

```typescript
// Generate analysis using stored memories
const response = await memoranexusClient.reflect(bankId,
  'What is the candidate\'s stance on this issue?',
  { budget: 'high' }
);
```

## Production Deployment

### Vercel Deployment

The following was a historical deployment sketch for the missing application, not a verified deployment procedure. `vercel` can create external resources; do not run it without the actual application, authorization and a reviewed deployment plan.

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Set environment variables in Vercel dashboard:
# - MEMORANEXUS_API_URL
# - TAVILY_API_KEY
# - LLM_PROVIDER
# - LLM_API_KEY
# - LLM_MODEL
```

**Historical note:** The design warned that local JSON storage may be ephemeral on a serverless host. Verify actual platform storage behavior and choose an appropriate persistent store for any rebuilt application.

## Development

### Project Structure

```
stancetracker/
├── app/
│   ├── api/          # API routes
│   ├── globals.css   # Global styles
│   ├── layout.tsx    # Root layout
│   └── page.tsx      # Main page
├── components/       # React components
├── lib/
│   ├── db/          # JSON database utilities
│   ├── memoranexus-sdk.ts    # MemoraNexus API client
│   ├── llm-client.ts       # LLM provider client
│   ├── web-scraper.ts      # Tavily web scraper
│   ├── scraper-agent.ts    # Content scraper
│   ├── rag-system.ts       # Memory retrieval
│   ├── stance-extractor.ts # Stance analysis
│   ├── stance-pipeline.ts  # Main pipeline
│   └── scheduler.ts        # Job scheduling
└── types/           # TypeScript types
```

### Adding New LLM Providers

Edit `lib/llm-client.ts` and add a new method:

```typescript
private async newProviderComplete(messages, options) {
  // Implementation
}
```

## Limitations

- **Web Search**: Uses Tavily API which has rate limits
- **Source Verification**: Manual verification recommended for critical applications
- **Stance Extraction**: LLM-based, subject to model limitations
- **Storage**: JSON file storage is not suitable for high-scale production use
- **Rate Limits**: Respect API rate limits for Tavily, MemoraNexus, and LLM providers

## Future Enhancements

- [ ] Real-time social media monitoring
- [ ] Speech/video transcription analysis
- [ ] Multi-language support
- [ ] Sentiment analysis integration
- [ ] Comparative analysis dashboard
- [ ] Export to CSV/PDF
- [ ] Email notifications for stance changes
- [ ] Public API for third-party integrations

## License

The historical page described the missing example as MIT; its standalone source and license are not present here to verify.

## Support

For issues or questions, please check:
- MemoraNexus documentation: `github.com/CalmBuilder/MemoraNexus/README.md`
- Tavily API docs: https://tavily.com/
- Project issues: Report issues applicable to this repository; the missing application itself is not included.
