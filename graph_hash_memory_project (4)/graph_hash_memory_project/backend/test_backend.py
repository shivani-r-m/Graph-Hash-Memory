import sys
import os
import traceback

# Add current directory to path so we can import 'app'
sys.path.append(os.getcwd())

print("Attempting to import app.main...")
try:
    from app.main import app
    from app.core.graph import graph_manager
    from app.core.search import search_engine
    
    print("Successfully imported app.main")
    
    print(f"Graph nodes: {graph_manager.graph.number_of_nodes()}")
    print(f"Search engine loaded: {search_engine.model is not None}")
    
    if search_engine.embeddings is None:
        print("Warning: Search engine has no embeddings.")
    else:
        print("Search engine embeddings ready.")
        
    print("Backend check passed!")
    
except Exception as e:
    print("\nCRITICAL ERROR DURING STARTUP:")
    traceback.print_exc()
