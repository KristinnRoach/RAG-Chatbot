# Bug Fix: "Add Context File" Feature

## Problem Identified

The "Add Context File" feature (drag & drop file upload) had a critical bug where uploaded files would **replace** the persistent documents instead of being **merged** with them.

### Root Cause

In the `@cl.on_message` handler (lines 317-333), when a file was uploaded:

1. A `session_vectorstore` was created containing only the uploaded file chunks
2. When a chain already existed (meaning persistent docs were loaded), the code would create a retriever from ONLY the session vectorstore
3. This effectively ignored all persistent documents from the `persistent-context-files/` folder

**Original buggy code:**

```python
session_vectorstore = cl.user_session.get("session_vectorstore")
if session_vectorstore:
    session_vectorstore.add_documents(splits)
else:
    session_vectorstore = FAISS.from_documents(splits, embeddings_model)
    cl.user_session.set("session_vectorstore", session_vectorstore)

# BUG: This retriever only contains session docs, not persistent docs!
if chain:
    combined_retriever = session_vectorstore.as_retriever(...)
    chain.retriever = combined_retriever
```

## Solution

The fix ensures that persistent documents and session-uploaded documents are properly merged:

1. When creating the first `session_vectorstore`, merge it with the global `vectorstore` (persistent docs)
2. Use FAISS's `merge_from()` method to combine both vector stores
3. All subsequent file uploads add to the already-merged session store

**Fixed code:**

```python
session_vectorstore = cl.user_session.get("session_vectorstore")

if session_vectorstore:
    # Add new documents to existing session store
    session_vectorstore.add_documents(splits)
else:
    # Create new session store and merge with persistent docs if they exist
    session_vectorstore = FAISS.from_documents(splits, embeddings_model)
    if vectorstore:
        # FIXED: Merge persistent docs into session store
        session_vectorstore.merge_from(vectorstore)
    cl.user_session.set("session_vectorstore", session_vectorstore)

# Now retriever contains BOTH persistent and session docs
combined_retriever = session_vectorstore.as_retriever(...)
```

## Testing

To verify the fix works:

1. Start the app: `chainlit run app.py -w`
2. Ask a question about content in `persistent-context-files/baseline.txt`
3. Upload a new file via drag & drop (e.g., `test_upload.txt`)
4. Ask questions about BOTH the persistent file and the uploaded file
5. Verify that answers reference both sources

### Expected Behavior

- Questions about persistent docs should work ✅
- Questions about uploaded docs should work ✅
- Questions requiring context from BOTH should work ✅
- Source citations should show files from both sources ✅

## Files Modified

- `app.py` (lines 316-338): Fixed file upload merging logic

## Additional Notes

- The fix maintains backward compatibility
- No changes needed to configuration or dependencies
- The `k=8` parameter retrieves top 8 chunks from the combined store
- Session stores are per-user and don't persist after chat ends
