"""
Configuration file for the Data Query Understanding System
Contains API settings, constants, and model configurations
"""

import os
from typing import Dict, Any

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"

# Streamlit Configuration
APP_TITLE = "Phase 0: Data Query Understanding System"
APP_DESCRIPTION = "Transform natural language queries into structured JSON using Google's Gemini API"

# File Upload Configuration
ALLOWED_CSV_EXTENSIONS = ['csv']
ALLOWED_SCHEMA_EXTENSIONS = ['json', 'yaml', 'yml']
MAX_FILE_SIZE = 200  # MB

# Default JSON schema for query output
DEFAULT_OUTPUT_SCHEMA = {
    "intent": "string",
    "aggregation": "array",
    "conditions": "array", 
    "sort": "object",
    "tables_required": "array",
    "columns": "array",
    "is_dashboard_query": "boolean",
    "proposed_charts": "array"
}

# Sample system prompts
SYSTEM_PROMPT_TEMPLATE = """You are a data query understanding system that converts natural language queries into structured JSON.

Given a CSV schema with columns: {columns}
And optional table relationships: {relationships}

Convert the user's natural language query into this EXACT JSON structure:

{{
  "intent": "aggregation" | "select" | "update" | "delete" | "optimization" | "alter",
  "aggregation": [
    {{
      "operation": "sum" | "avg" | "count" | "min" | "max" | "median",
      "column": "table.column"
    }}
  ],
  "conditions": [
    {{
      "column": "table.column",
      "operator": "=" | ">" | "<" | ">=" | "<=" | "!=" | "in" | "between",
      "value": "value or array"
    }}
  ],
  "sort": {{
    "column": "table.column",
    "order": "asc" | "desc"
  }},
  "tables_required": ["table1"],
  "columns": ["table.column"],
  "is_dashboard_query": true | false,
  "proposed_charts": [
    {{
      "type": "bar" | "line" | "pie" | "scatter" | "table",
      "x": "column_x",
      "y": "column_y", 
      "title": "Chart title"
    }}
  ]
}}

IMPORTANT: Return ONLY valid JSON. No explanations, no markdown formatting, no extra text."""

# Error messages
ERROR_MESSAGES = {
    "no_api_key": "Gemini API key not found. Please set GEMINI_API_KEY environment variable.",
    "file_upload_error": "Error uploading file. Please check file format and size.",
    "json_parse_error": "Failed to parse Gemini response as JSON. Please try again.",
    "api_error": "Error calling Gemini API. Please check your API key and try again.",
    "no_csv_uploaded": "Please upload a CSV file first.",
    "empty_query": "Please enter a query to analyze."
}
