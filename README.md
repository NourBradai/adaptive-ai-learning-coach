# Adaptive AI Learning Coach
## The Value Proposition

Navigating the modern educational landscape is characterized by **Choice Overload**. Students often spend more time finding *what* to learn than actually learning. 

The **Adaptive AI Learning Coach** acts as a **Personal Pedagogical Architect**, moving beyond simple search results to provide:
- **Expert Curation**: Deep-content analysis of web resources.
- **Strategic Sequencing**: Logical progression from foundational concepts to advanced practical implementation.
- **Budget-Aware Planning**: Tailored weekly schedules that respect your time constraints.

---

## Core Capabilities

###  Hybrid Intelligence & Reliability
- **Prioritized Local Execution**: Native integration with **Ollama** for zero-cost, private, and unlimited reasoning.
- **Robust Cloud Fallback**: Intelligent multi-model routing (Gemini, DeepSeek, Llama 3) via **OpenRouter** to ensure 100% availability.
- **Heuristic Safety Net**: Deterministic Python-based planning in case of total API failure.

###  Expert Filtering & Scoring
- **"Anti-Freemium" Logic**: Multi-stage detection of subscription-based platforms (Coursera, Udemy, etc.) to ensure a truly free learning path.
- **Deep Content Scraping**: Leverages **Firecrawl** and **Tavily** to analyze technical depth and pedagogical quality.
- **Metadata Enrichment**: Custom NLP pipelines to estimate difficulty level, reading duration, and thematic alignment.

###  Performance & Scalability
- **Persistent Caching Layer**: Disk-based JSON caching for searches, scrapings, and LLM inferences, reducing latency and API consumption by up to 80% on repeat queries.

---

##  System Architecture

```mermaid
graph TD
    User([User Goal]) --> Parser[AI Intent Parser]
    Parser --> Intent{Structured Intent}
    Intent --> Collector[Resource Collector]
    Collector --> Search[Tavily Search API]
    Collector --> Scraper[Firecrawl Markdown Scraper]
    Scraper --> Normalizer[Pedagogical Normalizer]
    Normalizer --> Library[(Resource Library)]
    Library --> Architect[AI Pedagogical Architect]
    Architect --> Planner[Weekly Study Planner]
    Planner --> UI[Streamlit Dashboard]
    
    style User fill:#f9f,stroke:#333,stroke-width:2px
    style UI fill:#ccf,stroke:#333,stroke-width:2px
```

---

## Infrastructure Setup

### Prerequisites
- Python 3.9 or higher
- [Ollama](https://ollama.com/) (Recommended for local execution)
- API Keys for **Tavily**, **Firecrawl**, and **OpenRouter** (optional if using Ollama exclusively).

### Installation
1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/adaptive-ai-learning-coach.git
    cd adaptive-ai-learning-coach
    ```

2.  **Environment Configuration**
    Create a `.env` file in the root directory:
    ```env
    OPENROUTER_API_KEY=your_key_here
    TAVILY_API_KEY=your_key_here
    FIRECRAWL_API_KEY=your_key_here
    ```

3.  **Dependency Management**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Launch Local Models**
    ```bash
    ollama run qwen2.5:7b-instruct
    ```

---

## Execution

Run the application using Streamlit:
```bash
streamlit run app.py
```

1.  **Insight Phase**: Input your learning goal. The AI extracts a structured educational intent.
2.  **Harvest Phase**: The system identifies, scrapes, and validates resources globally.
3.  **Architecture Phase**: The Pedagogical Architect builds your personalized week-by-week calendar.

---

*Developed with ❤️ for the future of autonomous education.*
