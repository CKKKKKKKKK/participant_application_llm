import requests
from langchain.llms.base import LLM
from typing import Any, List, Optional

class SiliconFlowLLM(LLM):
    """自定义实现SiliconFlow LLM"""
    model: str
    api_key: str
    temperature: float = 0.1
    max_tokens: int = 12400

    @property
    def _llm_type(self) -> str:
        return "siliconflow"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager = None,
        **kwargs: Any,
    ) -> str:
        """实现调用SiliconFlow API"""
        url = "https://api.siliconflow.cn/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()

        result = response.json()
        return result["choices"][0]["message"]["content"]

class SJTUGLM(LLM):
    model: str
    api_key: str
    temperature: float = 0.1
    max_tokens: int = 124000

    @property
    def _llm_type(self) -> str:
        return "sjtu_glm"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager = None,
        **kwargs: Any,
    ) -> str:
        url = "https://chat.sjtu.plus/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()

        result = response.json()
        return result["choices"][0]["message"]["content"]