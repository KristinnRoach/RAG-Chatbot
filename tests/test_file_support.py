"""
Minimal test for supported file formats
"""
import os
import tempfile
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from app import load_and_process_documents


# Test file contents
TEST_CONTENT = {
    'test.js': 'console.log("test");',
    'test.jsx': 'const App = () => <div>Hello</div>;',
    'test.ts': 'const x: number = 5;',
    'test.tsx': 'const App: React.FC = () => <div>Hello</div>;',
    'test.md': '# Test\nMarkdown content',
    'test.json': '{"key": "value"}',
    'test.html': '<div>Hello</div>',
    'test.css': 'body { color: red; }',
    'test.yaml': 'key: value',
    'test.xml': '<root>test</root>',
    'test.svg': '<svg><circle cx="50" cy="50" r="40"/></svg>',
    'test.csv': 'name,value\ntest,123',
    'test.py': 'def hello():\n    print("world")',
    'test.sql': 'SELECT * FROM users;',
    'test.sh': '#!/bin/bash\necho "test"',
    'test.scss': '$color: red;\nbody { color: $color; }',
    'test.sass': '$color: red\nbody\n  color: $color',
    'test.rtf': 'RTF plain text content',
    'test.txt': 'Plain text',
}

def test_supported_formats():
    """Test which file formats are successfully loaded"""
    
    # Create temp directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        for filename, content in TEST_CONTENT.items():
            filepath = os.path.join(tmpdir, filename)
            with open(filepath, 'w') as f:
                f.write(content)
        
        # Try to load documents
        try:
            docs = load_and_process_documents(tmpdir)
            print(f"✅ Successfully loaded {len(docs)} chunks from {len(TEST_CONTENT)} files")
            
            # Check which files were loaded
            loaded_files = set()
            for doc in docs:
                source = doc.metadata.get('source', '')
                if source:
                    loaded_files.add(os.path.basename(source))
            
            print(f"\n📊 Results:")
            for filename in TEST_CONTENT.keys():
                status = "✅" if filename in loaded_files else "❌"
                print(f"  {status} {filename}")
            
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

if __name__ == "__main__":
    test_supported_formats()
