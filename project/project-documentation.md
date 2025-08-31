# Phase 0: Data Query Understanding System

## 🚀 Project Overview

The **Phase 0: Data Query Understanding System** is a modular Python application built with Streamlit that allows users to upload CSV files and ask natural language questions about their data. The system uses Google's Gemini API to parse natural language queries and convert them into structured JSON output that can be used for downstream processing like SQL generation or dashboard creation.

## 🏗️ System Architecture

```
Phase 0 System Architecture
┌─────────────────────────────────────┐
│           Frontend (Streamlit)      │
│  ┌─────────────────────────────────┐ │
│  │  File Upload + Query Interface  │ │
│  └─────────────────────────────────┘ │
└─────────────────┬───────────────────┘
                  │
┌─────────────────▼───────────────────┐
│           Backend (Python)          │
│  ┌─────────────┐ ┌─────────────────┐│
│  │Schema Utils │ │  Gemini Parser  ││
│  │Extract CSV  │ │  Generate       ││
│  │metadata     │ │  Prompts        ││
│  └─────────────┘ └─────────────────┘│
└─────────────────┬───────────────────┘
                  │
┌─────────────────▼───────────────────┐
│        Google Gemini API            │
│  Natural Language → Structured JSON │
└─────────────────────────────────────┘
```

## 📁 Project Structure

```
project/
│
├── app.py                   # Main Streamlit application
├── gemini_parser.py         # Gemini API integration and parsing
├── schema_utils.py          # CSV schema extraction and processing
├── config.py                # Configuration constants and settings
├── requirements.txt         # Python dependencies
├── project-documentation.md # This documentation file
│
└── examples/                # Sample files for testing
    ├── sample.csv          # Sample sales data
    └── schema.json         # Sample schema definition
```

## 🎯 Key Features

### ✅ Core Functionality
- **CSV File Upload**: Support for CSV data files with automatic schema detection
- **Optional Schema Upload**: JSON/YAML schema files for enhanced context
- **Natural Language Processing**: Uses Gemini API to understand user queries
- **Structured JSON Output**: Converts queries to standardized JSON format
- **Error Handling**: Comprehensive error handling with user-friendly messages

### 🔧 Technical Features
- **Modular Architecture**: Clean separation of concerns across multiple files
- **Session State Management**: Maintains data and results across user interactions
- **Schema Validation**: Automatic validation and normalization of responses
- **Export Functionality**: Download results and schemas in various formats
- **Real-time Processing**: Instant query processing with progress indicators

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9 or higher
- Google Gemini API key ([Get one here](https://ai.google.dev/))

### Step-by-Step Installation

1. **Clone or download the project files**
   ```bash
   # Create project directory
   mkdir phase0-query-system
   cd phase0-query-system
   
   # Copy all project files to this directory
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional)**
   ```bash
   # Create .env file
   echo "GEMINI_API_KEY=your_api_key_here" > .env
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser**
   - The app will automatically open at `http://localhost:8501`
   - Or manually navigate to the URL shown in terminal

## 🎮 Usage Guide

### Step 1: API Configuration
1. Open the sidebar in the Streamlit app
2. Enter your Gemini API key in the text input field
3. Click "Test API Connection" to verify your key works
4. ✅ You should see a success message

### Step 2: Upload Data
1. **Upload CSV File (Required)**:
   - Click "Choose a CSV file" in the main area
   - Select your data file (max 200MB)
   - Preview will appear automatically
   
2. **Upload Schema File (Optional)**:
   - Click "Choose a schema file" 
   - Upload JSON or YAML file with table metadata
   - Schema preview will be displayed

### Step 3: Review Schema
- The system automatically extracts column information from your CSV
- If you uploaded a schema file, it will be merged with the detected schema
- Review the table structure and column details

### Step 4: Ask Questions
1. Enter your natural language query in the text area
2. Examples:
   - "What is the total sales by region?"
   - "Show me customers from New York"
   - "Calculate average profit per product category"
3. Click "Process Query" to get results

### Step 5: View Results
- Structured JSON output will appear below
- Each result includes:
  - Original query
  - Parsed intent and operations
  - Suggested visualizations
  - Download option for JSON

## 📋 JSON Output Schema

The system produces standardized JSON output with the following structure:

```json
{
  "intent": "aggregation | select | update | delete | optimization | alter",
  "aggregation": [
    {
      "operation": "sum | avg | count | min | max | median",
      "column": "table.column"
    }
  ],
  "conditions": [
    {
      "column": "table.column",
      "operator": "= | > | < | >= | <= | != | in | between",
      "value": "value or array"
    }
  ],
  "sort": {
    "column": "table.column", 
    "order": "asc | desc"
  },
  "tables_required": ["table1", "table2"],
  "columns": ["table.column", "table.column"],
  "is_dashboard_query": true | false,
  "proposed_charts": [
    {
      "type": "bar | line | pie | scatter | table",
      "x": "column_x",
      "y": "column_y",
      "title": "Chart title"
    }
  ]
}
```

## 🧪 Example Usage

### Sample Query: "What is the total sales by region?"

**Input**: 
- CSV with columns: order_id, customer_id, region, product, sales, profit
- Query: "What is the total sales by region?"

**Output**:
```json
{
  "intent": "aggregation",
  "aggregation": [
    {
      "operation": "sum",
      "column": "sales_data.sales"
    }
  ],
  "conditions": [],
  "sort": {
    "column": "sales_data.region",
    "order": "asc"
  },
  "tables_required": ["sales_data"],
  "columns": ["sales_data.region", "sales_data.sales"],
  "is_dashboard_query": true,
  "proposed_charts": [
    {
      "type": "bar",
      "x": "region",
      "y": "total_sales",
      "title": "Total Sales by Region"
    }
  ]
}
```

## 🔧 Configuration Options

### Environment Variables
- `GEMINI_API_KEY`: Your Google Gemini API key
- `GEMINI_MODEL`: Model version (default: "gemini-1.5-pro-latest")

### Config.py Settings
- `MAX_FILE_SIZE`: Maximum upload size (default: 200MB)
- `ALLOWED_CSV_EXTENSIONS`: Supported CSV formats
- `ALLOWED_SCHEMA_EXTENSIONS`: Supported schema formats

## 📚 File Descriptions

### `app.py` - Main Application
- Streamlit UI components and layout
- File upload handling
- Session state management
- User interaction logic

### `gemini_parser.py` - AI Integration
- Gemini API client initialization
- Prompt generation and formatting
- Response parsing and validation
- Error handling for API calls

### `schema_utils.py` - Data Processing
- CSV schema extraction
- Data type inference
- Schema file parsing (JSON/YAML)
- Schema merging and validation

### `config.py` - Configuration
- API keys and model settings
- System constants and defaults
- Error messages and prompts
- Output schema definitions

## 🚀 Future Enhancements (Next Phases)

### Phase 1: SQL Generation
- Convert structured JSON to SQL queries
- Support multiple database dialects
- Query optimization suggestions

### Phase 2: Visualization Engine
- Generate charts based on proposed_charts
- Interactive dashboard creation
- Export to various formats

### Phase 3: Advanced Analytics
- Statistical analysis suggestions
- Machine learning insights
- Data quality assessments

## 🐛 Troubleshooting

### Common Issues

**1. API Key Issues**
```
Error: "Gemini API key not found"
Solution: Ensure GEMINI_API_KEY is set in environment or entered in UI
```

**2. File Upload Problems**
```
Error: "Error uploading file"
Solution: Check file format (CSV only) and size (<200MB)
```

**3. JSON Parsing Errors**
```
Error: "Failed to parse JSON response"
Solution: Check API key validity, try simpler queries, verify CSV format
```

**4. Schema Validation Issues**
```
Error: "Invalid schema format"
Solution: Verify JSON/YAML syntax in schema file
```

### Debug Mode
Enable debug information by checking "Show Prompt" in the UI to see:
- Generated prompts sent to Gemini
- Raw API responses
- Schema parsing details

## 📞 Support & Contributing

### Getting Help
1. Check this documentation for common issues
2. Verify all installation steps were followed
3. Test with provided sample files first
4. Check Streamlit and Gemini API documentation

### Contributing
- Follow PEP 8 style guidelines
- Add docstrings to all functions
- Include error handling for new features
- Test with various CSV formats

## 📄 License & Credits

**Built with:**
- [Streamlit](https://streamlit.io/) - Web app framework
- [Google Gemini API](https://ai.google.dev/) - AI language model
- [Pandas](https://pandas.pydata.org/) - Data processing
- [PyYAML](https://pyyaml.org/) - YAML parsing

**Created for:** Phase 0 of the transformer-powered data query understanding system

---

*Last updated: 2025-08-31*
*Version: 1.0.0*