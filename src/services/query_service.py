import json
from typing import List
from src.services.llm_base import LLMBase
from src.models.topic_models import QueryVariant, KeywordExtraction


class QueryGenerationService(LLMBase):
    def __init__(self):
        super().__init__()
        self._setup_prompts()
    
    def _setup_prompts(self):
        self.add_prompt_template(
            name="query_generation",
            content="""基于研究主题和关键词生成多样化的搜索查询。
要求：
1. 生成同义词变体
2. 生成扩展查询（添加相关术语）
3. 生成相关领域的查询
4. 同时生成中文和英文查询""",
            usage="Generate diversified search queries with synonyms and related terms"
        )
    
    def generate_queries(
        self, 
        topic: str, 
        keywords: KeywordExtraction,
        num_variants: int = 10
    ) -> List[QueryVariant]:
        chinese_kw = "、".join(keywords.chinese_keywords)
        english_kw = ", ".join(keywords.english_keywords)
        
        prompt = f"""基于以下研究主题和关键词，生成{num_variants}个多样化的搜索查询：

研究主题：{topic}
中文关键词：{chinese_kw}
英文关键词：{english_kw}

要求：
1. 生成同义词变体（使用不同的表达方式）
2. 生成扩展查询（添加相关术语或限定词）
3. 生成相关领域的查询
4. 同时包含中文和英文查询
5. 查询应该适合在学术搜索引擎（如Google Scholar、百度学术）中使用

请以JSON格式返回：
{{
  "queries": [
    {{"query": "查询文本", "language": "zh", "type": "synonym"}},
    {{"query": "query text", "language": "en", "type": "expansion"}},
    ...
  ]
}}

type可以是：synonym（同义词）、expansion（扩展）、related（相关领域）"""

        system_message = "你是一个专业的学术检索专家，擅长构建有效的学术搜索查询。"
        
        response = self.call_llm(prompt, system_message, temperature=0.7)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            queries_data = parsed.get("queries", [])
            
            query_variants = []
            for query_data in queries_data[:num_variants]:
                variant = QueryVariant(
                    query_text=query_data.get("query", ""),
                    language=query_data.get("language", "zh"),
                    variant_type=query_data.get("type", "synonym")
                )
                query_variants.append(variant)
        except json.JSONDecodeError:
            query_variants = self._fallback_query_generation(topic, keywords)
        
        return query_variants
    
    def _fallback_query_generation(
        self, 
        topic: str, 
        keywords: KeywordExtraction
    ) -> List[QueryVariant]:
        query_variants = []
        
        query_variants.append(QueryVariant(
            query_text=topic,
            language="zh",
            variant_type="original"
        ))
        
        for i, keyword in enumerate(keywords.chinese_keywords[:3]):
            query_variants.append(QueryVariant(
                query_text=f"{keyword} {topic}",
                language="zh",
                variant_type="expansion"
            ))
        
        for i, keyword in enumerate(keywords.english_keywords[:3]):
            query_variants.append(QueryVariant(
                query_text=keyword,
                language="en",
                variant_type="keyword"
            ))
        
        return query_variants
    
    def generate_focused_queries(
        self, 
        keywords: List[str], 
        language: str = "zh"
    ) -> List[QueryVariant]:
        queries = []
        
        for keyword in keywords:
            queries.append(QueryVariant(
                query_text=keyword,
                language=language,
                variant_type="keyword"
            ))
        
        if len(keywords) >= 2:
            combined = " ".join(keywords[:2])
            queries.append(QueryVariant(
                query_text=combined,
                language=language,
                variant_type="combination"
            ))
        
        if len(keywords) >= 3:
            combined = " ".join(keywords[:3])
            queries.append(QueryVariant(
                query_text=combined,
                language=language,
                variant_type="combination"
            ))
        
        return queries
