from datetime import datetime
from typing import Optional
from src.services.keyword_service import KeywordExtractionService
from src.services.translation_service import TranslationService
from src.services.query_service import QueryGenerationService
from src.services.concept_service import ConceptExtractionService
from src.models.topic_models import TopicAnalysisResult
from src.storage.session_store import SessionStore


class TopicUnderstandingService:
    def __init__(self):
        self.keyword_service = KeywordExtractionService()
        self.translation_service = TranslationService()
        self.query_service = QueryGenerationService()
        self.concept_service = ConceptExtractionService()
        self.session_store = SessionStore()
    
    def analyze_topic(self, topic: str, session_id: str) -> TopicAnalysisResult:
        print(f"[TopicUnderstandingService] Starting analysis for topic: {topic}")
        
        print("[TopicUnderstandingService] Step 1: Extracting keywords...")
        keywords = self.keyword_service.extract_keywords(topic)
        
        print("[TopicUnderstandingService] Step 2: Extracting concepts...")
        concepts = self.concept_service.extract_concepts(topic)
        
        print("[TopicUnderstandingService] Step 3: Analyzing research directions...")
        research_directions = self.concept_service.analyze_research_directions(topic, concepts)
        
        print("[TopicUnderstandingService] Step 4: Generating translations...")
        main_translation = self.translation_service.translate_topic(topic)
        alternative_translations = self.translation_service.generate_alternative_translations(topic, num_alternatives=2)
        translations = [main_translation] + alternative_translations
        
        print("[TopicUnderstandingService] Step 5: Generating query variants...")
        query_variants = self.query_service.generate_queries(topic, keywords, num_variants=10)
        
        prompt_templates = []
        prompt_templates.extend(self.keyword_service.get_prompt_templates())
        prompt_templates.extend(self.translation_service.get_prompt_templates())
        prompt_templates.extend(self.query_service.get_prompt_templates())
        prompt_templates.extend(self.concept_service.get_prompt_templates())
        
        result = TopicAnalysisResult(
            session_id=session_id,
            original_topic=topic,
            timestamp=datetime.utcnow(),
            keywords=keywords,
            concepts=concepts,
            research_directions=research_directions,
            translations=translations,
            query_variants=query_variants,
            prompt_templates=prompt_templates,
            metadata={
                "num_keywords": len(keywords.chinese_keywords),
                "num_translations": len(translations),
                "num_query_variants": len(query_variants),
                "num_research_directions": len(research_directions)
            }
        )
        
        print("[TopicUnderstandingService] Step 6: Storing results in session...")
        self.session_store.save_analysis_result(session_id, result)
        
        print(f"[TopicUnderstandingService] Analysis completed for session: {session_id}")
        return result
    
    def get_analysis_result(self, session_id: str) -> Optional[TopicAnalysisResult]:
        session_data = self.session_store.get_session_data(session_id)
        if session_data and session_data.analysis_result:
            return session_data.analysis_result
        return None
    
    def list_sessions(self):
        return self.session_store.list_sessions()
