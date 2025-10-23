from typing import Optional, Dict, Any, List
from openai import OpenAI
from src.config import config
from src.models.topic_models import PromptTemplate


class LLMBase:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or config.OPENAI_API_KEY
        self.model = model or config.OPENAI_MODEL
        self.client = OpenAI(api_key=self.api_key)
        self.prompt_templates: List[PromptTemplate] = []
    
    def call_llm(
        self, 
        prompt: str, 
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    def add_prompt_template(self, name: str, content: str, usage: str):
        template = PromptTemplate(
            template_name=name,
            template_content=content,
            usage=usage
        )
        self.prompt_templates.append(template)
        return template
    
    def get_prompt_templates(self) -> List[PromptTemplate]:
        return self.prompt_templates.copy()
