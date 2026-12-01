LLM-Powered File System Assistant

Manage resume files in plain English. An LLM (Google Gemini) decides which file tool to call; Python does the actual file work.

Project layout
File	Purpose
fs_tools.py	Part A: read_file, list_files, write_file, search_in_file
llm_file_assistant.py	Part B: tool schemas and the tool-calling loop (interactive CLI)
generate_samples.py	Creates the 8 dummy resumes in resumes/
test_fs_tools.py	Quick checks for the tools (no API key needed)
resumes/	4 PDF, 4 TXT, 2 DOCX sample resumes
Setup
bash
python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env

Open .env and set GEMINI_API_KEY (free key from aistudio.google.com/apikey). Optionally set GEMINI_MODEL (default gemini-3.5-flash-lite) if you want a different model.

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