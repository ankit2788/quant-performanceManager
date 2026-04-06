# performanceManager/ai/client.py

import os
from google import genai
from google.genai import types


class GeminiClient:
    def __init__(
        self,
        api_key: str = None,
        model: str = "gemini-1.5-flash",
        temperature: float = 0.2,
        max_output_tokens: int = 2048,
    ):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Gemini API key not provided")

        self.client = genai.Client(api_key=self.api_key)
        self.model = model
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=self.temperature,
                max_output_tokens=self.max_output_tokens,
                top_p=0.9,
            ),
        )

        return response.text

