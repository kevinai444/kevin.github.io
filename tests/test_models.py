import unittest
from datetime import datetime
from src.models.topic_models import (
    KeywordExtraction, ConceptExtraction, ResearchDirection,
    BilingualTranslation, QueryVariant, TopicAnalysisResult,
    SessionData, PromptTemplate
)


class TestModels(unittest.TestCase):
    
    def test_keyword_extraction(self):
        keywords = KeywordExtraction(
            chinese_keywords=["深度学习", "医学图像", "分析"],
            english_keywords=["deep learning", "medical imaging", "analysis"]
        )
        
        self.assertEqual(len(keywords.chinese_keywords), 3)
        self.assertEqual(len(keywords.english_keywords), 3)
        self.assertEqual(keywords.chinese_keywords[0], "深度学习")
    
    def test_concept_extraction(self):
        concepts = ConceptExtraction(
            main_concept="深度学习应用",
            sub_concepts=["图像识别", "特征提取"],
            technical_terms=["卷积神经网络", "迁移学习"]
        )
        
        self.assertEqual(concepts.main_concept, "深度学习应用")
        self.assertEqual(len(concepts.sub_concepts), 2)
        self.assertEqual(len(concepts.technical_terms), 2)
    
    def test_research_direction(self):
        direction = ResearchDirection(
            direction="医学图像分析",
            focus_areas=["病灶检测", "图像分割"],
            methodology="深度学习方法"
        )
        
        self.assertEqual(direction.direction, "医学图像分析")
        self.assertEqual(len(direction.focus_areas), 2)
        self.assertIsNotNone(direction.methodology)
    
    def test_bilingual_translation(self):
        translation = BilingualTranslation(
            original_text="深度学习",
            translated_text="deep learning",
            quality_score=0.95
        )
        
        self.assertEqual(translation.original_text, "深度学习")
        self.assertEqual(translation.translated_text, "deep learning")
        self.assertEqual(translation.quality_score, 0.95)
    
    def test_query_variant(self):
        query = QueryVariant(
            query_text="deep learning medical imaging",
            language="en",
            variant_type="expansion"
        )
        
        self.assertEqual(query.language, "en")
        self.assertEqual(query.variant_type, "expansion")
    
    def test_prompt_template(self):
        template = PromptTemplate(
            template_name="keyword_extraction",
            template_content="Extract keywords from...",
            usage="Extract keywords"
        )
        
        self.assertEqual(template.template_name, "keyword_extraction")
        self.assertIsNotNone(template.template_content)
    
    def test_topic_analysis_result(self):
        keywords = KeywordExtraction(
            chinese_keywords=["关键词"],
            english_keywords=["keyword"]
        )
        
        concepts = ConceptExtraction(
            main_concept="主概念",
            sub_concepts=["子概念"],
            technical_terms=["术语"]
        )
        
        result = TopicAnalysisResult(
            session_id="test-session",
            original_topic="测试主题",
            keywords=keywords,
            concepts=concepts,
            research_directions=[],
            translations=[],
            query_variants=[],
            prompt_templates=[]
        )
        
        self.assertEqual(result.session_id, "test-session")
        self.assertEqual(result.original_topic, "测试主题")
        self.assertIsInstance(result.timestamp, datetime)
    
    def test_session_data(self):
        session = SessionData(
            session_id="test-session",
            status="pending"
        )
        
        self.assertEqual(session.session_id, "test-session")
        self.assertEqual(session.status, "pending")
        self.assertIsInstance(session.created_at, datetime)
        
        data_dict = session.to_dict()
        self.assertIsInstance(data_dict, dict)
        self.assertEqual(data_dict["session_id"], "test-session")
        
        restored = SessionData.from_dict(data_dict)
        self.assertEqual(restored.session_id, "test-session")


if __name__ == "__main__":
    unittest.main()
