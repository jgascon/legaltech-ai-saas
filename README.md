# LegalTech AI SaaS - Intelligent Contract Risk Audit

[![Python CI Pipeline](https://github.com[YOUR_USERNAME]/legaltech-ai-saas/actions/workflows/ci.yml/badge.svg)](https://github.com[YOUR_USERNAME]/legaltech-ai-saas/actions)
[![Code Style: Ruff](https://shields.io)](https://github.comastral-sh/ruff)
[![License: MIT](https://shields.io)](https://opensource.org)

A production-ready Full-Stack **Retrieval-Augmented Generation (RAG)** MVP tailored for FinTech and LegalTech startups. This application allows users to securely upload financial or legal contracts in PDF format, index their semantic contents into a relational database using vector embeddings, and run automated risk audits via lightning-fast Large Language Models (LLMs).

> **Live Demo:** [Insert a link to a 15-second animated GIF or a Loom/YouTube video showcasing a PDF upload and the resulting structured JSON risk analysis output].

---

## Key Features

*   **Secure Document Ingestion:** Smart text extraction and chunking of PDF files performed entirely in-memory (no local disk clutter).
*   **Cost-Optimized Semantic Search:** Highly efficient vector storage (384 dimensions) using **PostgreSQL with the pgvector extension**, cutting out expensive third-party vector databases.
*   **100% Local & Private Embeddings:** Uses `HuggingFaceEmbeddings` locally inside the container to guarantee client document privacy during the vector indexing phase.
*   **Structured AI Audits:** High-speed clause auditing using **LangChain** and **Groq Cloud (Llama 3)**, enforcing strict, production-safe JSON schemas.
*   **Enterprise-Grade Tooling:** Fully containerized multi-service ecosystem, automated testing pipelines (CI/CD), and strict **PEP 8** linting standards.
*   **Native Multi-language Support (i18n):** Beautiful, minimal dark-mode UI built with Next.js 16, fully internationalized in English and Spanish.

---

## Tech Stack

*   **Frontend (UI):** Next.js 16 (App Router), TypeScript, Tailwind CSS, `next-intl`.
*   **Backend (API):** Python 3.11, FastAPI, Uvicorn, Pydantic v2.
*   **AI Layer:** LangChain, Hugging Face (`sentence-transformers/all-MiniLM-L6-v2`), Groq Cloud API (`llama-3.1-8b-instant`).
*   **Database & Storage:** PostgreSQL 16 with `pgvector` extension, SQLAlchemy 2.0 (ORM).
*   **DevOps & Quality Assurance:** Docker & Docker Compose, GitHub Actions (CI), Pytest, Ruff, Pre-commit hooks.

---

## System Architecture

```mermaid
graph TD
    User([User]) -->|1. Uploads PDF / Asks Question| API[FastAPI Backend]
    API -->|2. Extracts & Indexes| DB[(PostgreSQL + pgvector)]
    API -->|3. Generates Local Vectors| HF[Hugging Face Embeddings]
    API -->|4. Cosine Similarity Query| DB
    API -->|5. Sends Context + Prompt| Groq[Groq Cloud / Llama 3]
    Groq -->|6. Enforces Structured JSON| API
    API -->|7. Renders Risk Dashboard| User
```

---

## Quick Start (Single-Command Run)

The entire full-stack ecosystem is fully containerized. You can build and spin up the database, backend API, and frontend interface locally with a single command.

### Prerequisites
*   **Docker** and **Docker Compose** installed on your machine.
*   A valid **Groq Cloud API Key** (`gsk_...`).

### Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com[YOUR_USERNAME]/legaltech-ai-saas.git
   cd legaltech-ai-saas
   ```

2. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your Groq credentials:
   ```env
   GROQ_API_KEY=gsk_your_secret_groq_key_here
   ```

3. **Spin up the ecosystem with Docker:**
   ```bash
   docker-compose up --build
   ```

### Available Network Endpoints

Once Docker finishes building, the following services will be active:

*   ** Frontend Client UI:** [http://localhost:3000](http://localhost:3000) (Next.js 16 Dashboard).
*   ** Backend REST API:** [http://localhost:8000](http://localhost:8000) (FastAPI Server).
*   ** Interactive Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI).
*   **️ Vector DB Health Test:** [http://localhost:8000/test-db](http://localhost:8000/test-db) (Verifies `pgvector` status).

---

## Testing & Code Quality

### Running Automated Test Suites
The application includes robust integration tests to validate routing and RAG pipelines inside an isolated testing environment:
```bash
docker-compose exec web pytest -v
```

### Static Analysis & Code Formatting (PEP 8)
We use `ruff` to guarantee the codebase adheres to strict industry style guidelines before every single commit:
```bash
ruff check --fix
ruff format
```

---

## Contact / Author

Developed by **Jorge Gascon Perez**
*   **LinkedIn:** [://linkedin.com](https://://linkedin.com)
*   **Portfolio:** [jgascon.net](https://jgascon.net)
*   **Email:** yickes.ltd@gmail.com
