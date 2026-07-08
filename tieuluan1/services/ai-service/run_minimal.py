"""
AI Service with FULL RAG (Semantic + Graph + LSTM)
PyTorch 2.1.0 compatible with sentence-transformers 2.3.1
"""

import os
os.environ['NEO4J_URI'] = 'bolt://localhost:7687'
os.environ['NEO4J_USER'] = 'neo4j'
os.environ['NEO4J_PASSWORD'] = 'dkstore123'
os.environ['REDIS_URL'] = 'redis://localhost:6379'
os.environ['RNN_WEIGHTS_PATH'] = 'weights/lstm/data80k_best.tflite'
# os.environ['SKIP_CHROMADB'] = '1'  # REMOVED - Semantic search enabled!

# Start uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8007,
        reload=True,
        log_level="info"
    )
