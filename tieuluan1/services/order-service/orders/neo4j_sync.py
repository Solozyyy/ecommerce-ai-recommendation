"""
Neo4j Sync Helper for Order Service
Syncs purchase data to Neo4j for AI recommendations
"""

from neo4j import GraphDatabase
import os
from datetime import datetime

class Neo4jSync:
    def __init__(self):
        self.uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.getenv('NEO4J_USER', 'neo4j')
        self.password = os.getenv('NEO4J_PASSWORD', 'dkstore123')
        self.driver = None
        
    def connect(self):
        """Connect to Neo4j"""
        if not self.driver:
            try:
                self.driver = GraphDatabase.driver(
                    self.uri,
                    auth=(self.user, self.password)
                )
                # Test connection
                with self.driver.session() as session:
                    session.run("RETURN 1")
                print(f"✅ Connected to Neo4j: {self.uri}")
                return True
            except Exception as e:
                print(f"⚠️  Neo4j connection failed: {e}")
                self.driver = None
                return False
        return True
    
    def close(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
            self.driver = None
    
    def sync_purchase(self, user_id: int, order_id: int, product_ids: list):
        """
        Sync purchase to Neo4j
        
        Creates:
        - Customer node if not exists
        - Product nodes if not exist  
        - PURCHASED relationships with timestamp
        
        Args:
            user_id: Customer ID
            order_id: Order ID
            product_ids: List of product IDs purchased
        """
        if not self.connect():
            print("⚠️  Skip Neo4j sync - connection failed")
            return False
        
        try:
            with self.driver.session() as session:
                timestamp = int(datetime.now().timestamp())
                
                for product_id in product_ids:
                    query = """
                    // Create or merge customer node
                    MERGE (c:Customer {customer_id: $user_id})
                    
                    // Create or merge product node
                    MERGE (p:Product {product_id: $product_id})
                    
                    // Create purchase relationship
                    CREATE (c)-[r:PURCHASED {
                        order_id: $order_id,
                        timestamp: $timestamp
                    }]->(p)
                    
                    RETURN c, p, r
                    """
                    
                    session.run(
                        query,
                        user_id=user_id,
                        product_id=product_id,
                        order_id=order_id,
                        timestamp=timestamp
                    )
                
                print(f"✅ Synced to Neo4j: User {user_id} → {len(product_ids)} products")
                return True
                
        except Exception as e:
            print(f"❌ Neo4j sync error: {e}")
            return False


# Singleton instance
_neo4j_sync = None

def get_neo4j_sync():
    """Get or create Neo4j sync instance"""
    global _neo4j_sync
    if _neo4j_sync is None:
        _neo4j_sync = Neo4jSync()
    return _neo4j_sync
