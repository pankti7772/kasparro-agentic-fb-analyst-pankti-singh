# Design Choices & Trade-offs

## Architecture
- **Separation of Concerns:** Used a clear Planner -> Data -> Insight -> Evaluator flow to ensure modularity.
- **Data Handling:** The Data Agent uses Pandas directly (deterministic) rather than letting the LLM do math, preventing hallucination.

## Prompts
- Prompts are stored as external Markdown files in `prompts/` for easy editing and version control, rather than hardcoded strings.

## Validation
- The Evaluator Agent acts as a quality gate, checking the Insight Agent's output against the raw data summaries to ensure accuracy before generating the report.
