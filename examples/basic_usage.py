import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.topic_service import TopicUnderstandingService
from src.storage.session_store import SessionStore
import uuid


def example_basic_usage():
    print("Example: Basic Usage of Topic Understanding Service")
    print("=" * 60)
    
    topic = "深度学习在医学图像分析中的应用"
    session_id = str(uuid.uuid4())
    
    service = TopicUnderstandingService()
    
    print(f"\nTopic: {topic}")
    print(f"Session ID: {session_id}\n")
    
    result = service.analyze_topic(topic, session_id)
    
    print("\nKeywords (Chinese):", result.keywords.chinese_keywords)
    print("Keywords (English):", result.keywords.english_keywords)
    
    print("\nMain Concept:", result.concepts.main_concept)
    
    print("\nTranslations:")
    for i, trans in enumerate(result.translations[:3], 1):
        print(f"  {i}. {trans.translated_text}")
    
    print("\nQuery Variants (first 5):")
    for i, query in enumerate(result.query_variants[:5], 1):
        print(f"  {i}. [{query.language}] {query.query_text}")
    
    print("\n" + "=" * 60)


def example_session_retrieval():
    print("\nExample: Session Storage and Retrieval")
    print("=" * 60)
    
    session_store = SessionStore()
    service = TopicUnderstandingService()
    
    topic = "人工智能在金融风险预测中的应用"
    session_id = "demo-session-001"
    
    print(f"\n1. Analyzing topic and storing in session...")
    result = service.analyze_topic(topic, session_id)
    print(f"   ✓ Analysis completed")
    
    print(f"\n2. Retrieving from session store...")
    retrieved = session_store.get_analysis_result(session_id)
    
    if retrieved:
        print(f"   ✓ Successfully retrieved")
        print(f"   Topic: {retrieved.original_topic}")
        print(f"   Keywords: {', '.join(retrieved.keywords.chinese_keywords)}")
    else:
        print(f"   ✗ Failed to retrieve")
    
    print("\n3. Listing all sessions...")
    sessions = session_store.list_sessions()
    print(f"   Total sessions: {len(sessions)}")
    for sid in sessions[:5]:
        print(f"   - {sid}")
    
    print("\n" + "=" * 60)


def example_keyword_extraction():
    print("\nExample: Keyword Extraction Only")
    print("=" * 60)
    
    from src.services.keyword_service import KeywordExtractionService
    
    keyword_service = KeywordExtractionService()
    
    topics = [
        "深度学习在医学图像分析中的应用",
        "区块链技术在供应链管理中的应用",
        "量子计算在密码学中的挑战与机遇"
    ]
    
    for topic in topics:
        print(f"\nTopic: {topic}")
        keywords = keyword_service.extract_keywords(topic)
        print(f"Chinese: {', '.join(keywords.chinese_keywords)}")
        print(f"English: {', '.join(keywords.english_keywords)}")
    
    print("\n" + "=" * 60)


def example_translation():
    print("\nExample: Translation Service")
    print("=" * 60)
    
    from src.services.translation_service import TranslationService
    
    translation_service = TranslationService()
    
    topic = "机器学习在自然语言处理中的应用研究"
    
    print(f"\nOriginal: {topic}")
    
    print("\nMain Translation:")
    trans = translation_service.translate_topic(topic)
    print(f"  {trans.translated_text}")
    if trans.quality_score:
        print(f"  Quality: {trans.quality_score:.2f}")
    
    print("\nAlternative Translations:")
    alternatives = translation_service.generate_alternative_translations(topic, num_alternatives=2)
    for i, alt in enumerate(alternatives, 1):
        print(f"  {i}. {alt.translated_text}")
        if alt.quality_score:
            print(f"     Quality: {alt.quality_score:.2f}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    print("\nTopic Understanding Service - Examples")
    print("=" * 60)
    
    try:
        example_basic_usage()
        example_session_retrieval()
        example_keyword_extraction()
        example_translation()
        
        print("\n✓ All examples completed successfully!")
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        import traceback
        traceback.print_exc()
