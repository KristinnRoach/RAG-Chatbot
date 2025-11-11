# RAG Chatbot Usage Tips

## How RAG Works

This chatbot uses **semantic search** to find relevant document chunks, then answers based only on what it retrieves. It doesn't have direct access to all your files.

## Asking Effective Questions

### ✅ Do This

- Ask about actual content: "How does the authentication work?"
- Be specific: "What parameters does the createComponent function accept?"
- Use follow-up questions: "What about error handling?" (uses conversation memory)

### ❌ Avoid This

- Asking by filename: "What's in test.js?"
- Vague questions: "Tell me about the code"
- Expecting full file listings: "Show me all functions"

## Key Limitations

**Context Window**: Only top 6 chunks (~6000 chars) retrieved per query

- For broad topics, ask multiple focused questions

**File Loading**:

- Files in `persistent-context-files` folder: Restart app to load
- Drag & drop files: Available only in current session

**No File Awareness**: The LLM only sees retrieved chunks, not file structure

## Best Practices

1. **Check Sources**: Always review the source citations to see what context was used
2. **Rephrase if Needed**: If it says "I don't know", try matching your question to actual content
3. **Build Context**: Use conversation memory - ask related follow-ups
4. **Match Content**: Questions semantically similar to document content get better results

## Ideal Use Cases

- Understanding how specific code/features work
- Finding examples of patterns or implementations
- Exploring relationships between components
- Getting explanations grounded in your actual documentation
