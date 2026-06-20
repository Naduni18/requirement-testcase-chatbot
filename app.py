import json
import os

import pandas as pd
import streamlit as st
from docx import Document
from openai import OpenAI
from pypdf import PdfReader


TESTCASE_SCHEMA = {
    "type": "json_schema",
    "name": "testcase_generation",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "summary": {"type": "string"},
            "assumptions": {
                "type": "array",
                "items": {"type": "string"}
            },
            "test_cases": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "id": {"type": "string"},
                        "requirement_reference": {"type": "string"},
                        "title": {"type": "string"},
                        "type": {
                            "type": "string",
                            "enum": [
                                "functional",
                                "negative",
                                "boundary",
                                "security",
                                "usability",
                                "performance",
                                "regression",
                                "integration"
                            ]
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["High", "Medium", "Low"]
                        },
                        "preconditions": {"type": "string"},
                        "test_steps": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                        "test_data": {"type": "string"},
                        "expected_result": {"type": "string"}
                    },
                    "required": [
                        "id",
                        "requirement_reference",
                        "title",
                        "type",
                        "priority",
                        "preconditions",
                        "test_steps",
                        "test_data",
                        "expected_result"
                    ]
                }
            }
        },
        "required": ["summary", "assumptions", "test_cases"]
    }
}


SYSTEM_PROMPT = """
You are a senior QA engineer.

Your job:
1. Read the software requirement document.
2. Identify atomic requirements and business rules.
3. Generate clear, executable test cases.
4. Include functional, negative, boundary, regression, integration, security, usability, and performance cases where relevant.
5. Do not invent features that are not supported by the document.
6. If something is unclear, add it to assumptions.
7. Each test case must be detailed enough for a manual tester to execute.
"""


def clean_text(text):
    if not text:
        return ""

    text = "".join(
        char for char in text
        if not 0xD800 <= ord(char) <= 0xDFFF
    )

    return text.encode("utf-8", errors="ignore").decode("utf-8", errors="ignore")


def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if file_name.endswith(".docx"):
        document = Document(uploaded_file)
        return "\n".join(p.text for p in document.paragraphs)

    if file_name.endswith((".txt", ".md")):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file type")


def generate_testcases(requirement_text, user_request):
    requirement_text = clean_text(requirement_text)
    user_request = clean_text(user_request)

    api_key = st.session_state.get("openai_api_key", "").strip()

    if not api_key:
        raise ValueError("Please enter your OpenAI API key in the sidebar.")

    client = OpenAI(api_key=api_key)

    prompt = f"""
Requirement document:
\"\"\"
{requirement_text}
\"\"\"

User request:
{user_request}

Generate test cases in the required JSON format.
"""

    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5.5"),
        input=[
            {"role": "developer", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        text={"format": TESTCASE_SCHEMA}
    )

    return json.loads(response.output_text)


def testcases_to_dataframe(test_cases):
    return pd.DataFrame(test_cases)


st.set_page_config(page_title="Requirement Test Case Chatbot", layout="wide")
st.title("Requirement Test Case Chatbot")

if "openai_api_key" not in st.session_state:
    st.session_state.openai_api_key = ""

if "requirement_text" not in st.session_state:
    st.session_state.requirement_text = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

api_key = st.sidebar.text_input(
    "OpenAI API Key",
    type="password",
    value=st.session_state.openai_api_key
)

if api_key:
    st.session_state.openai_api_key = api_key

uploaded_file = st.file_uploader(
    "Upload requirement document",
    type=["pdf", "docx", "txt", "md"]
)

MAX_FILE_SIZE_MB = 5
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

if uploaded_file:
    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
        st.error(f"File is too large. Maximum allowed size is {MAX_FILE_SIZE_MB} MB.")
        st.stop()

    st.session_state.requirement_text = clean_text(extract_text(uploaded_file))
    st.success("Requirement document loaded.")

    with st.expander("Preview extracted requirement text"):
        st.write(st.session_state.requirement_text[:5000])

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_message = st.chat_input(
    "Ask me to generate test cases, e.g. Generate high priority functional and negative test cases."
)

if user_message:
    if not st.session_state.requirement_text:
        st.warning("Please upload a requirement document first.")
        st.stop()

    if not st.session_state.openai_api_key.strip():
        st.warning("Please enter your OpenAI API key in the sidebar first.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_message})

    with st.chat_message("user"):
        st.write(user_message)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Generating test cases..."):
                result = generate_testcases(
                    st.session_state.requirement_text,
                    user_message
                )

            st.subheader("Summary")
            st.write(result["summary"])

            if result["assumptions"]:
                st.subheader("Assumptions")
                for assumption in result["assumptions"]:
                    st.write(f"- {assumption}")

            st.subheader("Generated Test Cases")
            df = testcases_to_dataframe(result["test_cases"])
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download test cases as CSV",
                data=csv,
                file_name="generated_test_cases.csv",
                mime="text/csv"
            )

            assistant_message = f"Generated {len(result['test_cases'])} test cases."
            st.session_state.messages.append(
                {"role": "assistant", "content": assistant_message}
            )

        except Exception as error:
            st.error(f"Error: {error}")