"""
AI Service Proxy - Forwards all requests to local AI service
This runs in Docker but delegates actual processing to host machine
"""
from fastapi import FastAPI, Request, Response
import httpx
import os

app = FastAPI(title="AI Service Proxy")

LOCAL_AI_URL = os.getenv('LOCAL_AI_URL', 'http://host.docker.internal:8017')

@app.get('/api/ai/health')
async def health():
    """Health check - proxy to local"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{LOCAL_AI_URL}/api/ai/health")
            return response.json()
    except Exception as e:
        return {"status": "error", "message": f"Cannot connect to local AI service: {e}"}

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_all(request: Request, path: str):
    """Forward all requests to local AI service"""
    url = f"{LOCAL_AI_URL}/{path}"
    
    # Get request body
    body = await request.body()
    
    # Forward request
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                content=body,
                headers={
                    key: value 
                    for key, value in request.headers.items()
                    if key.lower() not in ['host', 'content-length']
                },
            )
            
            # Return response
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.ConnectError:
            return Response(
                content='{"error": "Local AI service not running on host"}',
                status_code=503,
                media_type="application/json"
            )
        except Exception as e:
            return Response(
                content=f'{{"error": "{str(e)}"}}',
                status_code=500,
                media_type="application/json"
            )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)
