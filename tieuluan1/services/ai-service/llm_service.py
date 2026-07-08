"""
LLM Service - PHASE 2
Google Gemini integration with error handling and retry logic
"""

import os
import time
from typing import Optional, Dict, Any
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from multiple possible locations
# Priority: 1. ai-service/.env, 2. root/.env, 3. env vars
ai_service_env = Path(__file__).parent / '.env'
root_env = Path(__file__).parent.parent.parent / '.env'

if ai_service_env.exists():
    load_dotenv(ai_service_env)
elif root_env.exists():
    load_dotenv(root_env)
else:
    load_dotenv()  # Try to load from current directory or env vars


class LLMService:
    """
    LLM Service using Google Gemini
    Handles API calls, retries, error handling, and token tracking
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: int = 1024
    ):
        """
        Initialize LLM Service
        
        Args:
            api_key: Gemini API key (defaults to env var GEMINI_API_KEY)
            model_name: Gemini model to use
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        if not self.api_key:
            raise ValueError(
                "Gemini API key not found. "
                "Please set GEMINI_API_KEY environment variable or pass api_key parameter."
            )
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Initialize model
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
            }
        )
        
        # Tracking
        self.total_tokens_used = 0
        self.total_requests = 0
        
        print(f"✅ LLM Service initialized: {self.model_name}")
    
    def generate(
        self,
        prompt: str,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ) -> Dict[str, Any]:
        """
        Generate response from LLM with retry logic
        
        Args:
            prompt: Input prompt
            max_retries: Maximum retry attempts
            retry_delay: Delay between retries (seconds)
            
        Returns:
            Dict with:
                - text: Generated text
                - tokens_used: Approximate tokens used
                - model: Model name
                - success: Boolean
                - error: Error message if failed
        """
        for attempt in range(max_retries):
            try:
                # Generate response
                response = self.model.generate_content(prompt)
                
                # Extract text
                if response.text:
                    generated_text = response.text
                else:
                    # Handle blocked or empty responses
                    if response.prompt_feedback:
                        return {
                            'text': '',
                            'tokens_used': 0,
                            'model': self.model_name,
                            'success': False,
                            'error': f"Content blocked: {response.prompt_feedback}"
                        }
                    else:
                        return {
                            'text': '',
                            'tokens_used': 0,
                            'model': self.model_name,
                            'success': False,
                            'error': "Empty response from API"
                        }
                
                # Estimate tokens (rough approximation)
                tokens_used = self._estimate_tokens(prompt, generated_text)
                
                # Update tracking
                self.total_tokens_used += tokens_used
                self.total_requests += 1
                
                return {
                    'text': generated_text,
                    'tokens_used': tokens_used,
                    'model': self.model_name,
                    'success': True,
                    'error': None
                }
                
            except Exception as e:
                error_msg = str(e)
                
                # Handle 403 errors (API key issues)
                if "403" in error_msg or "denied access" in error_msg.lower():
                    user_friendly_msg = (
                        "API Gemini hiện không khả dụng. "
                        "Vui lòng kiểm tra lại API key hoặc thử lại sau. "
                        "Bạn có thể tiếp tục sử dụng các tính năng khác."
                    )
                    return {
                        'text': '',
                        'tokens_used': 0,
                        'model': self.model_name,
                        'success': False,
                        'error': user_friendly_msg,
                        'error_code': '403'
                    }
                
                # Check if should retry
                if attempt < max_retries - 1:
                    if "429" in error_msg or "quota" in error_msg.lower():
                        # Rate limit - wait longer
                        wait_time = retry_delay * (2 ** attempt)
                        print(f"⚠️  Rate limit hit, retrying in {wait_time}s...")
                        time.sleep(wait_time)
                        continue
                    elif "500" in error_msg or "503" in error_msg:
                        # Server error - retry
                        print(f"⚠️  Server error, retrying (attempt {attempt + 1}/{max_retries})...")
                        time.sleep(retry_delay)
                        continue
                    else:
                        # Other error - fail immediately
                        return {
                            'text': '',
                            'tokens_used': 0,
                            'model': self.model_name,
                            'success': False,
                            'error': error_msg
                        }
                else:
                    # Max retries reached
                    return {
                        'text': '',
                        'tokens_used': 0,
                        'model': self.model_name,
                        'success': False,
                        'error': f"Max retries reached. Last error: {error_msg}"
                    }
        
        # Should never reach here
        return {
            'text': '',
            'tokens_used': 0,
            'model': self.model_name,
            'success': False,
            'error': "Unknown error"
        }
    
    def generate_streaming(self, prompt: str):
        """
        Generate response with streaming (for future use)
        
        Args:
            prompt: Input prompt
            
        Yields:
            Text chunks
        """
        try:
            response = self.model.generate_content(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    
        except Exception as e:
            yield f"Error: {str(e)}"
    
    def _estimate_tokens(self, prompt: str, response: str) -> int:
        """
        Estimate token usage (rough approximation)
        Gemini uses similar tokenization to other models: ~4 chars per token
        
        Args:
            prompt: Input prompt
            response: Generated response
            
        Returns:
            Estimated token count
        """
        total_chars = len(prompt) + len(response)
        estimated_tokens = total_chars // 4
        return estimated_tokens
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get usage statistics
        
        Returns:
            Dict with usage stats
        """
        return {
            'total_requests': self.total_requests,
            'total_tokens_used': self.total_tokens_used,
            'model': self.model_name,
            'estimated_cost_usd': self._estimate_cost()
        }
    
    def _estimate_cost(self) -> float:
        """
        Estimate cost based on token usage
        Gemini 1.5 Flash pricing (as of 2024):
        - Input: $0.075 per 1M tokens
        - Output: $0.30 per 1M tokens
        Using average: $0.1875 per 1M tokens
        
        Returns:
            Estimated cost in USD
        """
        if 'flash' in self.model_name.lower():
            cost_per_1m = 0.1875
        else:  # Pro models
            cost_per_1m = 3.5
        
        return (self.total_tokens_used / 1_000_000) * cost_per_1m
    
    def test_connection(self) -> bool:
        """
        Test if LLM service is working
        
        Returns:
            True if connection successful
        """
        try:
            test_prompt = "Trả lời ngắn gọn: 1+1 bằng mấy?"
            response = self.generate(test_prompt)
            
            if response['success']:
                print(f"✅ LLM connection test successful")
                print(f"   Response: {response['text'][:50]}...")
                return True
            else:
                print(f"❌ LLM connection test failed: {response['error']}")
                return False
                
        except Exception as e:
            print(f"❌ LLM connection test failed: {e}")
            return False


def main():
    """Test LLM service"""
    print("="*70)
    print("🧪 TESTING LLM SERVICE - GEMINI")
    print("="*70)
    
    try:
        # Initialize service
        llm = LLMService()
        
        # Test connection
        print("\n1. Testing connection...")
        llm.test_connection()
        
        # Test Vietnamese generation
        print("\n2. Testing Vietnamese response...")
        test_prompt = """Bạn là trợ lý tư vấn mua sắm. Khách hàng hỏi: "Tôi muốn mua laptop giá rẻ"

Trả lời ngắn gọn, lịch sự:"""
        
        response = llm.generate(test_prompt)
        
        if response['success']:
            print(f"\n✅ Response generated successfully")
            print(f"📝 Text: {response['text']}")
            print(f"📊 Tokens used: ~{response['tokens_used']}")
        else:
            print(f"\n❌ Failed: {response['error']}")
        
        # Show stats
        print("\n3. Usage statistics:")
        stats = llm.get_stats()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n" + "="*70)
        print("✅ LLM SERVICE TEST COMPLETED")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
