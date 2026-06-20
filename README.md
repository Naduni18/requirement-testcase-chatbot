# Requirement Test Case Chatbot

A standalone AI-powered chatbot that reads a software requirement document and generates structured QA test cases. The app supports requirement documents in PDF, DOCX, TXT, and Markdown formats, then produces test cases with steps, test data, expected results, priority, type, and requirement traceability.

## Features

- Upload requirement documents in `.pdf`, `.docx`, `.txt`, or `.md` format
- Generate functional, negative, boundary, regression, integration, security, usability, and performance test cases
- Chat-style interface built with Streamlit
- OpenAI API key entry through the app sidebar
- CSV export for generated test cases
- File size validation
- Text cleaning for PDF extraction Unicode issues
- Can be packaged as a standalone Windows application using PyInstaller

## Tech Stack

- Python
- Streamlit
- OpenAI API
- Pandas
- PyPDF
- python-docx
- PyInstaller

## Project Structure

```txt
testcase-chatbot/
  app.py
  run_app.py
  requirements.txt
  README.md
```

## Installation

Clone or download this project, then open PowerShell inside the project folder.

Install the required packages:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If you do not have a `requirements.txt` file yet, create one with:

```txt
streamlit
openai
pypdf
python-docx
pandas
pyinstaller
```

## Run The App Locally

Start the Streamlit app:

```powershell
python -m streamlit run app.py
```

The app will open in your browser at:

```txt
http://localhost:8501
```

## How To Use

1. Open the app.
2. Enter your OpenAI API key in the sidebar.
3. Upload a software requirement document.
4. Type a request such as:

```txt
Generate functional, negative, boundary, and regression test cases.
```

5. Review the generated test cases.
6. Download the output as a CSV file.

## Build A Standalone Windows App

Use PyInstaller to package the app.

Recommended build command:

```powershell
pyinstaller --onedir --collect-all streamlit --collect-all openai --collect-all pypdf --collect-all docx --collect-all pandas --add-data "app.py;." run_app.py
```

After the build finishes, run:

```powershell
.\dist\run_app\run_app.exe
```

The standalone app starts a local Streamlit server and opens the chatbot in your default browser.

## API Key

The app does not store your OpenAI API key. The key is entered in the sidebar at runtime and used only for the current app session.

You can get an API key from:

[OpenAI Platform](https://platform.openai.com/api-keys)

## Example Prompts

```txt
Generate high priority functional test cases.
```

```txt
Generate positive, negative, and boundary test cases for this requirement document.
```

```txt
Create regression test cases with preconditions, test data, and expected results.
```

```txt
Generate security and validation test cases.
```

## Output Format

Each generated test case includes:

- Test case ID
- Requirement reference
- Title
- Test type
- Priority
- Preconditions
- Test steps
- Test data
- Expected result

## Troubleshooting

### `streamlit` is not recognized

Run Streamlit using Python:

```powershell
python -m streamlit run app.py
```

### API key missing error

Make sure the API key is entered in the sidebar before generating test cases.

Also ensure `OpenAI()` is not created globally in `app.py`. It should be created only after the user enters an API key.

### UnicodeEncodeError from PDF files

Some PDFs contain invalid Unicode characters after text extraction. The app includes a `clean_text()` function to remove invalid surrogate characters before sending text to the API.

### Standalone app opens many browser tabs

Make sure only `run_app.py` opens the browser. Do not use `webbrowser.open()` inside `app.py`.

### Standalone app crashes

Build using `--onedir` instead of `--onefile`:

```powershell
pyinstaller --onedir --collect-all streamlit --collect-all openai --collect-all pypdf --collect-all docx --collect-all pandas --add-data "app.py;." run_app.py
```

## Notes

- This app requires an internet connection to call the OpenAI API.
- Generated test cases should be reviewed by a QA engineer before use in production.
- Very large requirement documents may need to be split into smaller files.

## Portfolio Description

An AI-powered QA assistant that converts software requirement documents into structured test cases. Built with Python, Streamlit, OpenAI API, and PyInstaller, the project demonstrates document processing, prompt engineering, structured AI output generation, and standalone desktop packaging.
