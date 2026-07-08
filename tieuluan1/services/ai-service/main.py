"""
AI Service - PHASE 4: API Endpoints
FastAPI application with RAG pipeline integration
"""

import os
import uuid
import json
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException, Header, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import redis.asyncio as redis

from rag_pipeline import RAGPipeline

# ==================== Configuration ====================

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'dkstore123')
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
CHROMA_DB_PATH = os.getenv('CHROMA_DB_PATH', './data/embeddings/chromadb')
RNN_WEIGHTS_PATH = os.getenv('RNN_WEIGHTS_PATH', 'weights/rnn/data36k_best.weights.h5')

# Session configuration
SESSION_EXPIRY = 3600  # 1 hour

# ==================== FastAPI App ====================

app = FastAPI(
    title='AI Service',
    description='AI-powered recommendation and chat service with RAG pipeline',
    version='2.0.0'
)

# Global instances (initialized on startup)
rag_pipeline: Optional[RAGPipeline] = None
redis_client: Optional[redis.Redis] = None

# ==================== Pydantic Models ====================

class ChatRequest(BaseModel):
    """Request body for chat endpoint"""
    user_id: int = Field(default=0, description="User ID (0 for guest)", ge=0)
    message: str = Field(..., description="User's message", min_length=1, max_length=1000)
    session_id: Optional[str] = Field(None, description="Session ID for conversation history")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 123,
                "message": "Tôi muốn mua laptop giá rẻ",
                "session_id": "abc123-xyz789"
            }
        }

class ChatResponse(BaseModel):
    """Response body for chat endpoint"""
    session_id: str = Field(..., description="Session ID")
    response: str = Field(..., description="AI assistant's response")
    products: List[Dict[str, Any]] = Field(..., description="Recommended products")
    sources: Dict[str, bool] = Field(..., description="Which sources were used")
    metadata: Dict[str, Any] = Field(..., description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123-xyz789",
                "response": "Kính chào Quý khách...",
                "products": [
                    {
                        "product_id": 1,
                        "name": "Laptop Asus",
                        "price": 15000000,
                        "category": "Electronics",
                        "score": 0.95
                    }
                ],
                "sources": {
                    "semantic": True,
                    "graph": True,
                    "rnn": False,
                    "llm": True
                },
                "metadata": {
                    "query_time_ms": 1200,
                    "total_candidates": 25
                }
            }
        }

class RecommendRequest(BaseModel):
    """Request body for recommend endpoint"""
    user_id: int = Field(default=0, description="User ID (0 for guest)", ge=0)
    product_ids: Optional[List[int]] = Field(None, description="Recent product IDs for context")
    category: Optional[str] = Field(None, description="Filter by category")
    price_range: Optional[Dict[str, float]] = Field(None, description="Price range filter")
    top_k: int = Field(10, description="Number of recommendations", ge=1, le=50)
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 123,
                "product_ids": [5, 12, 8],
                "category": "Electronics",
                "price_range": {"min": 0, "max": 10000000},
                "top_k": 10
            }
        }

class RecommendResponse(BaseModel):
    """Response body for recommend endpoint"""
    user_id: int
    products: List[Dict[str, Any]]
    count: int
    sources: Dict[str, bool]
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 123,
                "products": [
                    {
                        "product_id": 15,
                        "name": "Laptop Dell",
                        "price": 18000000,
                        "category": "Electronics",
                        "score": 0.92,
                        "sources": ["semantic", "graph"]
                    }
                ],
                "count": 10,
                "sources": {
                    "semantic": True,
                    "graph": True,
                    "rnn": False
                }
            }
        }

class ExplainResponse(BaseModel):
    """Response body for explain endpoint"""
    product_id: int
    user_id: int
    explanation: str
    reasons: List[str]
    similar_products: List[Dict[str, Any]]
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": 15,
                "user_id": 123,
                "explanation": "Sản phẩm này được gợi ý vì...",
                "reasons": [
                    "Tương tự với sản phẩm bạn đã mua",
                    "Người dùng khác cũng thích"
                ],
                "similar_products": []
            }
        }

# ==================== Startup & Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global rag_pipeline, redis_client
    
    print("="*70)
    print("🚀 Starting AI Service...")
    print("="*70)
    
    try:
        # Initialize RAG Pipeline
        print("\n1. Initializing RAG Pipeline...")
        rag_pipeline = RAGPipeline(
            neo4j_uri=NEO4J_URI,
            neo4j_user=NEO4J_USER,
            neo4j_password=NEO4J_PASSWORD,
            chroma_db_path=CHROMA_DB_PATH,
            rnn_weights_path=RNN_WEIGHTS_PATH
        )
        print("✅ RAG Pipeline initialized")
        
        # Initialize Redis connection
        print("\n2. Connecting to Redis...")
        redis_client = redis.from_url(
            REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        await redis_client.ping()
        print("✅ Redis connected")
        
        print("\n" + "="*70)
        print("✅ AI Service is ready!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Startup failed: {e}")
        import traceback
        traceback.print_exc()
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global rag_pipeline, redis_client
    
    print("\n🛑 Shutting down AI Service...")
    
    if rag_pipeline:
        rag_pipeline.close()
        print("✅ RAG Pipeline closed")
    
    if redis_client:
        await redis_client.close()
        print("✅ Redis connection closed")

# ==================== Helper Functions ====================

async def get_session_history(session_id: str) -> List[Dict]:
    """Get conversation history from Redis"""
    if not redis_client:
        return []
    
    try:
        history_json = await redis_client.get(f"session:{session_id}")
        if history_json:
            return json.loads(history_json)
        return []
    except Exception as e:
        print(f"⚠️  Failed to get session history: {e}")
        return []

async def save_session_history(session_id: str, history: List[Dict]):
    """Save conversation history to Redis"""
    if not redis_client:
        return
    
    try:
        await redis_client.setex(
            f"session:{session_id}",
            SESSION_EXPIRY,
            json.dumps(history)
        )
    except Exception as e:
        print(f"⚠️  Failed to save session history: {e}")

def generate_session_id() -> str:
    """Generate a new session ID"""
    return str(uuid.uuid4())

# ==================== API Endpoints ====================

@app.get('/api/ai/health')
def health_check():
    """Health check endpoint"""
    models_loaded = rag_pipeline is not None
    redis_connected = redis_client is not None
    
    return {
        'status': 'ok',
        'version': '2.0.0',
        'models_loaded': models_loaded,
        'redis_connected': redis_connected,
        'timestamp': datetime.now().isoformat()
    }

@app.post('/api/ai/chat', response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint with RAG pipeline
    
    - Processes user's natural language query
    - Maintains conversation history
    - Returns AI response with product recommendations
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline not initialized"
        )
    
    start_time = datetime.now()
    
    try:
        # Generate or use existing session ID
        session_id = request.session_id or generate_session_id()
        
        # Get conversation history
        history = await get_session_history(session_id)
        
        # Build context from history for better understanding
        context_query = request.message
        if history:
            # Get last user message to understand context
            recent_context = []
            for msg in history[-4:]:  # Last 2 exchanges
                if msg['role'] == 'user':
                    recent_context.append(msg['content'])
            
            # If user is asking follow-up question, add context
            follow_up_keywords = ['cái nào', 'có', 'còn', 'giá rẻ', 'rẻ hơn', 'đắt hơn', 'khác', 'nào khác', 'tốt hơn']
            if any(keyword in request.message.lower() for keyword in follow_up_keywords):
                if recent_context:
                    # Append previous context to help AI understand
                    context_query = f"Trước đó tôi hỏi: {recent_context[-1]}. Bây giờ: {request.message}"
        
        # Process query through RAG pipeline
        result = rag_pipeline.process_query(
            user_query=context_query,
            user_id=str(request.user_id),
            top_k=5
        )
        
        # Check if LLM failed with 403
        if 'error_code' in result.get('metadata', {}) and result['metadata']['error_code'] == '403':
            # Return fallback response without LLM
            result['response'] = (
                "Xin lỗi, hệ thống AI chat tạm thời không khả dụng. "
                "Tuy nhiên, đây là các sản phẩm phù hợp với yêu cầu của bạn:"
            )
            result['sources']['llm'] = False
        
        # Update conversation history
        history.append({
            'role': 'user',
            'content': request.message,
            'timestamp': datetime.now().isoformat()
        })
        history.append({
            'role': 'assistant',
            'content': result['response'],
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 10 messages (5 exchanges)
        if len(history) > 10:
            history = history[-10:]
        
        # Save updated history
        await save_session_history(session_id, history)
        
        # Calculate processing time
        elapsed_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        # Add metadata
        result['metadata']['query_time_ms'] = elapsed_ms
        result['metadata']['session_id'] = session_id
        result['metadata']['user_id'] = request.user_id
        
        return ChatResponse(
            session_id=session_id,
            response=result['response'],
            products=result['products'],
            sources=result['sources'],
            metadata=result['metadata']
        )
        
    except Exception as e:
        print(f"❌ Chat error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {str(e)}"
        )

@app.post('/api/ai/recommend', response_model=RecommendResponse)
async def recommend(request: RecommendRequest):
    """
    Direct recommendation endpoint without chat interface
    
    - Accepts user ID and optional filters
    - Returns product recommendations
    - No conversation history
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline not initialized"
        )
    
    try:
        # Build query from filters
        query_parts = []
        
        if request.category:
            query_parts.append(request.category)
        
        if request.price_range:
            min_price = request.price_range.get('min', 0)
            max_price = request.price_range.get('max')
            if max_price:
                query_parts.append(f"giá từ {int(min_price):,}đ đến {int(max_price):,}đ")
        
        # Default query if no filters
        query = " ".join(query_parts) if query_parts else "Gợi ý sản phẩm"
        
        # Process query
        result = rag_pipeline.process_query(
            user_query=query,
            user_id=str(request.user_id),
            top_k=request.top_k
        )
        
        return RecommendResponse(
            user_id=request.user_id,
            products=result['products'],
            count=len(result['products']),
            sources=result['sources']
        )
        
    except Exception as e:
        print(f"❌ Recommend error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Recommendation failed: {str(e)}"
        )

@app.get('/api/ai/explain/{product_id}', response_model=ExplainResponse)
async def explain(product_id: int, user_id: int):
    """
    Explain why a product is recommended
    
    - Shows reasoning behind recommendation
    - Lists similar products
    - Provides transparency
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline not initialized"
        )
    
    try:
        # TODO: Implement explanation logic
        # For now, return placeholder
        return ExplainResponse(
            product_id=product_id,
            user_id=user_id,
            explanation=f"Sản phẩm {product_id} được gợi ý dựa trên lịch sử mua hàng và sở thích của bạn.",
            reasons=[
                "Tương tự với các sản phẩm bạn đã xem",
                "Được đánh giá cao bởi người dùng khác",
                "Phù hợp với ngân sách của bạn"
            ],
            similar_products=[]
        )
        
    except Exception as e:
        print(f"❌ Explain error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Explanation failed: {str(e)}"
        )

@app.delete('/api/ai/session/{session_id}')
async def delete_session(session_id: str):
    """
    Delete a conversation session
    
    - Clears conversation history
    - Frees up Redis memory
    """
    if not redis_client:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis not connected"
        )
    
    try:
        await redis_client.delete(f"session:{session_id}")
        return {"message": "Session deleted successfully", "session_id": session_id}
        
    except Exception as e:
        print(f"❌ Delete session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Session deletion failed: {str(e)}"
        )

@app.get('/api/ai/session/{session_id}/history')
async def get_history(session_id: str):
    """
    Get conversation history for a session
    
    - Returns all messages in the session
    - Useful for debugging or UI display
    """
    if not redis_client:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis not connected"
        )
    
    try:
        history = await get_session_history(session_id)
        return {
            "session_id": session_id,
            "history": history,
            "count": len(history)
        }
        
    except Exception as e:
        print(f"❌ Get history error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get history: {str(e)}"
        )
