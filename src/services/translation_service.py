import json
from typing import List
from src.services.llm_base import LLMBase
from src.models.topic_models import BilingualTranslation


class TranslationService(LLMBase):
    def __init__(self):
        super().__init__()
        self._setup_prompts()
    
    def _setup_prompts(self):
        self.add_prompt_template(
            name="high_quality_translation",
            content="""将中文研究主题翻译成高质量的英文。
要求：
1. 保持学术术语的准确性
2. 使用自然流畅的英文表达
3. 保留原文的专业性和学术性
4. 考虑学术领域的惯用表达""",
            usage="Translate Chinese research topics to English with high quality"
        )
    
    def translate_topic(self, chinese_text: str) -> BilingualTranslation:
        prompt = f"""请将以下中文研究主题翻译成高质量的英文：

中文：{chinese_text}

要求：
1. 保持学术术语的准确性
2. 使用自然流畅的英文表达
3. 保留原文的专业性和学术性
4. 考虑学术领域的惯用表达

请以JSON格式返回：{{"translation": "翻译结果", "quality_score": 0.95}}
quality_score是0-1之间的浮点数，表示翻译质量的自我评估。"""

        system_message = "你是一个专业的学术翻译专家，精通中英文学术写作和术语翻译。"
        
        response = self.call_llm(prompt, system_message, temperature=0.3)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            translation = parsed.get("translation", "")
            quality_score = float(parsed.get("quality_score", 0.0))
        except (json.JSONDecodeError, ValueError):
            translation = response.strip()
            quality_score = None
        
        return BilingualTranslation(
            original_text=chinese_text,
            translated_text=translation,
            quality_score=quality_score
        )
    
    def translate_batch(self, texts: List[str]) -> List[BilingualTranslation]:
        translations = []
        for text in texts:
            translation = self.translate_topic(text)
            translations.append(translation)
        return translations
    
    def generate_alternative_translations(self, chinese_text: str, num_alternatives: int = 3) -> List[BilingualTranslation]:
        prompt = f"""请为以下中文研究主题提供{num_alternatives}种不同的高质量英文翻译：

中文：{chinese_text}

要求：
1. 每个翻译都应该准确传达原意
2. 使用不同的词汇和表达方式
3. 保持学术性和专业性
4. 按翻译质量从高到低排序

请以JSON格式返回：
{{
  "translations": [
    {{"translation": "翻译1", "quality_score": 0.95}},
    {{"translation": "翻译2", "quality_score": 0.90}},
    {{"translation": "翻译3", "quality_score": 0.85}}
  ]
}}"""

        system_message = "你是一个专业的学术翻译专家，能够提供多种高质量的翻译方案。"
        
        response = self.call_llm(prompt, system_message, temperature=0.5)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            translations_data = parsed.get("translations", [])
            
            translations = []
            for trans_data in translations_data:
                translation = BilingualTranslation(
                    original_text=chinese_text,
                    translated_text=trans_data.get("translation", ""),
                    quality_score=float(trans_data.get("quality_score", 0.0))
                )
                translations.append(translation)
        except (json.JSONDecodeError, ValueError):
            translation = self.translate_topic(chinese_text)
            translations = [translation]
        
        return translations
