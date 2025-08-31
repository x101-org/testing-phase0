"""
Phase 0: Data Query Understanding System
Main Streamlit application for uploading CSV files and parsing natural language queries
"""

import streamlit as st
import pandas as pd
import json
from typing import Dict, Any, Optional
import os

# Import our custom modules
from config import (
    APP_TITLE, 
    APP_DESCRIPTION, 
    ALLOWED_CSV_EXTENSIONS,
    ALLOWED_SCHEMA_EXTENSIONS,
    MAX_FILE_SIZE,
    ERROR_MESSAGES
)
from schema_utils import (
    extract_csv_schema,
    load_schema_file, 
    format_schema_for_prompt,
    validate_csv_preview,
    merge_schemas,
    export_schema
)
from gemini_parser import (
    GeminiQueryParser,
    test_api_connection,
    format_response_for_display
)


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'csv_data' not in st.session_state:
        st.session_state.csv_data = None
    if 'csv_schema' not in st.session_state:
        st.session_state.csv_schema = {}
    if 'uploaded_schema' not in st.session_state:
        st.session_state.uploaded_schema = {}
    if 'merged_schema' not in st.session_state:
        st.session_state.merged_schema = {}
    if 'query_results' not in st.session_state:
        st.session_state.query_results = []
    if 'api_key_verified' not in st.session_state:
        st.session_state.api_key_verified = False


def setup_page_config():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def render_header():
    """Render the application header"""
    st.title(APP_TITLE)
    st.markdown(f"*{APP_DESCRIPTION}*")
    st.divider()


def render_sidebar():
    """Render the sidebar with API key input and instructions"""
    with st.sidebar:
        st.header("🔧 Configuration")

        # API Key input
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Enter your Google Gemini API key. Get one at https://ai.google.dev/"
        )

        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key

            if st.button("🔍 Test API Connection"):
                if test_api_connection(api_key):
                    st.success("✅ API connection successful!")
                    st.session_state.api_key_verified = True
                else:
                    st.error("❌ API connection failed")
                    st.session_state.api_key_verified = False

        st.divider()

        # Instructions
        st.header("📖 Instructions")
        st.markdown("""
        1. **Enter API Key**: Add your Gemini API key above
        2. **Upload CSV**: Upload your data file
        3. **Upload Schema** (optional): Upload JSON/YAML schema
        4. **Enter Query**: Ask questions about your data
        5. **Get Results**: View structured JSON output
        """)

        st.divider()

        # Examples
        st.header("💡 Example Queries")
        st.markdown("""
        - *"What is the total revenue by region?"*
        - *"Show me customers from New York"*
        - *"Calculate average sales per month"*
        - *"Find top 10 products by profit"*
        """)


def render_file_upload_section():
    """Render the file upload section"""
    st.header("📁 File Upload")

    col1, col2 = st.columns([2, 1])

    with col1:
        # CSV File upload
        st.subheader("1. Upload CSV Data (Required)")
        uploaded_csv = st.file_uploader(
            "Choose a CSV file",
            type=ALLOWED_CSV_EXTENSIONS,
            help=f"Maximum file size: {MAX_FILE_SIZE}MB"
        )

        if uploaded_csv is not None:
            try:
                # Load and process CSV
                df = pd.read_csv(uploaded_csv)
                st.session_state.csv_data = df

                # Extract schema
                csv_schema = extract_csv_schema(uploaded_csv)
                st.session_state.csv_schema = csv_schema

                # Show success message
                st.success(f"✅ CSV uploaded successfully! ({len(df)} rows, {len(df.columns)} columns)")

                # Display preview
                st.subheader("Data Preview")
                preview_df = validate_csv_preview(df)
                st.dataframe(preview_df, use_container_width=True)

            except Exception as e:
                st.error(f"{ERROR_MESSAGES['file_upload_error']}: {str(e)}")

    with col2:
        # Schema file upload (optional)
        st.subheader("2. Upload Schema (Optional)")
        uploaded_schema = st.file_uploader(
            "Choose a schema file",
            type=ALLOWED_SCHEMA_EXTENSIONS,
            help="JSON or YAML file with table relationships and metadata"
        )

        if uploaded_schema is not None:
            try:
                schema_data = load_schema_file(uploaded_schema)
                st.session_state.uploaded_schema = schema_data
                st.success("✅ Schema uploaded successfully!")

                # Show schema preview
                st.json(schema_data)

            except Exception as e:
                st.error(f"Error loading schema: {str(e)}")


def render_schema_display():
    """Render schema information display"""
    if st.session_state.csv_schema or st.session_state.uploaded_schema:
        st.header("🗂️ Schema Information")

        # Merge schemas
        merged_schema = merge_schemas(
            st.session_state.csv_schema,
            st.session_state.uploaded_schema
        )
        st.session_state.merged_schema = merged_schema

        if merged_schema:
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Table Structure")
                table_info = {
                    "Table Name": merged_schema.get("table_name", "uploaded_data"),
                    "Row Count": merged_schema.get("row_count", "Unknown"),
                    "Column Count": len(merged_schema.get("columns", []))
                }

                for key, value in table_info.items():
                    st.metric(key, value)

            with col2:
                st.subheader("Columns")
                if "columns" in merged_schema:
                    for col in merged_schema["columns"]:
                        col_name = col.get("name", "Unknown")
                        col_type = col.get("type", "string")
                        nullable = "✓" if col.get("nullable", False) else "✗"
                        st.write(f"• **{col_name}** ({col_type}) - Nullable: {nullable}")

            # Export schema option
            st.subheader("Export Schema")
            export_format = st.selectbox("Format", ["json", "yaml"])

            if st.button("📥 Download Schema"):
                schema_str = export_schema(merged_schema, export_format)
                st.download_button(
                    label=f"Download as {export_format.upper()}",
                    data=schema_str,
                    file_name=f"schema.{export_format}",
                    mime=f"application/{export_format}"
                )


def render_query_section():
    """Render the query input and processing section"""
    if not st.session_state.csv_data is None:
        st.header("🔍 Query Processing")

        # Check API key
        if not st.session_state.api_key_verified:
            st.warning("⚠️ Please enter and verify your Gemini API key in the sidebar first.")
            return

        # Query input
        user_query = st.text_area(
            "Enter your natural language query:",
            placeholder="e.g., What is the total sales by region in 2023?",
            height=100
        )

        # Query processing
        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            process_query = st.button("🚀 Process Query", type="primary")

        with col2:
            if st.button("🧹 Clear Results"):
                st.session_state.query_results = []
                st.rerun()

        with col3:
            show_prompt = st.checkbox("Show Prompt", help="Display the generated prompt sent to Gemini")

        # Process query
        if process_query and user_query.strip():
            try:
                # Initialize parser
                parser = GeminiQueryParser()

                # Show prompt if requested
                if show_prompt:
                    prompt = parser.generate_prompt(
                        user_query,
                        st.session_state.merged_schema,
                        str(st.session_state.merged_schema.get("relationships", []))
                    )
                    with st.expander("Generated Prompt"):
                        st.code(prompt, language="text")

                # Parse query
                result = parser.parse_query(
                    user_query,
                    st.session_state.merged_schema,
                    str(st.session_state.merged_schema.get("relationships", []))
                )

                if result:
                    # Add to session state
                    query_entry = {
                        "query": user_query,
                        "result": result,
                        "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.query_results.append(query_entry)

                    st.success("✅ Query processed successfully!")

                else:
                    st.error("❌ Failed to process query. Please try again.")

            except Exception as e:
                st.error(f"Error processing query: {str(e)}")

        elif process_query and not user_query.strip():
            st.warning(ERROR_MESSAGES["empty_query"])

    else:
        st.info(ERROR_MESSAGES["no_csv_uploaded"])


def render_results_section():
    """Render query results display"""
    if st.session_state.query_results:
        st.header("📊 Query Results")

        # Display each result
        for i, entry in enumerate(reversed(st.session_state.query_results)):
            with st.expander(f"Query {len(st.session_state.query_results) - i}: {entry['query'][:50]}..."):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.subheader("Original Query")
                    st.write(entry["query"])

                    st.subheader("Structured JSON Output")
                    formatted_result = format_response_for_display(entry["result"])
                    st.code(formatted_result, language="json")

                with col2:
                    st.subheader("Summary")
                    result = entry["result"]

                    st.metric("Intent", result.get("intent", "Unknown"))
                    st.metric("Tables Required", len(result.get("tables_required", [])))
                    st.metric("Columns", len(result.get("columns", [])))
                    st.metric("Conditions", len(result.get("conditions", [])))

                    if result.get("is_dashboard_query"):
                        st.info("🎯 Dashboard Query Detected")

                    if result.get("proposed_charts"):
                        st.info(f"📈 {len(result['proposed_charts'])} Chart(s) Suggested")

                # Download option
                st.download_button(
                    label="📥 Download JSON",
                    data=formatted_result,
                    file_name=f"query_result_{i+1}.json",
                    mime="application/json",
                    key=f"download_{i}"
                )

                st.caption(f"Processed at: {entry['timestamp']}")


def main():
    """Main application function"""
    # Setup
    setup_page_config()
    initialize_session_state()

    # Render UI components
    render_header()
    render_sidebar()
    render_file_upload_section()
    render_schema_display()
    render_query_section()
    render_results_section()

    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>Phase 0: Data Query Understanding System | Powered by Google Gemini API</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
