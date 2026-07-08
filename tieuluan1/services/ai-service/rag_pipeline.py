"""
RAG Pipeline - PHASE 3
Orchestrates: Vector Search + Knowledge Graph + RNN + LLM
"""

import os
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

# Import components
from neo4j import GraphDatabase
# Lazy imports for protobuf-sensitive packages
# ChromaDB and SentenceTransformer use TensorFlow/protobuf
import chromadb
import sentence_transformers

from llm_service import LLMService
from prompt_templates import PromptTemplates

# Lazy import for hybrid_recommender to avoid protobuf conflict
# Import only when needed (when RNN weights exist)
HybridRecommender = None


class QueryParser:
    """
    Parse user queries to extract:
    - Category (Electronics, Books, Cosmetics, Fashion)
    - Price range (cheap, expensive, specific range)
    - Intent (recommendation, search, comparison)
    """
    
    # Category keywords
    CATEGORY_KEYWORDS = {
        # Original 4 categories
        'Electronics': ['laptop', 'điện thoại', 'máy tính', 'phone', 'computer', 'tablet', 
                       'tai nghe', 'headphone', 'electronics', 'điện tử'],
        'Books': ['sách', 'book', 'truyện', 'tiểu thuyết', 'giáo trình', 'tác giả', 'author'],
        'Cosmetics': ['mỹ phẩm', 'cosmetic', 'kem', 'serum', 'son', 'lipstick', 'makeup',
                     'skincare', 'dưỡng da', 'làm đẹp'],
        'Fashion': ['quần', 'áo', 'thời trang', 'fashion', 'clothing', 'shirt', 'pants',
                   'dress', 'váy', 'đồ', 'trang phục'],
        
        # New 6 categories (250 products total)
        'Home & Kitchen': ['nồi', 'chảo', 'bếp', 'dao', 'kitchen', 'home', 'gia dụng', 
                          'nhà bếp', 'máy xay', 'bình đun'],
        'Sports': ['thể thao', 'sport', 'gym', 'yoga', 'bóng', 'giày chạy', 'running',
                  'football', 'training', 'exercise', 'fitness', 'tập', 'dụng cụ tập'],
        'Toys': ['đồ chơi', 'toy', 'lego', 'game', 'trẻ em', 'kids', 'children',
                'búp bê', 'xe mô hình', 'board game', 'trẻ', 'tuổi'],
        'Food': ['thực phẩm', 'food', 'cà phê', 'trà', 'snack', 'đồ ăn', 'coffee',
                'tea', 'mì', 'nước uống', 'beverage'],
        'Health Care': ['vitamin', 'thuốc', 'sức khỏe', 'health', 'supplement',
                       'dầu gội', 'kem đánh răng', 'khẩu trang', 'shampoo'],
        'Office': ['văn phòng', 'office', 'bút', 'sổ', 'giấy', 'stationery',
                  'ghế', 'bàn', 'bìa kẹp', 'notebook']
    }
    
    # Price keywords
    PRICE_KEYWORDS = {
        'cheap': ['rẻ', 'cheap', 'tiết kiệm', 'giá tốt', 'phải chăng', 'bình dân'],
        'expensive': ['đắt', 'expensive', 'cao cấp', 'sang trọng', 'luxury', 'premium'],
        'under': ['dưới', 'under', 'không quá', 'tối đa'],
        'between': ['từ', 'khoảng', 'between', 'trong khoảng']
    }
    
    def __init__(self):
        # Calculate average price threshold (from KB evaluation: 3.8M VND)
        self.cheap_threshold = 3_800_000  # 70% of average
        self.expensive_threshold = 15_000_000
    
    def parse(self, query: str) -> Dict[str, Any]:
        """
        Parse user query
        
        Args:
            query: User's natural language query
            
        Returns:
            Dict with:
                - category: Detected category or None
                - price_range: {min, max} or None
                - intent: 'recommendation', 'search', 'comparison', 'info'
                - keywords: List of important keywords
        """
        query_lower = query.lower()
        
        # Detect category
        category = self._detect_category(query_lower)
        
        # Detect price range
        price_range = self._detect_price_range(query_lower)
        
        # Detect intent
        intent = self._detect_intent(query_lower)
        
        # Extract keywords
        keywords = self._extract_keywords(query_lower)
        
        return {
            'category': category,
            'price_range': price_range,
            'intent': intent,
            'keywords': keywords,
            'original_query': query
        }
    
    def _detect_category(self, query: str) -> Optional[str]:
        """Detect product category from query"""
        # Count keyword matches for each category
        category_scores = {}
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in query)
            if score > 0:
                category_scores[category] = score
        
        # Return category with highest score
        if category_scores:
            return max(category_scores, key=category_scores.get)
        return None
    
    def _detect_price_range(self, query: str) -> Optional[Dict[str, int]]:
        """Detect price range from query"""
        # Check for "cheap"
        if any(kw in query for kw in self.PRICE_KEYWORDS['cheap']):
            return {'min': 0, 'max': self.cheap_threshold}
        
        # Check for "expensive"
        if any(kw in query for kw in self.PRICE_KEYWORDS['expensive']):
            return {'min': self.expensive_threshold, 'max': 999_999_999}
        
        # Check for specific numbers
        # Pattern: "dưới 5 triệu", "under 5000000", "5tr"
        under_match = re.search(r'(dưới|under|không quá|tối đa)\s+(\d+)\s*(triệu|tr|k|m)?', query)
        if under_match:
            number = int(under_match.group(2))
            unit = under_match.group(3)
            if unit in ['triệu', 'tr', 'm']:
                number *= 1_000_000
            elif unit == 'k':
                number *= 1_000
            return {'min': 0, 'max': number}
        
        # Pattern: "từ X đến Y triệu"
        between_match = re.search(r'(từ|khoảng)\s+(\d+)\s*(đến|-)?\s*(\d+)?\s*(triệu|tr)?', query)
        if between_match:
            min_val = int(between_match.group(2))
            max_val = int(between_match.group(4)) if between_match.group(4) else min_val + 5
            if between_match.group(5):
                min_val *= 1_000_000
                max_val *= 1_000_000
            return {'min': min_val, 'max': max_val}
        
        return None
    
    def _detect_intent(self, query: str) -> str:
        """Detect user intent"""
        # Comparison keywords
        if any(kw in query for kw in ['so sánh', 'compare', 'khác nhau', 'difference']):
            return 'comparison'
        
        # Info/detail keywords
        if any(kw in query for kw in ['thông tin', 'info', 'chi tiết', 'detail', 'là gì', 'what is']):
            return 'info'
        
        # Search keywords
        if any(kw in query for kw in ['tìm', 'search', 'find', 'có', 'bán']):
            return 'search'
        
        # Default: recommendation
        return 'recommendation'
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract important keywords from query"""
        # Remove common words
        stop_words = ['tôi', 'muốn', 'mua', 'cần', 'cho', 'về', 'của', 'và', 'có', 
                     'i', 'want', 'need', 'for', 'the', 'a', 'an']
        
        words = re.findall(r'\w+', query)
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        return keywords[:5]  # Top 5 keywords


class RAGPipeline:
    """
    Main RAG Pipeline Orchestrator
    Combines: Vector DB + Knowledge Graph + RNN + LLM
    """
    
    def __init__(
        self,
        neo4j_uri: str = "bolt://localhost:7687",
        neo4j_user: str = "neo4j",
        neo4j_password: str = "dkstore123",
        chroma_db_path: str = "./data/embeddings/chromadb",
        rnn_weights_path: str = "weights/rnn/data36k_best.weights.h5"
    ):
        """
        Initialize RAG Pipeline
        
        Args:
            neo4j_uri: Neo4j connection URI
            neo4j_user: Neo4j username
            neo4j_password: Neo4j password
            chroma_db_path: Path to ChromaDB data
            rnn_weights_path: Path to RNN model weights
        """
        print("🚀 Initializing RAG Pipeline...")
        
        # 1. Query Parser
        self.parser = QueryParser()
        print("✅ Query Parser initialized")
        
        # 2. Vector DB (ChromaDB) - Lazy load to avoid protobuf conflict
        self.chroma_db_path = chroma_db_path
        self.chroma_client = None
        self.product_collection = None
        self.embedding_model = None
        self._vector_db_initialized = False
        print("⚠️  Vector DB initialization deferred (lazy loading)")
        print("   Will load on first semantic search request")
        
        # 3. Knowledge Graph (Neo4j)
        try:
            self.neo4j_driver = GraphDatabase.driver(
                neo4j_uri,
                auth=(neo4j_user, neo4j_password)
            )
            # Test connection
            with self.neo4j_driver.session() as session:
                session.run("RETURN 1")
            print("✅ Knowledge Graph connected")
        except Exception as e:
            print(f"⚠️  Knowledge Graph failed: {e}")
            self.neo4j_driver = None
        
        # 4. Hybrid Recommender (RNN + Graph) - Lazy load to avoid protobuf conflict
        self.rnn_weights_path = rnn_weights_path
        self.hybrid_recommender = None
        self._rnn_config = {
            'neo4j_uri': neo4j_uri,
            'neo4j_user': neo4j_user,
            'neo4j_password': neo4j_password
        }
        
        # Only load if RNN weights exist
        if os.path.exists(rnn_weights_path):
            print(f"⚠️  RNN weights found but not loaded (lazy loading enabled)")
            print(f"   Will load on first recommendation request")
        else:
            print(f"⚠️  RNN weights not found: {rnn_weights_path}")
        
        # 5. LLM Service
        try:
            self.llm = LLMService()
            print("✅ LLM Service initialized")
        except Exception as e:
            print(f"⚠️  LLM Service failed: {e}")
            self.llm = None
        
        print("🎉 RAG Pipeline ready!")
    
    def process_query(
        self,
        user_query: str,
        user_id: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Process user query through RAG pipeline
        
        Args:
            user_query: User's natural language query
            user_id: Optional user ID for personalization
            top_k: Number of products to recommend
            
        Returns:
            Dict with:
                - response: Natural language response
                - products: List of recommended products
                - sources: Which components were used
                - metadata: Debug info
        """
        print(f"\n{'='*70}")
        print(f"📝 Query: {user_query}")
        print(f"{'='*70}")
        
        # Step 1: Parse query
        parsed = self.parser.parse(user_query)
        print(f"📊 Parsed:")
        print(f"   Category: {parsed['category']}")
        print(f"   Price range: {parsed['price_range']}")
        print(f"   Intent: {parsed['intent']}")
        
        # Step 2: Semantic search (Vector DB)
        semantic_results = self._semantic_search(
            query=user_query,
            category=parsed['category'],
            price_range=parsed['price_range'],
            top_k=top_k * 2
        )
        print(f"🔍 Semantic search: {len(semantic_results)} results")
        
        # Step 3: Graph-based recommendations
        graph_results = self._graph_search(
            category=parsed['category'],
            price_range=parsed['price_range'],
            user_id=user_id,
            top_k=top_k * 2
        )
        print(f"🕸️  Graph search: {len(graph_results)} results")
        
        # Step 4: LSTM predictions (if user_id provided) - data80k model
        lstm_results = []
        if user_id and self.hybrid_recommender:
            lstm_results = self._lstm_recommendations(user_id, top_k * 2)
            print(f"🤖 LSTM predictions: {len(lstm_results)} results")
        
        # Step 5: Merge and rank results
        final_products = self._merge_and_rank(
            semantic_results=semantic_results,
            graph_results=graph_results,
            lstm_results=lstm_results,
            top_k=top_k
        )
        print(f"✅ Final products: {len(final_products)}")
        
        # Step 6: Generate LLM response
        llm_result = self._generate_response(
            user_query=user_query,
            products=final_products,
            parsed_query=parsed
        )
        response_text = llm_result['text']
        error_code = llm_result.get('error_code')
        
        metadata = {
            'parsed_query': parsed,
            'total_candidates': len(semantic_results) + len(graph_results) + len(lstm_results)
        }
        
        # Add error code if present
        if error_code:
            metadata['error_code'] = error_code
        
        return {
            'response': response_text,
            'products': final_products,
            'sources': {
                'semantic': len(semantic_results) > 0,
                'graph': len(graph_results) > 0,
                'lstm': len(lstm_results) > 0,  # data80k LSTM model
                'llm': self.llm is not None and not error_code
            },
            'metadata': metadata
        }
    
    def _semantic_search(
        self,
        query: str,
        category: Optional[str],
        price_range: Optional[Dict],
        top_k: int
    ) -> List[Dict]:
        """Search using vector embeddings"""
        # Check if ChromaDB should be skipped (for compatibility issues)
        skip_chromadb = os.getenv('SKIP_CHROMADB', '0') == '1'
        if skip_chromadb:
            print("⚠️  ChromaDB skipped (SKIP_CHROMADB=1)")
            return []
        
        # Lazy load Vector DB on first use
        if not self._vector_db_initialized:
            try:
                print("🔄 Loading Vector DB (first use)...")
                self.chroma_client = chromadb.PersistentClient(path=self.chroma_db_path)
                self.product_collection = self.chroma_client.get_collection("products")
                
                # Import SentenceTransformer only when needed
                from sentence_transformers import SentenceTransformer
                self.embedding_model = SentenceTransformer(
                    'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
                )
                
                product_count = self.product_collection.count()
                print(f"✅ Vector DB loaded ({product_count} products)")
                self._vector_db_initialized = True
            except Exception as e:
                print(f"❌ Failed to load Vector DB: {e}")
                return []
        
        if not self.product_collection or not self.embedding_model:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])[0]
            
            # Search in ChromaDB
            # Get more results to account for filtering by category
            # (since semantic search may return products from other categories)
            results = self.product_collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=min(top_k * 10, 100),  # Get 10x more for filtering, max 100
                include=['metadatas', 'distances']
            )
            
            # Format results
            products = []
            total_candidates = len(results['metadatas'][0])
            filtered_by_category = 0
            filtered_by_price = 0
            
            for i, metadata in enumerate(results['metadatas'][0]):
                distance = results['distances'][0][i]
                # Convert distance to similarity score (0-1 range, higher is better)
                # Using 1/(1+distance) to keep scores positive and meaningful
                similarity = 1.0 / (1.0 + distance)
                
                product = {
                    'product_id': int(metadata['product_id']),
                    'name': metadata['name'],
                    'category': metadata['category'],
                    'price': float(metadata['price']),
                    'score': similarity,
                    'source': 'semantic'
                }
                
                # Apply filters
                if category and product['category'] != category:
                    filtered_by_category += 1
                    continue
                if price_range:
                    if not (price_range['min'] <= product['price'] <= price_range['max']):
                        filtered_by_price += 1
                        continue
                
                products.append(product)
            
            if filtered_by_category > 0 or filtered_by_price > 0:
                print(f"   Filtered: {filtered_by_category} by category, {filtered_by_price} by price (from {total_candidates} candidates)")
            
            return products[:top_k]
            
        except Exception as e:
            print(f"❌ Semantic search error: {e}")
            return []
    
    def _graph_search(
        self,
        category: Optional[str],
        price_range: Optional[Dict],
        user_id: Optional[str],
        top_k: int
    ) -> List[Dict]:
        """Search using knowledge graph"""
        if not self.neo4j_driver:
            return []
        
        try:
            with self.neo4j_driver.session() as session:
                # Build Cypher query
                query = "MATCH (p:Product) WHERE 1=1"
                params = {}
                
                if category:
                    query += " AND p.category_name = $category"
                    params['category'] = category
                
                if price_range:
                    query += " AND p.price >= $min_price AND p.price <= $max_price"
                    params['min_price'] = price_range['min']
                    params['max_price'] = price_range['max']
                
                query += " RETURN p.product_id as id, p.name as name, p.category_name as category, p.price as price LIMIT $limit"
                params['limit'] = top_k
                
                result = session.run(query, params)
                
                products = []
                for record in result:
                    products.append({
                        'product_id': int(record['id']),
                        'name': record['name'],
                        'category': record['category'],
                        'price': float(record['price']),
                        'score': 0.5,  # Base score for graph results
                        'source': 'graph'
                    })
                
                return products
                
        except Exception as e:
            print(f"❌ Graph search error: {e}")
            return []
    
    def _lstm_recommendations(self, user_id: str, top_k: int) -> List[Dict]:
        """Get LSTM-based recommendations"""
        # Lazy load hybrid recommender only when needed
        if not self.hybrid_recommender and os.path.exists(self.rnn_weights_path):
            try:
                print("🔄 Loading LSTM model (first use)...")
                from hybrid_recommender import HybridRecommender
                self.hybrid_recommender = HybridRecommender(
                    neo4j_uri=self._rnn_config['neo4j_uri'],
                    neo4j_user=self._rnn_config['neo4j_user'],
                    neo4j_password=self._rnn_config['neo4j_password'],
                    model_weights_path=self.rnn_weights_path
                )
                print("✅ LSTM model loaded successfully (data80k_best.tflite)")
            except Exception as e:
                print(f"❌ Failed to load LSTM model: {e}")
                return []
        
        if not self.hybrid_recommender:
            return []
        
        # Get user's recent purchase history from Neo4j
        try:
            user_sequence = self._get_user_purchase_sequence(user_id)
            if user_sequence and len(user_sequence) > 0:
                print(f"📊 User {user_id} purchase history: {len(user_sequence)} items")
                lstm_recs = self.hybrid_recommender.get_rnn_recommendations(user_sequence, top_k)
                return [{'product_id': pid, 'score': score, 'source': 'lstm'} for pid, score in lstm_recs]
        except Exception as e:
            print(f"⚠️  LSTM recommendation error: {e}")
        
        return []
    
    def _get_user_purchase_sequence(self, user_id: str) -> List[int]:
        """Get user's purchase history as product ID sequence"""
        if not self.neo4j_driver:
            return []
        
        try:
            with self.neo4j_driver.session() as session:
                # Query to get user's purchase history ordered by date
                query = """
                MATCH (u:Customer {customer_id: $user_id})-[p:PURCHASED]->(prod:Product)
                RETURN prod.product_id as product_id, p.timestamp as timestamp
                ORDER BY p.timestamp DESC
                LIMIT 20
                """
                result = session.run(query, user_id=int(user_id))
                sequence = [record['product_id'] for record in result if record['product_id']]
                return sequence
        except Exception as e:
            print(f"❌ Error getting user sequence: {e}")
            return []
    
    def _merge_and_rank(
        self,
        semantic_results: List[Dict],
        graph_results: List[Dict],
        lstm_results: List[Dict],
        top_k: int
    ) -> List[Dict]:
        """
        Merge results from all sources and rank
        Weights: Semantic 60% + Graph 20% + LSTM 20%
        (Semantic gets higher weight because it's more accurate for specific queries)
        LSTM model: data80k_best.tflite (Top-5 Accuracy: 65.58%)
        """
        # Combine all results
        all_products = {}
        
        # Add semantic results (weight: 0.6 - highest because most relevant)
        for product in semantic_results:
            pid = product['product_id']
            all_products[pid] = product.copy()
            all_products[pid]['final_score'] = product['score'] * 0.6
            all_products[pid]['sources'] = ['semantic']
        
        # Add graph results (weight: 0.2 - lower because less specific)
        for product in graph_results:
            pid = product['product_id']
            if pid in all_products:
                all_products[pid]['final_score'] += product['score'] * 0.2
                all_products[pid]['sources'].append('graph')
            else:
                all_products[pid] = product.copy()
                all_products[pid]['final_score'] = product['score'] * 0.2
                all_products[pid]['sources'] = ['graph']
        
        # Add LSTM results (weight: 0.2) - data80k model predictions
        for product in lstm_results:
            pid = product['product_id']
            if pid in all_products:
                all_products[pid]['final_score'] += product['score'] * 0.2
                all_products[pid]['sources'].append('lstm')
            else:
                all_products[pid] = product.copy()
                all_products[pid]['final_score'] = product['score'] * 0.2
                all_products[pid]['sources'] = ['lstm']
        
        # Sort by final score
        ranked = sorted(
            all_products.values(),
            key=lambda x: x['final_score'],
            reverse=True
        )
        
        return ranked[:top_k]
    
    def _generate_response(
        self,
        user_query: str,
        products: List[Dict],
        parsed_query: Dict
    ) -> Dict[str, Any]:
        """Generate natural language response using LLM with hardcoded fallbacks"""
        if not products:
            print(f"⚠️  LLM generation skipped: no products")
            return {
                'text': "Xin lỗi, chúng tôi không tìm thấy sản phẩm phù hợp với yêu cầu của bạn.",
                'error_code': None
            }
        
        # Check for common queries and return hardcoded responses (fallback for quota issues)
        query_lower = user_query.lower()
        hardcoded_responses = {
            'xin chào': 'Kính chào Quý khách! Tôi là trợ lý AI của DKStore. Rất vui được hỗ trợ bạn tìm kiếm sản phẩm. Dưới đây là một số gợi ý phù hợp:',
            'laptop': 'Chúng tôi có nhiều lựa chọn laptop chất lượng với giá cả phải chăng. Dưới đây là các sản phẩm được đề xuất cho bạn:',
            'sách': 'DKStore có bộ sưu tập sách đa dạng từ văn học, kỹ năng đến sách thiếu nhi. Đây là những đầu sách được nhiều độc giả yêu thích:',
            'điện thoại': 'Chúng tôi cung cấp các dòng điện thoại từ phổ thông đến cao cấp. Dưới đây là những sản phẩm nổi bật:',
            'giá rẻ': 'Chúng tôi có nhiều sản phẩm với mức giá hợp lý, chất lượng tốt. Đây là những gợi ý phù hợp với ngân sách của bạn:',
        }
        
        # Check if query matches any hardcoded pattern
        for keyword, response in hardcoded_responses.items():
            if keyword in query_lower:
                print(f"📋 Using hardcoded response for keyword: {keyword}")
                return {
                    'text': response,
                    'error_code': None
                }
        
        # Try LLM if available
        if not self.llm:
            print(f"⚠️  LLM not available, using generic response")
            return {
                'text': "Dựa trên yêu cầu của bạn, chúng tôi gợi ý các sản phẩm sau:",
                'error_code': None
            }
        
        try:
            print(f"🤖 Generating LLM response for {len(products)} products...")
            
            # Create prompt
            prompt = PromptTemplates.recommendation_prompt(
                user_query=user_query,
                products=products
            )
            
            # Generate response
            result = self.llm.generate(prompt)
            
            if result['success']:
                print(f"✅ LLM response generated ({len(result['text'])} chars)")
                return {
                    'text': result['text'],
                    'error_code': None
                }
            else:
                print(f"❌ LLM error: {result['error']}")
                error_code = result.get('error_code')
                
                # Return hardcoded response for errors
                if 'quota' in result['error'].lower() or '429' in result['error']:
                    return {
                        'text': "Dựa trên yêu cầu của bạn, chúng tôi gợi ý các sản phẩm chất lượng sau:",
                        'error_code': 'quota_exceeded'
                    }
                elif error_code == '403':
                    return {
                        'text': "Dựa trên tìm kiếm của bạn, đây là những sản phẩm phù hợp nhất:",
                        'error_code': '403'
                    }
                else:
                    return {
                        'text': "Chúng tôi gợi ý các sản phẩm sau cho bạn:",
                        'error_code': error_code
                    }
                
        except Exception as e:
            print(f"❌ LLM generation error: {e}")
            return {
                'text': "Dựa trên yêu cầu của bạn, đây là những sản phẩm được đề xuất:",
                'error_code': None
            }
    
    def close(self):
        """Close all connections"""
        if self.neo4j_driver:
            self.neo4j_driver.close()
        if self.hybrid_recommender:
            self.hybrid_recommender.close()
        print("✅ RAG Pipeline closed")


# Test
if __name__ == "__main__":
    # Initialize pipeline
    rag = RAGPipeline()
    
    # Test queries
    test_queries = [
        "Tôi muốn mua laptop giá rẻ",
        "Gợi ý sách hay",
        "Tìm mỹ phẩm dưới 2 triệu"
    ]
    
    for query in test_queries:
        result = rag.process_query(query)
        print(f"\n{'='*70}")
        print(f"Response:\n{result['response']}")
        print(f"\nProducts: {len(result['products'])}")
        for i, p in enumerate(result['products'][:3], 1):
            print(f"  {i}. {p['name']} - {p['price']:,.0f}đ (score: {p['final_score']:.3f})")
    
    rag.close()
