"""
RAG Chatbot with Memory using Groq LLM and Hugging Face Embeddings
Built with latest versions of Chainlit, LangChain, and Groq
"""

from typing import List
import os

# Disable tokenizers parallelism warning
os.environ["TOKENIZERS_PARALLELISM"] = "false"
from groq import Groq
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import ConversationalRetrievalChain
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain.memory import ConversationBufferMemory
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader, Docx2txtLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import chainlit as cl
from dotenv import load_dotenv
import shutil

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# Configuration
# ============================================================================

DOCS_FOLDER_PATH = "./persistent-context-files"  # Your documents folder
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model Configuration
GROQ_MODEL = "llama-3.3-70b-versatile"  # Latest Groq model (Nov 2025)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # Open-source embeddings

# RAG Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TEMPERATURE = 0

# ============================================================================
# Document Processing Functions
# ============================================================================

def copy_to_persistent(source_path: str, filename: str, dest_dir: str = DOCS_FOLDER_PATH) -> str:
    """
    Copy a file to the persistent directory with conflict handling.
    
    Args:
        source_path: Path to source file
        filename: Desired filename in destination
        dest_dir: Destination directory (defaults to DOCS_FOLDER_PATH)
        
    Returns:
        str: Path to copied file, or None if failed
    """
    try:
        # Validate source exists
        if not os.path.exists(source_path):
            print(f"Error: Source file does not exist: {source_path}")
            return None
        
        # Ensure destination directory exists
        os.makedirs(dest_dir, exist_ok=True)
        
        # Handle filename conflicts
        dest_path = os.path.join(dest_dir, filename)
        base_name, ext = os.path.splitext(filename)
        counter = 1
        
        while os.path.exists(dest_path):
            new_filename = f"{base_name}_{counter}{ext}"
            dest_path = os.path.join(dest_dir, new_filename)
            counter += 1
        
        # Copy the file
        shutil.copy2(source_path, dest_path)
        
        print(f"✓ Copied to persistent: {filename} -> {os.path.basename(dest_path)}")
        return dest_path
        
    except PermissionError as e:
        print(f"Error: Permission denied: {e}")
        return None
    except Exception as e:
        print(f"Error copying file: {e}")
        return None


def reload_persistent_vectorstore() -> FAISS:
    """
    Reload the global vector store from persistent documents folder.
    Used when files are added/removed to refresh the vectorstore without restart.
    
    Returns:
        FAISS vectorstore or None if no documents
    """
    global vectorstore
    
    try:
        print(f"Reloading vectorstore from {DOCS_FOLDER_PATH}...")
        splits = load_and_process_documents(DOCS_FOLDER_PATH)
        
        if not splits:
            print("No documents found, vectorstore set to None")
            vectorstore = None
            return None
        
        # Rebuild vectorstore
        vectorstore = initialize_vectorstore(splits, embeddings_model)
        print(f"✓ Vectorstore reloaded successfully")
        return vectorstore
        
    except Exception as e:
        print(f"Error reloading vectorstore: {e}")
        return None


def load_and_process_documents(docs_folder_path: str) -> List[Document]:
    """
    Load and process documents from a folder (PDF, JS, TS, MD, JSON, etc).
    
    Args:
        docs_folder_path: Path to folder containing document files
        
    Returns:
        List of processed document chunks
    """
    documents = []
    
    # Check if folder exists
    if not os.path.exists(docs_folder_path):
        raise FileNotFoundError(f"Documents folder not found: {docs_folder_path}")
    
    # Supported file extensions
    supported_extensions = {
        '.pdf': 'pdf',
        '.js': 'text',
        '.jsx': 'text',
        '.ts': 'text',
        '.tsx': 'text',
        '.py': 'text',
        '.md': 'text',
        '.json': 'text',
        '.html': 'text',
        '.htm': 'text',
        '.css': 'text',
        '.scss': 'text',
        '.sass': 'text',
        '.yaml': 'text',
        '.yml': 'text',
        '.xml': 'text',
        '.svg': 'text',
        '.csv': 'text',
        '.sql': 'text',
        '.sh': 'text',
        '.bash': 'text',
        '.txt': 'text',
        '.docx': 'docx',
        '.rtf': 'text',
    }
    
    # Get all supported files (including subdirectories)
    all_files = []
    for root, dirs, files in os.walk(docs_folder_path):
        for file in files:
            if any(file.endswith(ext) for ext in supported_extensions.keys()):
                # Store relative path from docs_folder_path
                rel_path = os.path.relpath(os.path.join(root, file), docs_folder_path)
                all_files.append(rel_path)
    
    if not all_files:
        print(f"⚠️  No files found in {docs_folder_path}")
        print("   You can add files later via drag & drop in the chat interface")
        return []
    
    print(f"Loading {len(all_files)} files...")
    
    # Load files by type
    for rel_file_path in all_files:
        file_path = os.path.join(docs_folder_path, rel_file_path)
        file_ext = os.path.splitext(rel_file_path)[1].lower()
        
        try:
            if supported_extensions[file_ext] == 'pdf':
                loader = PyPDFLoader(file_path)
            elif supported_extensions[file_ext] == 'docx':
                loader = Docx2txtLoader(file_path)
            else:
                loader = TextLoader(file_path, encoding='utf-8')
            
            documents.extend(loader.load())
            print(f"✓ Loaded: {rel_file_path}")
        except Exception as e:
            print(f"✗ Error loading {rel_file_path}: {str(e)}")
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, 
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"✓ Created {len(splits)} document chunks")
    
    return splits


def initialize_vectorstore(splits: List[Document], embeddings_model) -> FAISS:
    """
    Initialize FAISS vector store with document chunks.
    
    Args:
        splits: List of document chunks
        embeddings_model: Embedding model instance
        
    Returns:
        FAISS vector store
    """
    print("Creating vector store...")
    vectorstore = FAISS.from_documents(
        documents=splits, 
        embedding=embeddings_model
    )
    print("✓ Vector store created successfully")
    return vectorstore


# ============================================================================
# Initialize Models and Vector Store
# ============================================================================

print("=" * 60)
print("Initializing RAG Chatbot...")
print("=" * 60)

# Initialize embeddings model (Hugging Face - open source)
print("\n1. Loading embeddings model...")
embeddings_model = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={'device': 'cpu'},  # Use 'cuda' if GPU available
    encode_kwargs={'normalize_embeddings': True}
)
print(f"✓ Loaded: {EMBEDDING_MODEL}")

# Load and process documents
print(f"\n2. Processing documents from: {DOCS_FOLDER_PATH}")
splits = load_and_process_documents(DOCS_FOLDER_PATH)

# Initialize vector store (only if we have documents)
print("\n3. Building vector database...")
if splits:
    vectorstore = initialize_vectorstore(splits, embeddings_model)
else:
    vectorstore = None
    print("⚠️  Starting without persistent documents (drag & drop files in chat)")

# Initialize Groq LLM (latest version)
print("\n4. Initializing Groq LLM...")
model = ChatGroq(
    model=GROQ_MODEL,
    temperature=TEMPERATURE,
    groq_api_key=GROQ_API_KEY,
    max_tokens=8192,  # Maximum context for response
)
print(f"✓ Model: {GROQ_MODEL}")

print("\n" + "=" * 60)
print("✓ Initialization Complete!")
print("=" * 60 + "\n")


# ============================================================================
# Chainlit Event Handlers
# ============================================================================

@cl.on_chat_start
async def on_chat_start():
    """
    Initialize the chat session when user connects.
    Sets up retriever, memory, and conversational chain.
    """
    
    # Send welcome message
    if vectorstore:
        welcome_msg = (
            "🚀 **Welcome to Your RAG Expert Assistant!**\n\n"
            f"Powered by **Groq** ({GROQ_MODEL}) and **Hugging Face** embeddings.\n\n"
            "💬 Ask me anything!\n\n"
        )
    else:
        welcome_msg = (
            "🚀 **Welcome to Your RAG Expert Assistant!**\n\n"
            f"Powered by **Groq** ({GROQ_MODEL}) and **Hugging Face** embeddings.\n\n"
            "📎 **No persistent documents loaded.** Drag & drop files to get started!\n\n"
        )
    await cl.Message(content=welcome_msg).send()
    
    # Create retriever from vector store (if available)
    if vectorstore:
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 6}  # Retrieve top 6 relevant chunks
        )
    else:
        retriever = None

    # Reasonable ranges for search_kwargs={"k": <numChunks>}:

    # k=3-5: Focused, precise answers. Good for specific questions
    # k=6-10: Balanced. Good general purpose (your current 8 is here)
    # k=10-15: Broader context. Good for summaries or complex questions
    # k=15+: Risk of hitting token limits and adding noise
    
    # Initialize chat history
    message_history = ChatMessageHistory()
    
    # Create conversation memory
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        output_key="answer",
        chat_memory=message_history,
        return_messages=True,
    )
    
    # Create conversational retrieval chain (only if we have a retriever)
    if retriever:
        chain = ConversationalRetrievalChain.from_llm(
            llm=model,
            chain_type="stuff",  # Stuff all context into prompt
            retriever=retriever,
            memory=memory,
            return_source_documents=True,
            verbose=False,
        )
        cl.user_session.set("chain", chain)
    else:
        # No persistent documents, chain will be created when files are uploaded
        cl.user_session.set("chain", None)
        cl.user_session.set("memory", memory)
    print(f"✓ New chat session started")


@cl.on_message
async def on_message(message: cl.Message):
    """
    Handle incoming messages from users.
    Processes query through RAG chain and returns answer with sources.
    
    Args:
        message: User's message object from Chainlit
    """
    
    # Handle file uploads
    if message.elements:
        for element in message.elements:
            if hasattr(element, 'path'):
                try:
                    # Load the uploaded file
                    file_path = element.path
                    file_ext = os.path.splitext(element.name)[1].lower()
                    
                    # Check if supported
                    supported = ['.pdf', '.js', '.jsx', '.ts', '.tsx', '.py', '.md', '.json', '.html', '.htm', '.css', '.scss', '.sass', '.yaml', '.yml', '.xml', '.svg', '.csv', '.sql', '.sh', '.bash', '.txt', '.docx', '.rtf']
                    if file_ext not in supported:
                        await cl.Message(content=f"❌ File type {file_ext} not supported. Supported: {', '.join(supported)}").send()
                        continue
                    
                    # Load document
                    if file_ext == '.pdf':
                        loader = PyPDFLoader(file_path)
                    elif file_ext == '.docx':
                        loader = Docx2txtLoader(file_path)
                    else:
                        loader = TextLoader(file_path, encoding='utf-8')
                    
                    docs = loader.load()
                    
                    # Split into chunks
                    text_splitter = RecursiveCharacterTextSplitter(
                        chunk_size=CHUNK_SIZE,
                        chunk_overlap=CHUNK_OVERLAP
                    )
                    splits = text_splitter.split_documents(docs)
                    
                    # Build or update combined vector store (session + persistent)
                    session_vectorstore = cl.user_session.get("session_vectorstore")
                    
                    if session_vectorstore:
                        # Add new documents to existing session store
                        session_vectorstore.add_documents(splits)
                    else:
                        # Create new session store and merge with persistent docs if they exist
                        session_vectorstore = FAISS.from_documents(splits, embeddings_model)
                        if vectorstore:
                            # Merge persistent docs into session store
                            session_vectorstore.merge_from(vectorstore)
                        cl.user_session.set("session_vectorstore", session_vectorstore)
                    
                    # Update retriever to use combined docs
                    chain = cl.user_session.get("chain")
                    combined_retriever = session_vectorstore.as_retriever(
                        search_type="similarity",
                        search_kwargs={"k": 8}
                    )
                    
                    if chain:
                        # Update existing chain's retriever
                        chain.retriever = combined_retriever
                    else:
                        # Create chain for the first time (no persistent docs case)
                        memory = cl.user_session.get("memory")
                        chain = ConversationalRetrievalChain.from_llm(
                            llm=model,
                            chain_type="stuff",
                            retriever=combined_retriever,
                            memory=memory,
                            return_source_documents=True,
                            verbose=False,
                        )
                        cl.user_session.set("chain", chain)
                    
                    # Store file info in session for potential saving
                    session_files = cl.user_session.get("uploaded_files", [])
                    session_files.append({
                        "path": file_path,
                        "name": element.name
                    })
                    cl.user_session.set("uploaded_files", session_files)
                    
                    await cl.Message(
                        content=f"✅ Added **{element.name}** to context ({len(splits)} chunks)\n\n"
                                f"💡 Type `save {element.name}` to make it persistent across sessions"
                    ).send()
                    
                except Exception as e:
                    await cl.Message(content=f"❌ Error loading {element.name}: {str(e)}").send()
        
        # If only files were uploaded, return early
        if not message.content.strip():
            return
    
    # Check for save command
    if message.content.strip().lower().startswith("save "):
        filename = message.content.strip()[5:].strip()
        uploaded_files = cl.user_session.get("uploaded_files", [])
        
        # Find the file
        file_info = next((f for f in uploaded_files if f["name"] == filename), None)
        
        if not file_info:
            await cl.Message(
                content=f"❌ File '{filename}' not found in session uploads.\n\n"
                        f"Available files: {', '.join([f['name'] for f in uploaded_files]) if uploaded_files else 'None'}"
            ).send()
            return
        
        # Copy to persistent
        await cl.Message(content=f"💾 Saving **{filename}** to persistent context...").send()
        
        try:
            dest_path = copy_to_persistent(file_info["path"], file_info["name"])
            if dest_path:
                # Reload vectorstore
                reload_persistent_vectorstore()
                await cl.Message(
                    content=f"✅ **{filename}** saved to persistent context!\n\n"
                            f"This file is now available across all sessions."
                ).send()
            else:
                await cl.Message(content=f"❌ Failed to save {filename}").send()
        except Exception as e:
            await cl.Message(content=f"❌ Error: {str(e)}").send()
        
        return
    
    # Retrieve the chain from user session
    chain = cl.user_session.get("chain")
    
    if not chain:
        await cl.Message(
            content="📎 **Please upload documents first!**\n\n"
                    "Drag & drop files into the chat or click the attachment icon to get started."
        ).send()
        return
    
    # Create callback handler for async operations
    cb = cl.AsyncLangchainCallbackHandler()
    
    # Send thinking indicator
    thinking_msg = cl.Message(content="🤔 Thinking...")
    await thinking_msg.send()
    
    try:
        # Get response from the chain
        res = await chain.ainvoke(
            {"question": message.content}, 
            callbacks=[cb]
        )
        
        answer = res["answer"]
        source_documents = res["source_documents"]
        
        # Remove thinking message
        await thinking_msg.remove()
        
        text_elements = []
        
        # Process source documents
        if source_documents:
            for source_idx, source_doc in enumerate(source_documents):
                source_name = f"source_{source_idx + 1}"
                
                # Extract metadata
                page = source_doc.metadata.get('page', None)
                source_file = source_doc.metadata.get('source', 'Unknown')
                
                # Format metadata based on file type
                if page is not None:
                    metadata_str = f"**Page {page}** | {os.path.basename(source_file)}"
                else:
                    metadata_str = f"**{os.path.basename(source_file)}**"
                
                # Create text element for each source with metadata
                text_elements.append(
                    cl.Text(
                        content=f"{metadata_str}\n\n{source_doc.page_content}",
                        name=source_name,
                        display="side"  # Display in sidebar
                    )
                )
            
            source_names = [text_el.name for text_el in text_elements]
            
            # Append sources to answer
            if source_names:
                answer += f"\n\n---\n📚 **Sources:** {', '.join(source_names)}"
                answer += f"\n\n*Click on source names to view the relevant document excerpts.*"
            else:
                answer += "\n\n---\n❌ No sources found"
        else:
            answer += "\n\n---\n⚠️ Answer generated without specific document context"
        
        # Send response with source documents
        await cl.Message(
            content=answer, 
            elements=text_elements
        ).send()
        
    except Exception as e:
        # Remove thinking message on error
        await thinking_msg.remove()
        
        # Send error message
        await cl.Message(
            content=f"❌ **Error processing your request:**\n\n``````\n\nPlease try again or rephrase your question."
        ).send()
        print(f"Error: {str(e)}")


@cl.action_callback("save_to_persistent")
async def on_save_to_persistent(action: cl.Action):
    """
    Handle saving uploaded file to persistent context.
    Copies file and reloads vectorstore for all sessions.
    """
    try:
        file_path = action.value["file_path"]
        filename = action.value["filename"]
        
        # Send processing message
        await cl.Message(content=f"💾 Saving **{filename}** to persistent context...").send()
        
        # Copy file to persistent folder
        dest_path = copy_to_persistent(file_path, filename)
        
        if not dest_path:
            await cl.Message(content=f"❌ Failed to save {filename}. Check permissions.").send()
            return
        
        # Reload vectorstore
        new_vectorstore = reload_persistent_vectorstore()
        
        if not new_vectorstore:
            await cl.Message(content=f"❌ Failed to reload vectorstore after saving {filename}.").send()
            return
        
        # Update current session's retriever if it has a chain
        chain = cl.user_session.get("chain")
        session_vectorstore = cl.user_session.get("session_vectorstore")
        
        if chain:
            # If session has its own uploaded files, merge with new persistent store
            if session_vectorstore:
                # Merge persistent docs into session store
                session_vectorstore.merge_from(new_vectorstore)
                chain.retriever = session_vectorstore.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 8}
                )
            else:
                # Just use the new persistent store
                chain.retriever = new_vectorstore.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 6}
                )
        
        await cl.Message(
            content=f"✅ **{os.path.basename(dest_path)}** saved to persistent context!\n\n"
                    f"📁 Location: `{DOCS_FOLDER_PATH}`\n"
                    f"🔄 Vectorstore reloaded - file is now available immediately."
        ).send()
        
    except Exception as e:
        await cl.Message(content=f"❌ Error: {str(e)}").send()
        print(f"Error in save_to_persistent: {e}")


@cl.on_chat_end
async def on_chat_end():
    """
    Clean up when chat session ends.
    """
    print("✓ Chat session ended")


# ============================================================================
# Run Instructions
# ============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("To run this application, use:")
    print("  chainlit run app.py -w")
    print("=" * 60 + "\n")
