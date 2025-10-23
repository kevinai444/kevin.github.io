from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class KeywordExtraction(BaseModel):
    chinese_keywords: List[str] = Field(description="3-5 core Chinese keywords")
    english_keywords: List[str] = Field(description="3-5 core English keywords")
    
    
class ConceptExtraction(BaseModel):
    main_concept: str = Field(description="Main research concept")
    sub_concepts: List[str] = Field(description="Sub-concepts or related concepts")
    technical_terms: List[str] = Field(description="Technical terms identified")
    

class ResearchDirection(BaseModel):
    direction: str = Field(description="Research direction description")
    focus_areas: List[str] = Field(description="Specific focus areas")
    methodology: Optional[str] = Field(None, description="Suggested methodology")


class BilingualTranslation(BaseModel):
    original_text: str = Field(description="Original Chinese text")
    translated_text: str = Field(description="English translation")
    quality_score: Optional[float] = Field(None, description="Translation quality score")


class QueryVariant(BaseModel):
    query_text: str = Field(description="Search query variant")
    language: str = Field(description="Language of the query (zh/en)")
    variant_type: str = Field(description="Type of variant (synonym/expansion/related)")
    

class PromptTemplate(BaseModel):
    template_name: str = Field(description="Name of the prompt template")
    template_content: str = Field(description="Content of the prompt")
    usage: str = Field(description="Description of template usage")


class TopicAnalysisResult(BaseModel):
    session_id: str = Field(description="Unique session identifier")
    original_topic: str = Field(description="Original Chinese research topic")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    keywords: KeywordExtraction = Field(description="Extracted keywords")
    concepts: ConceptExtraction = Field(description="Extracted concepts")
    research_directions: List[ResearchDirection] = Field(description="Research directions")
    translations: List[BilingualTranslation] = Field(description="Bilingual translations")
    query_variants: List[QueryVariant] = Field(description="Search query variants")
    prompt_templates: List[PromptTemplate] = Field(description="Prompt templates used")
    
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123",
                "original_topic": "深度学习在医学图像分析中的应用",
                "keywords": {
                    "chinese_keywords": ["深度学习", "医学图像", "图像分析"],
                    "english_keywords": ["deep learning", "medical imaging", "image analysis"]
                }
            }
        }


class SessionData(BaseModel):
    session_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    analysis_result: Optional[TopicAnalysisResult] = None
    status: str = Field(default="pending", description="Processing status")
    
    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump(mode='json')
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionData":
        return cls(**data)
