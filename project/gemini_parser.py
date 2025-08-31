"""
Gemini API integration for parsing natural language queries
Handles prompt generation, API calls, and response parsing
"""

import json
import re
import streamlit as st
from typing import Dict, Any, Optional, List
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from config import (
    GEMINI_API_KEY, 
    GEMINI_MODEL, 
    SYSTEM_PROMPT_TEMPLATE,
    ERROR_MESSAGES,
    DEFAULT_OUTPUT_SCHEMA
)


class GeminiQueryParser:
    """
    Main class for handling Gemini API interactions
    """

    def __init__(self, api_key: str = None):
        """
        Initialize the Gemini parser

        Args:
            api_key: Gemini API key (optional, will use config if not provided)
        """
        self.api_key = api_key or GEMINI_API_KEY
        self.model = None
        self._initialize_client()

    def _initialize_client(self) -> bool:
        """
        Initialize the Gemini client

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.api_key:
                st.error(ERROR_MESSAGES["no_api_key"])
                return False

            # Configure the API key
            genai.configure(api_key=self.api_key)

            # Initialize the model
            self.model = genai.GenerativeModel(GEMINI_MODEL)

            return True

        except Exception as e:
            st.error(f"Failed to initialize Gemini client: {str(e)}")
            return False

    def generate_prompt(self, 
                       user_query: str, 
                       schema_info: Dict[str, Any], 
                       relationships: str = "") -> str:
        """
        Generate the complete prompt for Gemini

        Args:
            user_query: Natural language query from user
            schema_info: Schema information from CSV/schema file
            relationships: Additional relationship information

        Returns:
            Complete prompt string
        """
        try:
            # Extract column information
            columns = self._format_columns_for_prompt(schema_info)

            # Create system prompt
            system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
                columns=columns,
                relationships=relationships or "None specified"
            )

            # Add user query
            complete_prompt = f"""{system_prompt}

User Query: "{user_query}"

JSON Response:"""

            return complete_prompt

        except Exception as e:
            st.error(f"Error generating prompt: {str(e)}")
            return ""

    def _format_columns_for_prompt(self, schema_info: Dict[str, Any]) -> str:
        """
        Format column information for the prompt

        Args:
            schema_info: Schema dictionary

        Returns:
            Formatted column string
        """
        if not schema_info or "columns" not in schema_info:
            return "No columns available"

        table_name = schema_info.get("table_name", "data")
        columns = []

        for col in schema_info["columns"]:
            col_desc = f"{table_name}.{col['name']} ({col['type']})"
            if col.get("unique_values") and col["unique_values"] < 10:
                col_desc += f" [distinct values: {col['unique_values']}]"
            columns.append(col_desc)

        return ", ".join(columns)

    def parse_query(self, 
                   user_query: str, 
                   schema_info: Dict[str, Any], 
                   relationships: str = "") -> Dict[str, Any]:
        """
        Parse natural language query using Gemini API

        Args:
            user_query: Natural language query
            schema_info: Schema information
            relationships: Relationship information

        Returns:
            Parsed query as dictionary
        """
        if not self.model:
            st.error("Gemini client not initialized")
            return {}

        try:
            # Generate the prompt
            prompt = self.generate_prompt(user_query, schema_info, relationships)

            if not prompt:
                return {}

            # Configure generation parameters
            generation_config = genai.types.GenerationConfig(
                response_mime_type="application/json",
                temperature=0.1,
                max_output_tokens=2048
            )

            # Configure safety settings
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            }

            # Make API call
            with st.spinner("🤖 Processing query with Gemini..."):
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config,
                    safety_settings=safety_settings
                )

            # Parse response
            return self._parse_response(response)

        except Exception as e:
            st.error(f"{ERROR_MESSAGES['api_error']}: {str(e)}")
            return {}

    def _parse_response(self, response) -> Dict[str, Any]:
        """
        Parse and validate Gemini response

        Args:
            response: Gemini API response

        Returns:
            Parsed JSON response
        """
        try:
            # Extract text from response
            response_text = response.text.strip()

            # Clean the response (remove any markdown formatting)
            response_text = self._clean_json_response(response_text)

            # Parse JSON
            parsed_response = json.loads(response_text)

            # Validate response structure
            validated_response = self._validate_response_structure(parsed_response)

            return validated_response

        except json.JSONDecodeError as e:
            st.error(f"Failed to parse JSON response: {str(e)}")
            st.code(response_text, language="text")
            return self._create_fallback_response()

        except Exception as e:
            st.error(f"Error processing response: {str(e)}")
            return self._create_fallback_response()

    def _clean_json_response(self, response_text: str) -> str:
        """
        Clean JSON response by removing markdown formatting

        Args:
            response_text: Raw response text

        Returns:
            Cleaned JSON string
        """
        # Remove markdown code blocks
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*$', '', response_text)

        # Remove any leading/trailing whitespace
        response_text = response_text.strip()

        # Find JSON object boundaries
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1

        if start_idx != -1 and end_idx > start_idx:
            response_text = response_text[start_idx:end_idx]

        return response_text

    def _validate_response_structure(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize response structure

        Args:
            response: Parsed JSON response

        Returns:
            Validated response dictionary
        """
        # Define required fields with default values
        required_fields = {
            "intent": "select",
            "aggregation": [],
            "conditions": [],
            "sort": {},
            "tables_required": ["data"],
            "columns": [],
            "is_dashboard_query": False,
            "proposed_charts": []
        }

        # Ensure all required fields exist
        for field, default_value in required_fields.items():
            if field not in response:
                response[field] = default_value

        # Validate intent field
        valid_intents = ["aggregation", "select", "update", "delete", "optimization", "alter"]
        if response["intent"] not in valid_intents:
            response["intent"] = "select"

        # Ensure lists are actually lists
        list_fields = ["aggregation", "conditions", "tables_required", "columns", "proposed_charts"]
        for field in list_fields:
            if not isinstance(response.get(field), list):
                response[field] = []

        # Ensure boolean fields are boolean
        if not isinstance(response.get("is_dashboard_query"), bool):
            response["is_dashboard_query"] = False

        return response

    def _create_fallback_response(self) -> Dict[str, Any]:
        """
        Create a fallback response when parsing fails

        Returns:
            Basic response structure
        """
        return {
            "intent": "select",
            "aggregation": [],
            "conditions": [],
            "sort": {},
            "tables_required": ["data"],
            "columns": [],
            "is_dashboard_query": False,
            "proposed_charts": [],
            "parsing_error": True
        }


def test_api_connection(api_key: str) -> bool:
    """
    Test the Gemini API connection

    Args:
        api_key: API key to test

    Returns:
        True if connection is successful
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(GEMINI_MODEL)

        # Simple test prompt
        response = model.generate_content("Say 'API connection successful'")

        return "successful" in response.text.lower()

    except Exception as e:
        st.error(f"API connection test failed: {str(e)}")
        return False


def format_response_for_display(response: Dict[str, Any]) -> str:
    """
    Format the response for better display in Streamlit

    Args:
        response: Parsed response dictionary

    Returns:
        Formatted JSON string
    """
    try:
        return json.dumps(response, indent=2, ensure_ascii=False)
    except Exception:
        return str(response)
