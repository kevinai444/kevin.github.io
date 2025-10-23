import unittest
from datetime import datetime
from src.storage.session_store import SessionStore
from src.models.topic_models import (
    SessionData, TopicAnalysisResult, KeywordExtraction,
    ConceptExtraction, ResearchDirection, BilingualTranslation,
    QueryVariant, PromptTemplate
)


class TestSessionStore(unittest.TestCase):
    def setUp(self):
        self.store = SessionStore(use_redis=False)
        self.store.clear_all_sessions()
    
    def tearDown(self):
        self.store.clear_all_sessions()
    
    def test_save_and_retrieve_session(self):
        session_id = "test-session-001"
        
        keywords = KeywordExtraction(
            chinese_keywords=["测试", "关键词"],
            english_keywords=["test", "keyword"]
        )
        
        concepts = ConceptExtraction(
            main_concept="测试概念",
            sub_concepts=["子概念1", "子概念2"],
            technical_terms=["术语1", "术语2"]
        )
        
        result = TopicAnalysisResult(
            session_id=session_id,
            original_topic="测试主题",
            keywords=keywords,
            concepts=concepts,
            research_directions=[],
            translations=[],
            query_variants=[],
            prompt_templates=[]
        )
        
        saved = self.store.save_analysis_result(session_id, result)
        self.assertTrue(saved)
        
        retrieved = self.store.get_analysis_result(session_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.session_id, session_id)
        self.assertEqual(retrieved.original_topic, "测试主题")
    
    def test_update_session_status(self):
        session_id = "test-session-002"
        
        updated = self.store.update_session_status(session_id, "processing")
        self.assertTrue(updated)
        
        session_data = self.store.get_session_data(session_id)
        self.assertIsNotNone(session_data)
        self.assertEqual(session_data.status, "processing")
    
    def test_delete_session(self):
        session_id = "test-session-003"
        
        self.store.update_session_status(session_id, "completed")
        
        session_data = self.store.get_session_data(session_id)
        self.assertIsNotNone(session_data)
        
        deleted = self.store.delete_session(session_id)
        self.assertTrue(deleted)
        
        session_data = self.store.get_session_data(session_id)
        self.assertIsNone(session_data)
    
    def test_list_sessions(self):
        session_ids = ["session-1", "session-2", "session-3"]
        
        for sid in session_ids:
            self.store.update_session_status(sid, "completed")
        
        retrieved_ids = self.store.list_sessions()
        self.assertEqual(len(retrieved_ids), 3)
        
        for sid in session_ids:
            self.assertIn(sid, retrieved_ids)
    
    def test_clear_all_sessions(self):
        for i in range(5):
            self.store.update_session_status(f"session-{i}", "completed")
        
        sessions = self.store.list_sessions()
        self.assertEqual(len(sessions), 5)
        
        cleared = self.store.clear_all_sessions()
        self.assertTrue(cleared)
        
        sessions = self.store.list_sessions()
        self.assertEqual(len(sessions), 0)


if __name__ == "__main__":
    unittest.main()
