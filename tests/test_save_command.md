# Test: Save Command Feature

## Setup

1. Launch RAG-Chatbot.app (double-click)
2. Wait for window to load

## Test Steps

### Test 1: Upload and Save File

1. Drag & drop `test_upload.txt` into the chat
2. Verify message shows: "✅ Added test_upload.txt to context"
3. Verify message shows: "💡 Type `save test_upload.txt` to make it persistent"
4. Type in chat: `save test_upload.txt`
5. Verify message shows: "💾 Saving test_upload.txt to persistent context..."
6. Verify message shows: "✅ test_upload.txt saved to persistent context!"

### Test 2: Verify File Persisted

1. Check `persistent-context-files/` folder
2. Verify `test_upload.txt` exists
3. Close and reopen RAG-Chatbot.app
4. Ask: "what files do you have?"
5. Verify it mentions test_upload.txt content

### Test 3: Invalid Filename

1. Type: `save nonexistent.txt`
2. Verify error message shows available files

### Test 4: Duplicate Filename

1. Upload same file again
2. Type: `save test_upload.txt`
3. Verify creates `test_upload_1.txt` or similar

## Expected Results

- ✅ Files copy to persistent folder
- ✅ Vectorstore reloads without restart
- ✅ Files available in new sessions
- ✅ Simple text command (no broken UI buttons)
