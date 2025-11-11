# RAG Chatbot with Memory

Based on [siddharth-Kharche/RAG-Chatbot-with-Memory](https://github.com/siddharth-Kharche/RAG-Chatbot-with-Memory-) with extended file format support.

## Features

- RAG-powered Q&A over your documents with conversation memory
- Groq LLM (llama-3.3-70b-versatile) + Hugging Face embeddings
- Drag & drop file upload for session-specific context
- Recursive directory scanning
- 25+ supported file formats

## Setup

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
echo "GROQ_API_KEY=your-key-here" > .env

# Add documents to folder
mkdir -p persistent-context-files
# Place your files in persistent-context-files/

# Run

# Browser mode (default)
chainlit run app.py -w

# Desktop app mode (native window, no browser)
python app_desktop.py
```

Get your free Groq API key at https://console.groq.com

**Tip:** Use `./run.sh` for quick terminal launch, or create an Automator app for double-click launching. See [EXECUTABLES.md](EXECUTABLES.md) for more options.

## Supported Formats

**Code**: JS, JSX, TS, TSX, Python, HTML, CSS, SCSS, SASS, SQL, Shell  
**Data**: JSON, YAML, XML, CSV, SVG  
**Documents**: PDF, DOCX, RTF, Markdown, TXT

See [SUPPORTED_DOCUMENTS.md](SUPPORTED_DOCUMENTS.md) for full list.

## Usage

- Place files in `persistent-context-files/` folder (supports subdirectories)
- Restart app to load new files from folder
- Drag & drop files into chat for session-specific context
- Ask specific questions about content (not filenames)

See [USAGE_TIPS.md](USAGE_TIPS.md) for best practices.

## Testing

```bash
python test_file_support.py
```

## Credits

Original implementation by [Siddharth Kharche](https://github.com/siddharth-Kharche)
