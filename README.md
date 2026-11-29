LLM-Powered File System Assistant

Manage resume files in plain English. An LLM (Google Gemini) decides which file tool to call; Python does the actual file work.

Project layout
File	Purpose
fs_tools.py	Part A: read_file, list_files, write_file, search_in_file
llm_file_assistant.py	Part B: tool schemas and the tool-calling loop (interactive CLI)
generate_samples.py	Creates the 8 dummy resumes in resumes/
test_fs_tools.py	Quick checks for the tools (no API key needed)
resumes/	3 PDF, 3 TXT, 2 DOCX sample resumes
Setup
bash
python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env

Open .env and set GEMINI_API_KEY (free key from aistudio.google.com/apikey). Optionally set GEMINI_MODEL (default gemini-3.6-flash) if you want a different model.

The sample resumes are already included. To regenerate them: python generate_samples.py.

Usage

Run from the project folder (the assistant can only access files under the folder it is started in):

bash
python llm_file_assistant.py

Example queries:

Read all resumes in the resumes folder
Find resumes mentioning Python experience
Create a summary file for resume_john_doe.pdf
List only the PDF files
Read resume_xyz.pdf (shows graceful error handling)

Each tool call is printed so you can see what the model is doing:

You: Find resumes mentioning Python experience
  [Tool called: list_files] {"directory": "resumes"}
  [Result: 8 file(s)]
  [Tool called: search_in_file] {"filepath": "resumes/resume_john_doe.pdf", "keyword": "Python"}
  [Result: 4 match(es)]
  ...

Summaries are saved to summaries/. Type quit to exit.

Tools (Part A)

All tools catch their own errors and return a dict (or list) instead of raising.

read_file(filepath) -> dict: {success, filepath, content, metadata}; metadata has filename, extension, size, modified time, word count (and page count for PDFs). On failure: {success: False, error}.
list_files(directory, extension=None) -> list: [{name, size_bytes, modified}, ...]. The extension can be .pdf or pdf, any case. On failure the list holds one {"error": ...} item.
write_file(filepath, content) -> dict: creates parent folders, returns {success, filepath, bytes_written}.
search_in_file(filepath, keyword) -> dict: case-insensitive; returns total_matches and up to 20 matches, each with line, matched_text and context (60 characters either side).
How the LLM integration works (Part B)
Each tool is described to the model with a JSON schema (TOOLS).
The user's question is sent to the model along with those schemas.
If the model replies with a function call, run_tool runs the matching function and the result is sent back as a function response.
Step 3 repeats (max 15 rounds) until the model answers in plain text.

Design notes:

Conversation history is kept, so follow-ups like "now summarize the second one" work.
Tool paths are restricted to the folder you start the script in, so the model can't read or overwrite files elsewhere.
Tool results are capped at 30,000 characters before going back to the model.
Tests
bash
python test_fs_tools.py
Limitations
Scanned (image-only) PDFs have no extractable text and need OCR, which isn't included.
list_files is not recursive.
write_file overwrites existing files without asking.