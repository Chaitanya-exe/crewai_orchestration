# Financial Document Analyzer -- Debug & Enhancement Submission

## Overview

This project is a multi-agent financial document analysis system built
using CrewAI.\
It processes uploaded financial PDF documents and produces structured:

-   Investment analysis
-   Risk assessment
-   Data-backed financial insights

This submission addresses:

-   Deterministic bugs in the original codebase
-   Inefficient and misleading prompt design
-   Tool misuse and architectural inconsistencies
-   Concurrency limitations
-   Lack of persistent storage

The system has been refactored into a stable, production-ready
architecture with asynchronous processing and database integration.

------------------------------------------------------------------------

## 1. Bugs Found and Fixes

### A. Deterministic Bugs

#### 1. Incomplete Crew Configuration

**Issue:**\
The Crew was initialized with only one agent and one task, despite
multiple agents and tasks being defined.

**Fix:**\
All relevant agents and tasks were properly registered in sequential
order: - Verification Agent - Financial Analyst - Investment Advisor -
Risk Assessment Specialist

------------------------------------------------------------------------

#### 2. Improper Tool Binding

**Issue:**\
Class-based tool methods were passed directly to CrewAI, leading to
runtime errors due to improper method binding.

**Fix:**\
All tools were refactored into properly decorated standalone functions
using CrewAI's `@tool` decorator to ensure correct registration and
invocation.

------------------------------------------------------------------------

#### 3. File Lifecycle Race Condition

**Issue:**\
Uploaded files were deleted inside the FastAPI endpoint while background
processing was still ongoing.

**Fix:**\
File cleanup logic was moved into the Celery worker task to ensure
deletion occurs only after processing completes.

------------------------------------------------------------------------

#### 4. Unregistered Celery Tasks

**Issue:**\
Celery worker failed to recognize registered tasks due to missing
imports.

**Fix:**\
Explicit task module import was added to the Celery configuration to
ensure proper task registration at worker startup.

------------------------------------------------------------------------

#### 5. Hardcoded Validation Logic in Verification Tool

**Issue:**\
The verification tool relied on hardcoded thresholds rather than
returning structured indicators for agent reasoning.

**Fix:**\
Refactored the verification tool to return structured metadata and
allowed the agent to reason over structured output.

------------------------------------------------------------------------

#### 6. Deprecated Datetime Usage

**Issue:**\
The system used naive UTC timestamps.

**Fix:**\
Replaced with timezone-aware timestamps using:

    datetime.now(timezone.utc)

------------------------------------------------------------------------

### B. Inefficient Prompt Design

Original prompts encouraged fabricated information, speculation, and
unstructured output.

**Fixes Applied:**

-   Rewritten agent roles and goals
-   Removed hallucination-inducing instructions
-   Enforced structured output format
-   Required all conclusions to be data-backed
-   Maintained professional, regulatory-aligned tone

------------------------------------------------------------------------

## 2. Final Architecture

Client\
↓\
FastAPI\
↓\
Redis Queue\
↓\
Celery Worker\
↓\
CrewAI Multi-Agent Execution\
↓\
PostgreSQL Database

------------------------------------------------------------------------

## 3. Setup Instructions

### Prerequisites

-   Python 3.11+
-   Docker (recommended)
-   Gemini API Key

### Installation

1.  Clone repository\

2.  Create virtual environment\

3.  Install dependencies:

    pip install -r requirements.txt
    (please use requirements_.txt instead, the original requirements.txt was producing too many dependencies conflicts, to keep the crewAI version 0.130.0 as instructed this was created)

### Start Services

Start Redis:

```bash
    docker run -p 6379:6379 redis
```

Set environment variables:
```bash
    export GOOGLE_API_KEY=your_gemini_api_key
    export DATABASE_URL=your database URL
```

Start Celery Worker:
```bash
    celery -A celery_app.celery worker --loglevel=info
```

Start FastAPI Server:
```bash
    uvicorn main:app --reload
```

------------------------------------------------------------------------

## 4. API Documentation

### POST /analyze

Uploads a financial document and starts background analysis.

Response:

{ "status": "processing", "task_id": "uuid" }

------------------------------------------------------------------------

### GET /status/{task_id}

Checks task execution status.
if task is processing -
```json
{
    "status":"PROCESSING"
}
```

if task is completed
```json
{
    "status":"COMPLETED",
    "result": "uuid of the analysis record in database"
}
```

------------------------------------------------------------------------

### GET /result/{analysis_id}

Retrieves stored analysis result from PostgreSQL.

------------------------------------------------------------------------

## 5. Concurrency and Persistence Implemented

### Queue Worker Model

-   Celery-based asynchronous processing
-   Redis-backed message queue
-   Concurrent request support

### Database Integration

-   PostgreSQL persistence
-   UTC-aware timestamps
-   Structured retrieval endpoint

------------------------------------------------------------------------

## Conclusion

The final system fixes deterministic issues, removes inefficient prompt
design, introduces asynchronous processing, and integrates persistent
database storage.\
It is stable, modular, and production-oriented.
