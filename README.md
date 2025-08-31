# Phase 0: Data Query Understanding System 🤖

A transformer-powered system that converts natural language queries into structured JSON using Google's Gemini API.

## 🚀 Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Gemini API key**:
   - Visit [Google AI Studio](https://ai.google.dev/)
   - Create account and generate API key

3. **Run the app**:
   ```bash
   streamlit run app.py
   ```

4. **Use the system**:
   - Enter your API key in the sidebar
   - Upload a CSV file
   - Ask questions about your data
   - Get structured JSON output

## 📁 Project Structure

```
project/
├── app.py                   # Main Streamlit app
├── gemini_parser.py         # Gemini API handling  
├── schema_utils.py          # Schema extraction
├── config.py                # Configuration
├── requirements.txt         # Dependencies
├── project-documentation.md # Full documentation
└── examples/               
    ├── sample.csv          # Sample data
    └── schema.json         # Sample schema
```

## 💡 Example Queries

- "What is the total sales by region?"
- "Show me customers from New York"  
- "Calculate average profit per category"
- "Find top 10 products by revenue"

## 🎯 JSON Output Format

```json
{
  "intent": "aggregation",
  "aggregation": [{"operation": "sum", "column": "sales"}],
  "conditions": [{"column": "region", "operator": "=", "value": "North"}],
  "sort": {"column": "sales", "order": "desc"},
  "tables_required": ["data"],
  "columns": ["region", "sales"],
  "is_dashboard_query": true,
  "proposed_charts": [{"type": "bar", "x": "region", "y": "sales"}]
}
```

## 📚 Documentation

See `project-documentation.md` for complete setup instructions, architecture details, and troubleshooting guide.

## 🛠️ Built With

- **Streamlit** - Web interface
- **Google Gemini API** - Natural language processing  
- **Pandas** - Data processing
- **Python 3.9+** - Core runtime

---
*Phase 0 of the transformer-powered data query understanding system*
