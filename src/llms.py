import os
from openai import OpenAI

class RealLLM:
    """A connector for real LLM APIs (OpenAI or LM Studio)."""

    def __init__(self, base_url: str = None, api_key: str = None, model: str = None) -> None:
        # 1. Load configuration from environment variables
        env_base_url = os.getenv("LLM_BASE_URL")
        env_api_key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        env_model = os.getenv("LLM_MODEL")

        # 2. Assign values with proper fallbacks
        self.base_url = base_url or env_base_url or "https://api.openai.com/v1"
        self.api_key = api_key or env_api_key or "lm-studio"
        self.model = model or env_model or "gpt-4o-mini"
        
        self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)

    def __call__(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a precise Knowledge Assistant. Users will provide you with a context from documents. Answer their questions ONLY based on that context."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error calling LLM: {str(e)}\nMake sure your LLM configuration in .env is correct."
