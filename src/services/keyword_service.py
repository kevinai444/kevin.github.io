import json
from typing import List
from src.services.llm_base import LLMBase
from src.models.topic_models import KeywordExtraction


class KeywordExtractionService(LLMBase):
    def __init__(self):
        super().__init__()
        self._setup_prompts()
    
    def _setup_prompts(self):
        self.add_prompt_template(
            name="keyword_extraction",
            content="""从给定的中文研究主题中提取3-5个核心关键词。
要求：
1. 选择最能代表研究主题的关键概念
2. 避免过于宽泛或过于具体的词
3. 关键词应该是独立的概念，不要重复
4. 按重要性排序

请以JSON格式返回结果：{"keywords": ["关键词1", "关键词2", "关键词3"]}""",
            usage="Extract core keywords from Chinese research topics"
        )
    
    def extract_keywords(self, topic: str) -> KeywordExtraction:
        prompt = f"""研究主题：{topic}

请从这个研究主题中提取3-5个核心中文关键词。

要求：
1. 选择最能代表研究主题的关键概念
2. 避免过于宽泛或过于具体的词
3. 关键词应该是独立的概念，不要重复
4. 按重要性排序

请以JSON格式返回结果：{{"keywords": ["关键词1", "关键词2", "关键词3"]}}"""

        system_message = "你是一个专业的学术研究助手，擅长从研究主题中提取核心关键词。"
        
        response = self.call_llm(prompt, system_message, temperature=0.3)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            chinese_keywords = parsed.get("keywords", [])[:5]
        except json.JSONDecodeError:
            chinese_keywords = [kw.strip() for kw in response.split("\n") if kw.strip()][:5]
        
        english_keywords = self._translate_keywords(chinese_keywords)
        
        return KeywordExtraction(
            chinese_keywords=chinese_keywords,
            english_keywords=english_keywords
        )
    
    def _translate_keywords(self, keywords: List[str]) -> List[str]:
        if not keywords:
            return []
        
        keywords_str = "、".join(keywords)
        prompt = f"""将以下中文关键词翻译成英文，保持学术术语的准确性：

{keywords_str}

请以JSON格式返回：{{"translations": ["keyword1", "keyword2", ...]}}"""

        system_message = "你是一个专业的学术翻译助手，擅长中英文学术术语翻译。"
        
        response = self.call_llm(prompt, system_message, temperature=0.1)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            english_keywords = parsed.get("translations", [])
        except json.JSONDecodeError:
            english_keywords = [kw.strip() for kw in response.split("\n") if kw.strip()]
        
        return english_keywords[:len(keywords)]
