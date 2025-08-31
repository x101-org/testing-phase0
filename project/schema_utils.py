"""
Schema utilities for extracting and processing CSV headers and schema files
"""

import pandas as pd
import json
import yaml
from typing import Dict, List, Any, Optional, Union
import streamlit as st
from io import StringIO


def extract_csv_schema(uploaded_file) -> Dict[str, Any]:
    """
    Extract schema information from uploaded CSV file

    Args:
        uploaded_file: Streamlit uploaded file object

    Returns:
        Dictionary containing schema information
    """
    try:
        # Read CSV file
        df = pd.read_csv(uploaded_file)

        # Reset file pointer for potential re-reading
        uploaded_file.seek(0)

        schema = {
            "table_name": "uploaded_data",
            "columns": [],
            "row_count": len(df),
            "relationships": []
        }

        # Extract column information
        for col in df.columns:
            col_info = {
                "name": col,
                "type": infer_column_type(df[col]),
                "nullable": df[col].isnull().any(),
                "unique_values": df[col].nunique() if df[col].nunique() < 20 else None
            }
            schema["columns"].append(col_info)

        return schema

    except Exception as e:
        st.error(f"Error reading CSV file: {str(e)}")
        return {}


def infer_column_type(series: pd.Series) -> str:
    """
    Infer the data type of a pandas Series

    Args:
        series: Pandas Series to analyze

    Returns:
        String representation of the data type
    """
    if pd.api.types.is_numeric_dtype(series):
        if pd.api.types.is_integer_dtype(series):
            return "integer"
        else:
            return "float"
    elif pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    elif pd.api.types.is_bool_dtype(series):
        return "boolean"
    else:
        return "string"


def load_schema_file(uploaded_file) -> Dict[str, Any]:
    """
    Load schema from uploaded JSON or YAML file

    Args:
        uploaded_file: Streamlit uploaded file object

    Returns:
        Dictionary containing schema information
    """
    try:
        file_content = uploaded_file.read()

        # Determine file type and parse accordingly
        if uploaded_file.name.endswith('.json'):
            schema = json.loads(file_content)
        elif uploaded_file.name.endswith(('.yaml', '.yml')):
            schema = yaml.safe_load(file_content)
        else:
            raise ValueError("Unsupported schema file format")

        return schema

    except Exception as e:
        st.error(f"Error reading schema file: {str(e)}")
        return {}


def format_schema_for_prompt(schema: Dict[str, Any]) -> str:
    """
    Format schema information for inclusion in Gemini prompt

    Args:
        schema: Schema dictionary

    Returns:
        Formatted string for prompt
    """
    if not schema or "columns" not in schema:
        return "No schema available"

    # Format columns
    columns_info = []
    for col in schema["columns"]:
        col_str = f"{col['name']} ({col['type']})"
        if col.get("unique_values") and col["unique_values"] < 10:
            col_str += f" - unique values: {col['unique_values']}"
        columns_info.append(col_str)

    formatted_schema = f"Table: {schema.get('table_name', 'data')}\n"
    formatted_schema += f"Columns: {', '.join(columns_info)}\n"
    formatted_schema += f"Row count: {schema.get('row_count', 'unknown')}"

    if schema.get("relationships"):
        formatted_schema += f"\nRelationships: {schema['relationships']}"

    return formatted_schema


def get_column_list(schema: Dict[str, Any]) -> List[str]:
    """
    Extract list of column names from schema

    Args:
        schema: Schema dictionary

    Returns:
        List of column names
    """
    if not schema or "columns" not in schema:
        return []

    table_name = schema.get("table_name", "data")
    return [f"{table_name}.{col['name']}" for col in schema["columns"]]


def validate_csv_preview(df: pd.DataFrame, max_rows: int = 5) -> pd.DataFrame:
    """
    Create a safe preview of the CSV data

    Args:
        df: Pandas DataFrame
        max_rows: Maximum number of rows to show

    Returns:
        Preview DataFrame
    """
    try:
        # Show first few rows
        preview = df.head(max_rows)

        # Truncate long text in cells
        for col in preview.columns:
            if preview[col].dtype == 'object':  # String columns
                preview[col] = preview[col].astype(str).apply(
                    lambda x: x[:50] + "..." if len(str(x)) > 50 else x
                )

        return preview

    except Exception as e:
        st.error(f"Error creating preview: {str(e)}")
        return pd.DataFrame()


def merge_schemas(csv_schema: Dict[str, Any], 
                 uploaded_schema: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge CSV-derived schema with user-uploaded schema

    Args:
        csv_schema: Schema extracted from CSV
        uploaded_schema: Schema from uploaded file

    Returns:
        Merged schema dictionary
    """
    if not uploaded_schema:
        return csv_schema

    if not csv_schema:
        return uploaded_schema

    # Start with CSV schema as base
    merged = csv_schema.copy()

    # Override with uploaded schema information
    if "table_name" in uploaded_schema:
        merged["table_name"] = uploaded_schema["table_name"]

    if "relationships" in uploaded_schema:
        merged["relationships"] = uploaded_schema["relationships"]

    # Merge column information
    if "columns" in uploaded_schema:
        uploaded_cols = {col["name"]: col for col in uploaded_schema["columns"]}

        for i, col in enumerate(merged["columns"]):
            if col["name"] in uploaded_cols:
                # Merge column-specific information
                uploaded_col = uploaded_cols[col["name"]]
                merged["columns"][i].update(uploaded_col)

    return merged


def export_schema(schema: Dict[str, Any], format_type: str = "json") -> str:
    """
    Export schema to string format

    Args:
        schema: Schema dictionary
        format_type: Export format ('json' or 'yaml')

    Returns:
        Formatted schema string
    """
    try:
        if format_type.lower() == "yaml":
            return yaml.dump(schema, default_flow_style=False, indent=2)
        else:
            return json.dumps(schema, indent=2)
    except Exception as e:
        return f"Error exporting schema: {str(e)}"
