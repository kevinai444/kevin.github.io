import json
from typing import List
from src.services.llm_base import LLMBase
from src.models.topic_models import ConceptExtraction, ResearchDirection


class ConceptExtractionService(LLMBase):
    def __init__(self):
        super().__init__()
        self._setup_prompts()
    
    def _setup_prompts(self):
        self.add_prompt_template(
            name="concept_extraction",
            content="""从研究主题中提取核心概念、子概念和技术术语。
要求：
1. 识别主要研究概念
2. 识别相关的子概念
3. 提取技术术语
4. 理解概念之间的层次关系""",
            usage="Extract concepts and technical terms from research topics"
        )
        
        self.add_prompt_template(
            name="research_direction_analysis",
            content="""分析研究主题的研究方向和重点领域。
要求：
1. 识别主要研究方向
2. 确定具体的研究重点
3. 建议可能的研究方法
4. 理解研究的学术价值""",
            usage="Analyze research directions and focus areas"
        )
    
    def extract_concepts(self, topic: str) -> ConceptExtraction:
        prompt = f"""请分析以下研究主题，提取核心概念、子概念和技术术语：

研究主题：{topic}

要求：
1. 主要概念（main_concept）：最核心的研究概念，用一句话概括
2. 子概念（sub_concepts）：相关的次要概念或研究要素，3-5个
3. 技术术语（technical_terms）：涉及的专业技术术语，3-5个

请以JSON格式返回：
{{
  "main_concept": "核心概念描述",
  "sub_concepts": ["子概念1", "子概念2", "子概念3"],
  "technical_terms": ["术语1", "术语2", "术语3"]
}}"""

        system_message = "你是一个专业的学术研究分析专家，擅长分析研究主题的核心概念和技术要素。"
        
        response = self.call_llm(prompt, system_message, temperature=0.3)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            
            return ConceptExtraction(
                main_concept=parsed.get("main_concept", ""),
                sub_concepts=parsed.get("sub_concepts", []),
                technical_terms=parsed.get("technical_terms", [])
            )
        except json.JSONDecodeError:
            return ConceptExtraction(
                main_concept=topic,
                sub_concepts=[],
                technical_terms=[]
            )
    
    def analyze_research_directions(self, topic: str, concepts: ConceptExtraction) -> List[ResearchDirection]:
        sub_concepts_str = "、".join(concepts.sub_concepts)
        technical_terms_str = "、".join(concepts.technical_terms)
        
        prompt = f"""基于以下研究主题和概念分析，识别可能的研究方向：

研究主题：{topic}
核心概念：{concepts.main_concept}
子概念：{sub_concepts_str}
技术术语：{technical_terms_str}

请识别2-4个具体的研究方向，对于每个方向：
1. 描述研究方向（direction）
2. 列出具体的研究重点领域（focus_areas），2-4个
3. 建议可能的研究方法（methodology）

请以JSON格式返回：
{{
  "directions": [
    {{
      "direction": "研究方向描述",
      "focus_areas": ["重点1", "重点2", "重点3"],
      "methodology": "建议的研究方法"
    }},
    ...
  ]
}}"""

        system_message = "你是一个经验丰富的学术导师，擅长分析研究方向和规划研究路径。"
        
        response = self.call_llm(prompt, system_message, temperature=0.5)
        
        try:
            response_clean = response.strip()
            if response_clean.startswith("```json"):
                response_clean = response_clean[7:]
            if response_clean.endswith("```"):
                response_clean = response_clean[:-3]
            response_clean = response_clean.strip()
            
            parsed = json.loads(response_clean)
            directions_data = parsed.get("directions", [])
            
            directions = []
            for dir_data in directions_data:
                direction = ResearchDirection(
                    direction=dir_data.get("direction", ""),
                    focus_areas=dir_data.get("focus_areas", []),
                    methodology=dir_data.get("methodology")
                )
                directions.append(direction)
            
            return directions
        except json.JSONDecodeError:
            return [ResearchDirection(
                direction=concepts.main_concept,
                focus_areas=concepts.sub_concepts,
                methodology=None
            )]
