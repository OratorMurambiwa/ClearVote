# ClearVote System Architecture

## Overview

ClearVote is made up of four main technical components:

1. **Browser Extension / Frontend**
2. **Backend API**
3. **AI / Misinformation Analysis**
4. **ClearVote Website**

## System Flow

```mermaid
flowchart TD
    A[User Browses Web] --> B[Browser Extension]
    B --> C[Backend API]
    C --> D[AI / Misinformation Analysis]
    D --> C
    C --> B

    B --> E[Warning / Quick Assessment]
    E -->|Learn More| F[ClearVote Website]

    F --> C
    C --> G[Reliable Sources / Supporting Information]
    G --> F
```

## Component Responsibilities

### Browser Extension / Frontend

* Detects relevant content
* Sends content to the backend
* Displays warnings and quick assessments
* Provides the **Learn More** link

### Backend API

* Connects the frontend, website, and analysis systems
* Sends content for analysis
* Returns results in a consistent format

### AI / Misinformation Analysis

* Evaluates submitted content
* Identifies potentially misleading claims
* Produces assessment results and supporting information

### ClearVote Website

* Displays detailed results
* Explains why content was flagged
* Shows reliable sources and additional context

## Integration Principle

Each component should be built independently but communicate through clearly defined inputs and outputs, primarily through the backend API.



## Milestone 2 implementation

The extension reads a bounded passage on an explicit Analyze action.
The standalone React website accepts a user-pasted public passage. Both
POST to the configured API without credentials or query text. Production
uses a non-loopback HTTPS URL. The extension results view is packaged
locally and receives its analysis through a one-use, expiring worker handoff.

FastAPI limits incoming analysis payloads, preprocesses the passage, and
limits analysis to one worker slot. A timed-out synchronous job retains
its slot until it exits. Production startup enables a bounded process-wide
request budget and logs only analysis status and duration.

The pipeline selects a factual civic claim and checks privacy heuristics
before provider requests. The router checks Google Fact Check first.
Optional live retrieval is disabled by default and skips calls when an
exact attributed review is available. Normalization preserves attribution,
dates and provenance. Related reviews do not inherit an exact-match rating.
Model similarity and NLI do not assign production truth verdicts.
Unverified context, no evidence, and provider failures remain distinct.
The deterministic explanation and attributed source cards follow the
[public response contract](api-contract.md).

The [deployment guide](deployment.md) covers readiness, process limits,
and secrets. The [acceptance audit](mvp-acceptance.md) identifies remaining
deployment, safety, and independent evaluation gates.
