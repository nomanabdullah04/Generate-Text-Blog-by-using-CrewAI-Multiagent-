# CrewAI Multi-Source Tech Blog Generator

A Python project that uses CrewAI to research a technical topic from one or more sources and generate a grounded Markdown blog post.

The project currently uses:

- A `Multi-Source Tech Researcher` agent
- A `Technical Blog Writer` agent
- A sequential CrewAI process
- A universal source reader for YouTube, web articles, and local files
- Configurable Hugging Face, Groq, Gemini, or Ollama LLM providers
- A final Markdown output saved to `new-blog-post.md`

## What the Project Does

1. `main.py` defines a topic and a list of source strings.
2. The Crew starts the research task.
3. The researcher uses `Universal Content Reader` to inspect each source.
4. The researcher extracts key facts, definitions, comparisons, and practical takeaways.
5. The writing task receives the research result.
6. The writer creates a Markdown blog post grounded in the inspected sources.
7. CrewAI prints the final result and writes it to `new-blog-post.md`.

## Working Flow Diagram

```mermaid
flowchart LR
    U["User / main.py"] -->|"topic + sources"| C["CrewAI Crew"]
    C -->|"Process.sequential"| R["Research Task"]
    R --> A["Multi-Source Tech Researcher"]
    A --> T["Universal Content Reader"]

    T --> Y["YouTube URL or video ID<br/>Transcript"]
    T --> W["Webpage URL<br/>Article text"]
    T --> L["Local file<br/>TXT / MD / PDF"]

    Y --> O["Extracted source text"]
    W --> O
    L --> O
    O -->|"facts, definitions,<br/>comparisons, takeaways"| P["Research report"]
    P --> B["Writing Task"]
    B --> V["Technical Blog Writer"]
    V -->|"grounded Markdown article"| D["Crew output"]
    D --> E["Terminal result"]
    D --> F["new-blog-post.md"]

    M["LLM configuration<br/>agents.py"] --> A
    M --> V
    X["LLM_PROVIDER / LLM_MODEL<br/>API keys / provider URLs"] --> M
```

## Supported Sources

The `Universal Content Reader` tool accepts one source string at a time:

| Source type | Example |
| --- | --- |
| YouTube URL | `https://youtu.be/ly5tHVHEGqs?si=...` |
| YouTube video ID | `ly5tHVHEGqs` |
| Web article URL | `https://example.com/article` |
| Local text file | `D:\documents\notes.txt` |
| Local Markdown file | `D:\documents\notes.md` |
| Local PDF file | `D:\documents\paper.pdf` |

YouTube URLs can use `youtu.be`, `youtube.com/watch`, `/shorts/`, `/embed/`, or `/live/` forms. The tool extracts the video transcript. Web URLs are fetched and converted to readable text. Local files are read directly; PDFs use `pypdf`.

## Project Files

| File | Purpose |
| --- | --- |
| `main.py` | Defines the topic and sources, creates the Crew, starts the workflow, and prints the result |
| `agents.py` | Normalizes LLM provider/model configuration and defines the two agents |
| `task.py` | Defines the research task and the writing task |
| `tools.py` | Defines `UniversalSourceTool` and creates the `source_tool` instance |
| `requirement.txt` | Python dependencies |
| `.env` | Local provider/model settings and API keys; should not be committed |
| `new-blog-post.md` | Generated blog output after the writing task succeeds |

## Requirements

- Windows 10/11 or another supported operating system
- Python 3.10 or newer
- Internet access for web pages, YouTube transcripts, and remote LLM providers
- A working LLM provider:
  - Hugging Face
  - Groq
  - Gemini
  - Ollama running locally
- Enough disk space for CrewAI, ChromaDB, sentence-transformers, and model downloads

The dependency file is named `requirement.txt` (without an `s`). It includes:

```text
crewai[chromadb,litellm]
crewai-tools
python-dotenv
langchain-huggingface
sentence-transformers
requests
beautifulsoup4
youtube-transcript-api
pypdf
```

## Installation

Open PowerShell in the project directory:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r .\requirement.txt
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Environment Configuration

Create a `.env` file in the project root. The project supports the following variables:

```dotenv
LLM_PROVIDER=huggingface
LLM_MODEL=meta-llama/Llama-3.1-8B-Instruct
LLM_CONTEXT_WINDOW=16384

HF_API_KEY=your_hugging_face_key
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key

HF_BASE_URL=https://router.huggingface.co/v1
OLLAMA_BASE_URL=http://localhost:11434
```

Only the key for the selected provider is normally required. Ollama does not require an API key.

The `LLM_PROVIDER` value can be:

- `huggingface` or `hf`
- `groq`
- `gemini`
- `ollama`

`LLM_MODEL` can contain a provider prefix, for example:

```text
huggingface/meta-llama/Llama-3.1-8B-Instruct
groq/llama-3.3-70b-versatile
gemini/gemini-2.0-flash
ollama/qwen2.5:7b
```

The model normalization logic in `agents.py`:

- Keeps an existing supported provider prefix.
- Adds the configured provider prefix when `LLM_PROVIDER` is set.
- Recognizes Gemini model names that begin with `gemini`.
- Recognizes Ollama models containing `:` but not `/`.
- Uses Groq automatically when `GROQ_API_KEY` is present and no Hugging Face key is present.
- Falls back to Hugging Face when no provider can be inferred.

For Hugging Face, `HF_API_KEY`, `HUGGINGFACEHUB_API_TOKEN`, or `HF_TOKEN` can provide the key. For Gemini, `GEMINI_API_KEY` or `GOOGLE_API_KEY` can provide the key.

> Never commit real API keys. Add `.env` to `.gitignore` and use placeholders when sharing examples.

## Running the Project

Activate the virtual environment and run:

```powershell
python .\main.py
```

The current `main.py` uses:

```python
inputs = {
    "topic": "AI vs ML vs DL vs Data Science",
    "sources": [
        "https://youtu.be/ly5tHVHEGqs?si=gniOyRmTE90ddzxc"
    ],
}
```

The Crew uses `Process.sequential`, so the writer starts after the researcher finishes. The Crew has memory and cache enabled and a maximum request rate of 100 RPM.

## Changing the Topic and Sources

Edit `inputs` in `main.py`:

```python
inputs = {
    "topic": "Your topic",
    "sources": [
        "https://example.com/article",
        "D:\\documents\\notes.pdf",
        "https://youtu.be/VIDEO_ID",
    ],
}
```

The `sources` value is a Python list. CrewAI converts the list to a string when it injects `{sources}` into task descriptions.

For local Windows paths in Python strings, use:

- A raw string: `r"D:\documents\notes.pdf"`
- Double backslashes: `"D:\\documents\\notes.pdf"`

## Changing the LLM

Set variables in `.env`, for example:

```dotenv
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=your_groq_key
```

Or use a fully prefixed model:

```dotenv
LLM_MODEL=ollama/qwen2.5:7b
OLLAMA_BASE_URL=http://localhost:11434
```

When using Ollama, start the Ollama service and pull the selected model before running the project.

## Changing Agent Behavior

Edit `agents.py` to change:

- Agent roles
- Goals
- Backstories
- Verbosity
- Memory
- Delegation behavior
- The LLM passed to each agent
- The tools assigned to an agent

The researcher currently has delegation enabled and both agents have `source_tool`. The writer has memory enabled and delegation disabled.

## Changing Tasks

Edit `task.py` to change:

- Research instructions
- Expected research output
- Writing instructions
- Expected blog output
- Task tools
- Task agents
- The output filename

The writing task currently uses:

```python
output_file="new-blog-post.md"
```

Changing this value changes where the final Markdown output is written.

## Troubleshooting

### `ModuleNotFoundError`

Activate the virtual environment and install dependencies:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r .\requirement.txt
```

### API key or authentication errors

- Confirm that the selected provider key exists in `.env`.
- Confirm that the key has access to the selected model.
- Confirm that `LLM_PROVIDER` and `LLM_MODEL` agree.
- If using Hugging Face, confirm that `HF_API_KEY`, `HUGGINGFACEHUB_API_TOKEN`, or `HF_TOKEN` is set.
- If using Gemini, confirm that `GEMINI_API_KEY` or `GOOGLE_API_KEY` is set.

### Ollama connection errors

- Confirm that Ollama is running.
- Confirm that `OLLAMA_BASE_URL` is correct.
- Pull the model with Ollama before using it.
- Confirm that the model name in `LLM_MODEL` matches the installed model.

### YouTube transcript errors

- Confirm that the video has a transcript.
- Confirm that the video ID or URL is valid.
- Some videos disable transcripts or restrict transcript access.
- Try another video or a local transcript file.

### Web article extraction errors

- Confirm that the URL is reachable.
- Some sites block automated requests or require JavaScript.
- Try a different article URL or save the article text to a local `.txt`/`.md` file.

### PDF or local file errors

- Confirm that the path exists.
- Confirm that the file is readable.
- Use a raw Python string or double backslashes for Windows paths.
- Scanned PDFs may contain no extractable text; OCR may be required.

### `new-blog-post.md` is missing

The output file is created by the writing task. Confirm that:

- The Crew completed without an exception.
- The writing task reached its output step.
- The current working directory is writable.
- `output_file` in `task.py` is still set to `new-blog-post.md`.

## Important Notes

- The project is a sequential two-task Crew, not a parallel Crew.
- The researcher and writer both receive `source_tool`.
- The writing task does not explicitly declare task context, but CrewAI sequential task execution passes prior task output to later tasks.
- The universal tool truncates extracted text to 8,000 characters per source call by default.
- YouTube transcript extraction uses `youtube-transcript-api`.
- Web extraction uses `requests` and `BeautifulSoup`.
- PDF extraction uses `pypdf`.
- The project currently has no command-line arguments; edit `main.py` to change the topic and sources.
#   G e n e r a t e - T e x t - B l o g - b y - u s i n g - C r e w A I - M u l t i a g e n t -  
 