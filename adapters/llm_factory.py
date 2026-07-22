import os
from langchain_google_genai import ChatGoogleGenerativeAI

class LLMFactory:
    @staticmethod
    def create_llm(provider: str, model_name: str, temperature: float = 0.0, api_key_env_var: str = "GEMINI_API_KEY"):
        api_key = os.getenv(api_key_env_var)
        if not api_key:
            raise ValueError(f"Environment variable '{api_key_env_var}' is not set!")

        if provider.lower() in ["google", "gemini"]:
            return ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                temperature=temperature
            )
        else:
            raise NotImplementedError(f"Provider '{provider}' is not supported yet in LLMFactory.")