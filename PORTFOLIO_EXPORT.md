# AI Data Analyzer

## 1. Project Name & One-Line Pitch
**AI Data Analyzer** is a Streamlit application that parses uploaded tabular data, recommends visualizations, and answers contextual questions with optional OpenAI support.

## 2. Core Architecture & Components
- Streamlit UI and session state: `app.py`
- CSV/Excel/JSON/TXT parsing and LLM analysis: `data_parser.py`
- Plotly chart generation: `visualization_engine.py`
- AI question-answering: `ai_qa_system.py`
- Configuration: `config.py`
- Python dependencies: `requirements.txt`

```mermaid
flowchart LR
  User --> Upload[Streamlit Upload]
  Upload --> Temp[Temporary Local File]
  Temp --> Parser[Pandas and Format Parser]
  Parser --> Analysis[Rule/LLM Analysis]
  Analysis --> Charts[Plotly Visualization Engine]
  User --> QA[AI Q&A]
  QA --> OpenAI[Optional OpenAI API]
```

## 3. Security Controls & Threat Model
Optional OpenAI API use is supported in `app.py` and `ai_qa_system.py`, but uploaded data handling, API key handling, and DLP controls are not hardened. Threats addressed in code are not defined; no prompt-injection guard, PII scanner, tenant isolation, or access control is present.

## 4. Working Demo / Run Steps
```bash
pip install -r requirements.txt
streamlit run app.py
```
Upload CSV, XLSX, XLS, JSON, or TXT data, or use the sample dataset. Example questions in `README.md` include average sales by region and outlier/correlation queries.

## 5. Design Trade-offs, Gaps & Limitations
Uploaded files are copied to temporary files named `temp_<filename>` in `app.py` and deleted after parsing. This is a single-process local app. OpenAI integration is optional and enhanced features depend on API keys. Chart logic and analysis quality are prototype-grade.

## 6. Enterprise Roadmap
Add encrypted object storage, row/column-level entitlements, PII discovery and masking, isolated workloads, audit provenance, secret/KMS integration, prompt and output policy, quota controls, and enterprise observability.

## 7. Resume-Ready Bullets
- Built a Streamlit data-analysis workflow supporting CSV, Excel, JSON, and text uploads with Pandas and Plotly.
- Combined deterministic parsing and optional OpenAI question answering to generate insights and visualizations.
- Defined prototype constraints around temporary data, credentials, and missing access/DLP controls.
