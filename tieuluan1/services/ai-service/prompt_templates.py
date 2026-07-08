"""
Prompt Templates for RAG System - PHASE 2
Formal Vietnamese tone with conversational style
"""

from typing import List, Dict, Optional


class PromptTemplates:
    """
    Prompt templates for different query types
    Style: Formal Vietnamese with conversational structure
    """
    
    @staticmethod
    def recommendation_prompt(
        user_query: str,
        products: List[Dict],
        user_context: Optional[Dict] = None,
        graph_explanation: Optional[str] = None
    ) -> str:
        """
        Generate prompt for product recommendation
        
        Args:
            user_query: User's original query
            products: List of recommended products with metadata
            user_context: Optional user purchase history/preferences
            graph_explanation: Optional explanation from knowledge graph
            
        Returns:
            Formatted prompt for LLM
        """
        # Format products list
        products_text = ""
        for i, product in enumerate(products, 1):
            products_text += f"\n{i}. **{product['name']}**\n"
            products_text += f"   - Danh mục: {product.get('category', 'N/A')}\n"
            products_text += f"   - Giá: {product.get('price', 0):,.0f}đ\n"
            
            # Add product-specific details
            if 'brand' in product and product['brand']:
                products_text += f"   - Thương hiệu: {product['brand']}\n"
            if 'model' in product and product['model']:
                products_text += f"   - Model: {product['model']}\n"
            if 'warranty' in product and product['warranty']:
                products_text += f"   - Bảo hành: {product['warranty']} tháng\n"
            if 'author' in product and product['author']:
                products_text += f"   - Tác giả: {product['author']}\n"
            if 'publisher' in product and product['publisher']:
                products_text += f"   - Nhà xuất bản: {product['publisher']}\n"
            
            # Add recommendation reason
            if 'reason' in product:
                products_text += f"   - Lý do gợi ý: {product['reason']}\n"
        
        # Build context section
        context_text = ""
        if user_context and 'recent_purchases' in user_context:
            recent = user_context['recent_purchases']
            if recent:
                context_text = f"\n**Lịch sử mua hàng gần đây của khách hàng:**\n"
                for item in recent[:3]:
                    context_text += f"- {item}\n"
        
        if graph_explanation:
            context_text += f"\n**Phân tích từ hệ thống:**\n{graph_explanation}\n"
        
        # Build complete prompt
        prompt = f"""Bạn là trợ lý tư vấn mua sắm thông minh của hệ thống e-commerce. Nhiệm vụ của bạn là giúp khách hàng tìm được sản phẩm phù hợp nhất.

**Yêu cầu của khách hàng:**
"{user_query}"
{context_text}
**Danh sách sản phẩm được gợi ý:**
{products_text}

**Hướng dẫn trả lời:**
1. Bắt đầu với lời chào lịch sự và xác nhận yêu cầu của khách hàng
2. Giới thiệu từng sản phẩm một cách ngắn gọn, rõ ràng
3. Giải thích tại sao sản phẩm này phù hợp với yêu cầu
4. Kết thúc bằng câu hỏi mở để khách hàng có thể hỏi thêm

**Yêu cầu về giọng văn:**
- Sử dụng ngôn ngữ trang trọng, lịch sự (dùng "Chúng tôi", "Quý khách")
- Không dùng từ ngữ thân mật như "mình", "bạn"
- Cung cấp thông tin chi tiết, chính xác
- Tránh quảng cáo quá mức

Vui lòng tạo phản hồi cho khách hàng:"""
        
        return prompt
    
    @staticmethod
    def search_prompt(
        user_query: str,
        products: List[Dict],
        filters_applied: Optional[Dict] = None
    ) -> str:
        """
        Generate prompt for product search results
        
        Args:
            user_query: User's search query
            products: List of search results
            filters_applied: Optional filters (price range, category, etc.)
            
        Returns:
            Formatted prompt for LLM
        """
        # Format products
        products_text = ""
        for i, product in enumerate(products, 1):
            products_text += f"\n{i}. **{product['name']}**\n"
            products_text += f"   - Giá: {product.get('price', 0):,.0f}đ\n"
            products_text += f"   - Danh mục: {product.get('category', 'N/A')}\n"
        
        # Format filters
        filters_text = ""
        if filters_applied:
            filters_text = "\n**Bộ lọc đã áp dụng:**\n"
            if 'price_range' in filters_applied:
                pr = filters_applied['price_range']
                filters_text += f"- Khoảng giá: {pr.get('min', 0):,.0f}đ - {pr.get('max', 0):,.0f}đ\n"
            if 'category' in filters_applied:
                filters_text += f"- Danh mục: {filters_applied['category']}\n"
        
        prompt = f"""Bạn là trợ lý tìm kiếm sản phẩm của hệ thống e-commerce.

**Truy vấn tìm kiếm:**
"{user_query}"
{filters_text}
**Kết quả tìm kiếm ({len(products)} sản phẩm):**
{products_text}

**Hướng dẫn trả lời:**
1. Xác nhận truy vấn tìm kiếm
2. Tóm tắt số lượng kết quả và các bộ lọc
3. Liệt kê sản phẩm với thông tin cơ bản
4. Gợi ý cách thu hẹp kết quả nếu có quá nhiều sản phẩm

**Giọng văn:** Trang trọng, ngắn gọn, chính xác.

Vui lòng tạo phản hồi:"""
        
        return prompt
    
    @staticmethod
    def comparison_prompt(
        products: List[Dict],
        comparison_criteria: Optional[List[str]] = None
    ) -> str:
        """
        Generate prompt for product comparison
        
        Args:
            products: List of products to compare (2-3 products)
            comparison_criteria: Optional list of criteria to focus on
            
        Returns:
            Formatted prompt for LLM
        """
        if len(products) < 2:
            return "Cần ít nhất 2 sản phẩm để so sánh."
        
        # Format products for comparison
        products_text = ""
        for i, product in enumerate(products, 1):
            products_text += f"\n**Sản phẩm {i}: {product['name']}**\n"
            products_text += f"- Giá: {product.get('price', 0):,.0f}đ\n"
            products_text += f"- Danh mục: {product.get('category', 'N/A')}\n"
            
            if 'brand' in product:
                products_text += f"- Thương hiệu: {product['brand']}\n"
            if 'warranty' in product:
                products_text += f"- Bảo hành: {product['warranty']} tháng\n"
            if 'model' in product:
                products_text += f"- Model: {product['model']}\n"
        
        criteria_text = ""
        if comparison_criteria:
            criteria_text = f"\n**Tiêu chí so sánh quan trọng:**\n"
            for criterion in comparison_criteria:
                criteria_text += f"- {criterion}\n"
        
        prompt = f"""Bạn là trợ lý so sánh sản phẩm của hệ thống e-commerce.

**Các sản phẩm cần so sánh:**
{products_text}
{criteria_text}

**Hướng dẫn trả lời:**
1. Tạo bảng so sánh các thông số chính
2. Phân tích ưu/nhược điểm của từng sản phẩm
3. Đưa ra gợi ý về sản phẩm phù hợp với từng nhu cầu cụ thể
4. Kết luận ngắn gọn

**Giọng văn:** Khách quan, chuyên nghiệp, cung cấp thông tin đầy đủ.

Vui lòng tạo báo cáo so sánh:"""
        
        return prompt
    
    @staticmethod
    def clarification_prompt(
        user_query: str,
        ambiguities: List[str]
    ) -> str:
        """
        Generate prompt when user query is ambiguous
        
        Args:
            user_query: User's original query
            ambiguities: List of ambiguous aspects
            
        Returns:
            Formatted prompt for LLM
        """
        ambiguities_text = "\n".join([f"- {amb}" for amb in ambiguities])
        
        prompt = f"""Bạn là trợ lý tư vấn của hệ thống e-commerce.

**Truy vấn của khách hàng:**
"{user_query}"

**Các điểm cần làm rõ:**
{ambiguities_text}

**Hướng dẫn trả lời:**
1. Lịch sự giải thích rằng cần thêm thông tin để tư vấn chính xác
2. Đặt câu hỏi cụ thể về từng điểm chưa rõ
3. Cung cấp các lựa chọn để khách hàng dễ trả lời

**Giọng văn:** Lịch sự, thân thiện nhưng vẫn trang trọng.

Vui lòng tạo câu hỏi làm rõ:"""
        
        return prompt
    
    @staticmethod
    def error_prompt(error_message: str) -> str:
        """
        Generate prompt for error handling
        
        Args:
            error_message: Error description
            
        Returns:
            User-friendly error message
        """
        prompt = f"""Bạn là trợ lý hỗ trợ khách hàng.

**Lỗi xảy ra:**
{error_message}

**Hướng dẫn:**
Tạo thông báo lỗi thân thiện, lịch sự cho khách hàng mà không đề cập chi tiết kỹ thuật. Đề nghị khách hàng thử lại hoặc liên hệ hỗ trợ.

Vui lòng tạo thông báo:"""
        
        return prompt


# Test examples
if __name__ == "__main__":
    # Example 1: Recommendation
    sample_products = [
        {
            'name': 'Xiaomi Neo 9 Gen5',
            'category': 'Electronics',
            'price': 5344860,
            'brand': 'Xiaomi',
            'model': 'Neo 9',
            'warranty': 24,
            'reason': 'Giá tốt nhất trong phân khúc'
        },
        {
            'name': 'Lenovo Neo 9 Gen3',
            'category': 'Electronics',
            'price': 12050576,
            'brand': 'Lenovo',
            'model': 'Neo 9',
            'warranty': 36,
            'reason': 'Cấu hình mạnh, bảo hành tốt'
        }
    ]
    
    prompt = PromptTemplates.recommendation_prompt(
        user_query="Tôi muốn mua laptop giá rẻ",
        products=sample_products
    )
    
    print("="*70)
    print("EXAMPLE PROMPT - RECOMMENDATION")
    print("="*70)
    print(prompt)
