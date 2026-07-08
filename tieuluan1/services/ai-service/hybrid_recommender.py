"""
Hybrid Recommender: Combining RNN + Knowledge Graph
"""

from neo4j import GraphDatabase
import tensorflow as tf
import numpy as np
import json
from typing import List, Tuple, Dict

class HybridRecommender:
    """
    Hybrid recommendation system combining:
    1. RNN model (sequential patterns)
    2. Knowledge Graph (item similarity & collaborative filtering)
    """
    
    def __init__(self, 
                 neo4j_uri: str,
                 neo4j_user: str, 
                 neo4j_password: str,
                 model_path: str,  # Now expects .tflite file!
                 product_mappings_path: str = None):
        """
        Initialize hybrid recommender with TFLite model
        
        Args:
            neo4j_uri: Neo4j bolt URI
            neo4j_user: Neo4j username
            neo4j_password: Neo4j password
            model_path: Path to TFLite model (.tflite file)
            product_mappings_path: Path to product_to_idx.json
        """
        # Connect to Neo4j
        self.driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        print("✅ Connected to Neo4j")
        
        # Load TFLite model
        try:
            import tensorflow as tf
            self.interpreter = tf.lite.Interpreter(model_path=model_path)
            self.interpreter.allocate_tensors()
            
            # Get input/output details
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            
            print(f"✅ Loaded TFLite model from {model_path}")
            print(f"   Input shape: {self.input_details[0]['shape']}")
            print(f"   Output shape: {self.output_details[0]['shape']}")
        except Exception as e:
            print(f"⚠️  Failed to load TFLite model: {e}")
            self.interpreter = None
        
        # Load product mappings if provided
        self.product_to_idx = None
        self.idx_to_product = None
        if product_mappings_path:
            with open(product_mappings_path, 'r') as f:
                mappings = json.load(f)
                self.product_to_idx = mappings.get('product_to_idx', {})
                self.idx_to_product = {int(v): k for k, v in self.product_to_idx.items()}
            print(f"✅ Loaded product mappings ({len(self.product_to_idx)} products)")
    
    def get_rnn_recommendations(self, 
                                user_sequence: List[int], 
                                top_k: int = 20) -> List[Tuple[int, float]]:
        """
        Get top-k recommendations from TFLite model
        
        Args:
            user_sequence: List of product IDs (e.g., [3, 7, 12])
            top_k: Number of recommendations to return
            
        Returns:
            List of (product_id, score) tuples
        """
        if self.interpreter is None:
            print("⚠️  TFLite model not loaded!")
            return []
        
        # Prepare input (TFLite expects float32 for Embedding layer)
        sequence = np.array([user_sequence], dtype=np.float32)  # Shape: (1, seq_len)
        
        # Run TFLite inference
        self.interpreter.set_tensor(self.input_details[0]['index'], sequence)
        self.interpreter.invoke()
        predictions = self.interpreter.get_tensor(self.output_details[0]['index'])[0]
        
        # Get top-k indices and scores
        top_indices = np.argsort(predictions)[-top_k:][::-1]
        top_scores = predictions[top_indices]
        
        # Convert to product IDs if mapping exists
        recommendations = []
        for idx, score in zip(top_indices, top_scores):
            if self.idx_to_product:
                product_id = self.idx_to_product.get(int(idx), idx)
            else:
                product_id = int(idx)
            recommendations.append((product_id, float(score)))
        
        return recommendations
    
    def get_graph_recommendations(self, 
                                  user_id: str, 
                                  user_sequence: List[int] = None,
                                  top_k: int = 20,
                                  strategy: str = "similar") -> List[Tuple[int, float]]:
        """
        Get recommendations from Knowledge Graph
        
        Args:
            user_id: User ID
            user_sequence: Optional list of product IDs to find similar items
            top_k: Number of recommendations
            strategy: "similar" | "collaborative" | "hybrid_graph"
            
        Returns:
            List of (product_id, score) tuples
        """
        with self.driver.session() as session:
            if strategy == "similar" and user_sequence:
                # Find products similar to user's recent purchases
                result = session.run("""
                    MATCH (p:Product)-[s:SIMILAR]-(rec:Product)
                    WHERE p.id IN $product_ids
                      AND NOT exists((:User {id: $user_id})-[:BUY]->(rec))
                    RETURN DISTINCT rec.id as product_id, 
                           avg(s.score) as score
                    ORDER BY score DESC
                    LIMIT $top_k
                """, product_ids=[str(p) for p in user_sequence], 
                     user_id=str(user_id), 
                     top_k=top_k)
            
            elif strategy == "collaborative":
                # Collaborative filtering: Users who bought X also bought Y
                result = session.run("""
                    MATCH (u:User {id: $user_id})-[:BUY]->(p:Product)
                    WITH collect(p.id) as user_products
                    MATCH (p2:Product)<-[:BUY]-(other:User)-[:BUY]->(rec:Product)
                    WHERE p2.id IN user_products
                      AND NOT rec.id IN user_products
                    RETURN rec.id as product_id, 
                           count(DISTINCT other) as score
                    ORDER BY score DESC
                    LIMIT $top_k
                """, user_id=str(user_id), top_k=top_k)
            
            else:  # hybrid_graph
                # Combine similar + collaborative
                result = session.run("""
                    MATCH (u:User {id: $user_id})-[:BUY]->(p:Product)
                    WITH u, collect(p.id) as user_products
                    
                    // Similar products
                    MATCH (p2:Product)-[s:SIMILAR]-(rec:Product)
                    WHERE p2.id IN user_products
                      AND NOT rec.id IN user_products
                    WITH u, user_products, rec, avg(s.score) as similar_score
                    
                    // Collaborative signal
                    OPTIONAL MATCH (p3:Product)<-[:BUY]-(other:User)-[:BUY]->(rec)
                    WHERE p3.id IN user_products
                    WITH rec, similar_score, count(DISTINCT other) as collab_score
                    
                    RETURN rec.id as product_id,
                           (similar_score * 0.6 + collab_score * 0.4) as score
                    ORDER BY score DESC
                    LIMIT $top_k
                """, user_id=str(user_id), top_k=top_k)
            
            recommendations = []
            for record in result:
                try:
                    product_id = int(record["product_id"])
                except:
                    product_id = record["product_id"]
                score = float(record["score"])
                recommendations.append((product_id, score))
            
            return recommendations
    
    def hybrid_recommend(self, 
                        user_id: str,
                        user_sequence: List[int],
                        top_k: int = 10,
                        rnn_weight: float = 0.7,
                        graph_weight: float = 0.3,
                        graph_strategy: str = "similar") -> List[Dict]:
        """
        Hybrid recommendation combining RNN + Graph
        
        Args:
            user_id: User ID
            user_sequence: List of recent product IDs (e.g., last 3 purchases)
            top_k: Number of final recommendations
            rnn_weight: Weight for RNN scores (default: 0.7)
            graph_weight: Weight for graph scores (default: 0.3)
            graph_strategy: "similar" | "collaborative" | "hybrid_graph"
            
        Returns:
            List of dicts with product_id, score, source
        """
        # 1. Get RNN recommendations
        rnn_recs = self.get_rnn_recommendations(user_sequence, top_k=top_k*2)
        rnn_dict = {prod_id: score for prod_id, score in rnn_recs}
        
        # 2. Get Graph recommendations
        graph_recs = self.get_graph_recommendations(
            user_id, 
            user_sequence, 
            top_k=top_k*2,
            strategy=graph_strategy
        )
        graph_dict = {prod_id: score for prod_id, score in graph_recs}
        
        # 3. Normalize scores to [0, 1]
        def normalize(scores_dict):
            if not scores_dict:
                return {}
            max_score = max(scores_dict.values())
            min_score = min(scores_dict.values())
            if max_score == min_score:
                return {k: 1.0 for k in scores_dict}
            return {k: (v - min_score) / (max_score - min_score) 
                    for k, v in scores_dict.items()}
        
        rnn_norm = normalize(rnn_dict)
        graph_norm = normalize(graph_dict)
        
        # 4. Combine scores
        all_products = set(rnn_dict.keys()) | set(graph_dict.keys())
        combined_scores = {}
        
        for prod_id in all_products:
            rnn_score = rnn_norm.get(prod_id, 0)
            graph_score = graph_norm.get(prod_id, 0)
            
            combined_scores[prod_id] = (
                rnn_weight * rnn_score + 
                graph_weight * graph_score
            )
        
        # 5. Sort and format results
        sorted_recs = sorted(combined_scores.items(), 
                            key=lambda x: x[1], 
                            reverse=True)[:top_k]
        
        # Add source information
        results = []
        for prod_id, score in sorted_recs:
            results.append({
                'product_id': prod_id,
                'score': score,
                'rnn_score': rnn_dict.get(prod_id, 0),
                'graph_score': graph_dict.get(prod_id, 0),
                'source': 'rnn+graph' if (prod_id in rnn_dict and prod_id in graph_dict) 
                         else ('rnn' if prod_id in rnn_dict else 'graph')
            })
        
        return results
    
    def explain_recommendation(self, user_id: str, product_id: int) -> Dict:
        """
        Explain why a product is recommended
        
        Args:
            user_id: User ID
            product_id: Product ID to explain
            
        Returns:
            Dict with explanation details
        """
        with self.driver.session() as session:
            # Find paths from user's purchases to this product
            result = session.run("""
                MATCH path = (u:User {id: $user_id})-[:BUY]->(p1:Product)-[:SIMILAR]-(p2:Product {id: $product_id})
                RETURN p1.id as bought_product, 
                       p2.id as recommended_product,
                       length(path) as path_length
                LIMIT 5
            """, user_id=str(user_id), product_id=str(product_id))
            
            paths = [{"bought": r["bought_product"], 
                     "recommended": r["recommended_product"],
                     "distance": r["path_length"]} 
                    for r in result]
            
            explanation = {
                'product_id': product_id,
                'reason': 'similar_to_purchased' if paths else 'collaborative_filtering',
                'paths': paths
            }
            
            return explanation
    
    def close(self):
        """Close connections"""
        self.driver.close()
        print("✅ Connections closed")


def main():
    """Example usage"""
    print("="*70)
    print("🚀 HYBRID RECOMMENDER - RNN + KNOWLEDGE GRAPH")
    print("="*70)
    
    # Configuration
    NEO4J_URI = "bolt://localhost:7687"
    NEO4J_USER = "neo4j"
    NEO4J_PASSWORD = "dkstore123"  # From docker-compose.yml
    MODEL_PATH = "weights/lstm/data80k_best.tflite"  # ✅ LSTM model (Top-5: 65.58%)
    
    # Initialize recommender
    recommender = HybridRecommender(
        neo4j_uri=NEO4J_URI,
        neo4j_user=NEO4J_USER,
        neo4j_password=NEO4J_PASSWORD,
        model_path=MODEL_PATH  # ✅ Updated parameter name
    )
    
    try:
        # Example: Get recommendations for a user
        user_id = "1"
        user_sequence = [3, 7, 12]  # Last 3 products user interacted with
        
        print(f"\n📊 Getting recommendations for User {user_id}")
        print(f"   Recent products: {user_sequence}")
        
        # Get hybrid recommendations
        recommendations = recommender.hybrid_recommend(
            user_id=user_id,
            user_sequence=user_sequence,
            top_k=10,
            rnn_weight=0.7,
            graph_weight=0.3
        )
        
        print(f"\n🎯 Top-10 Hybrid Recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. Product {rec['product_id']:3d} | "
                  f"Score: {rec['score']:.4f} | "
                  f"RNN: {rec['rnn_score']:.4f} | "
                  f"Graph: {rec['graph_score']:.4f} | "
                  f"Source: {rec['source']}")
        
        # Explain first recommendation
        if recommendations:
            top_rec = recommendations[0]
            print(f"\n💡 Why recommend Product {top_rec['product_id']}?")
            explanation = recommender.explain_recommendation(user_id, top_rec['product_id'])
            print(f"   Reason: {explanation['reason']}")
            if explanation['paths']:
                print(f"   Similar to products you bought: {[p['bought'] for p in explanation['paths']]}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        recommender.close()


if __name__ == "__main__":
    main()
