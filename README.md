# 🛒 DKStore - E-Commerce với AI Recommendation

Hệ thống thương mại điện tử microservices tích hợp AI/ML recommendation engine (LSTM + RAG + Knowledge Graph).

## ⚡ Highlights

- **Microservices**: 7 services độc lập (User, Product, Cart, Order, Payment, Shipping, AI)
- **AI Recommendation**: LSTM model (Top-5: 65.58%) + RAG pipeline + Neo4j Knowledge Graph
- **AI Chatbot**: Conversational interface với NLP query parsing
- **Full-stack**: Customer UI + Staff Dashboard
- **Production-ready**: Docker deployment, Nginx reverse proxy

## 🏗️ Architecture

```
Nginx → Gateway Service (Django)
         ├── User Service (Django + MySQL)
         ├── Product Service (Django + PostgreSQL) - 250 products, 10 categories
         ├── Cart/Order/Payment/Shipping Services
         └── AI Service (FastAPI)
              ├── LSTM Model (TensorFlow Lite - 169KB)
              ├── ChromaDB (Vector search)
              ├── Neo4j (Knowledge graph)
              ├── Gemini API (LLM)
              └── Redis (Cache)
```

## 🤖 AI/ML Features

**LSTM Recommender**
- Trained: 80k+ interactions
- Architecture: Embedding(64) → LSTM(128→64) → Dense(250)
- Results: Top-1: 21% | Top-3: 46% | **Top-5: 66%** | Top-10: 83%

**RAG Pipeline**
- Semantic search (ChromaDB + Sentence Transformers)
- Graph-based recommendations (Neo4j)
- LLM response generation (Gemini)
- Hybrid ranking: 60% semantic + 20% graph + 20% LSTM

**Chatbot**
- Query parsing: category, price range, intent detection
- Multi-source product retrieval
- Natural language responses

## 🚀 Quick Start

**1. Setup**
```bash
cp tieuluan1/.env.example tieuluan1/.env  # Add API keys
cd tieuluan1
docker-compose up -d
```

**2. AI Service** (run locally for dev)
```bash
cd tieuluan1/services/ai-service
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8017
```

**3. Access**
- Customer UI: http://localhost/customer-ui/
- Staff UI: http://localhost/staff-ui/
- Neo4j: http://localhost:7474/ (neo4j/dkstore123)

## 🔧 Tech Stack

**Backend**: Django 5.2, FastAPI, JWT Auth  
**AI/ML**: TensorFlow Lite, ChromaDB, Neo4j, Gemini API  
**Database**: PostgreSQL, MySQL, Redis  
**Deploy**: Docker, Nginx  

## 📊 Data

- **Products**: 250 items (Electronics, Books, Fashion, etc.)
- **Training**: 80k user-product interactions
- **Users**: 900+ customers

## 🎓 Project Info

Đồ án môn Kiểm Thử và Triển Khai Phần Mềm (KTTKPM)  
Khoa Công Nghệ Thông Tin - ĐHQG TP.HCM
