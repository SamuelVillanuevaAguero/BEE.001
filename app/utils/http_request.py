import httpx
from typing import Optional, Dict, Any


class HttpClient:
    """HTTP client utility for making requests."""

    @staticmethod
    async def fetch(
        method: str,
        url: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        json: Optional[Dict] = None,
        data: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            try:
                print(f"fetching {method} {url}")
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers or {},
                    params=params or {},
                    data=data or {},
                    json=json,
                )
                response.raise_for_status()

                try:
                    content = response.json()
                except Exception:
                    content = response.text

                print(f"Response {response.status_code}")
                return {
                    "success": True,
                    "status_code": response.status_code,
                    "data": content,
                    "headers": dict(response.headers),
                }

            except httpx.HTTPStatusError as e:
                print(f"HTTP error {e.response.status_code}: {e}")
                return {
                    "success": False,
                    "status_code": e.response.status_code,
                    "error": str(e),
                    "data": None
                }
            except httpx.RequestError as e:
                print(f"Request error: {str(e)}")
                return {
                    "success": False,
                    "status_code": 0,
                    "error": f"Connection error: {str(e)}",
                    "data": None
                }
            except Exception as e:
                print(f"Unexpected error: {str(e)}")
                return {
                    "success": False,
                    "status_code": 0,
                    "error": f"Unexpected error: {str(e)}",
                    "data": None
                }

    # Shortcuts
    @classmethod
    async def get(cls, url: str, **kwargs):
        return await cls.fetch("GET", url, **kwargs)

    @classmethod
    async def post(cls, url: str, **kwargs):
        return await cls.fetch("POST", url, **kwargs)
