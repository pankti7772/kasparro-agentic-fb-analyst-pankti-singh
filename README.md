# Kasparro Agentic FB Analyst

A production-grade, modular Multi-Agent System for Facebook Ads Analysis. This system autonomously diagnoses performance issues, validates hypotheses, and generates creative solutions.

## Architecture

The system follows a linear orchestration flow with a feedback loop:

1.  **Planner Agent**: Decomposes the user query into actionable steps.
2.  **Data Agent**: (Pandas-based) Fetches and aggregates data from CSV. No LLM involved for pure math to ensure accuracy.
3.  **Insight Agent**: Analyzes data summaries to generate a root-cause hypothesis.
4.  **Evaluator Agent**: Acts as a Quality Gate. Mathematically verifies the hypothesis against the data.
5.  **Creative Generator**: Produces new ad copy to address the identified issues.

## Quick Start

### Prerequisites
- Python 3.10+
- Google Gemini API Key

### Setup

1.  **Clone the repository** (if applicable) or navigate to the project folder.
2.  **Set up Virtual Environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```
    GOOGLE_API_KEY=your-gemini-api-key
    ```

### Running the Analysis

Run the main analysis script:
```bash
make run
```
Or with a custom query:
```bash
python src/run.py --query "Why did ROAS drop last week?"
```

### Running Tests

```bash
make test
```

## Directory Structure

- `config/`: Configuration files (thresholds, paths).
- `data/`: Dataset and data documentation.
- `prompts/`: System prompts for each agent.
- `src/`: Source code.
    - `agents/`: Agent implementations.
    - `orchestration/`: Workflow management.
    - `utils/`: Helper functions (logging, IO, LLM client).
- `reports/`: Generated reports and insights.
- `tests/`: Unit tests.

## Outputs

After running, check the `reports/` directory for:
- `report.md`: Human-readable summary.
- `insights.json`: Structured diagnostic data.
- `creatives.json`: Generated ad copy variations.
