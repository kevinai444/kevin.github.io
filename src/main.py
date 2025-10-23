import sys
import uuid
from src.services.topic_service import TopicUnderstandingService
from src.config import config


def print_analysis_result(result):
    print("\n" + "="*80)
    print("TOPIC ANALYSIS RESULT")
    print("="*80)
    
    print(f"\nSession ID: {result.session_id}")
    print(f"Original Topic: {result.original_topic}")
    print(f"Timestamp: {result.timestamp}")
    
    print("\n--- KEYWORDS ---")
    print(f"Chinese: {', '.join(result.keywords.chinese_keywords)}")
    print(f"English: {', '.join(result.keywords.english_keywords)}")
    
    print("\n--- CONCEPTS ---")
    print(f"Main Concept: {result.concepts.main_concept}")
    print(f"Sub-concepts: {', '.join(result.concepts.sub_concepts)}")
    print(f"Technical Terms: {', '.join(result.concepts.technical_terms)}")
    
    print("\n--- RESEARCH DIRECTIONS ---")
    for i, direction in enumerate(result.research_directions, 1):
        print(f"\nDirection {i}: {direction.direction}")
        print(f"  Focus Areas: {', '.join(direction.focus_areas)}")
        if direction.methodology:
            print(f"  Methodology: {direction.methodology}")
    
    print("\n--- TRANSLATIONS ---")
    for i, translation in enumerate(result.translations, 1):
        print(f"\nTranslation {i}: {translation.translated_text}")
        if translation.quality_score:
            print(f"  Quality Score: {translation.quality_score:.2f}")
    
    print("\n--- QUERY VARIANTS ---")
    for i, query in enumerate(result.query_variants, 1):
        print(f"{i}. [{query.language}] [{query.variant_type}] {query.query_text}")
    
    print("\n--- PROMPT TEMPLATES USED ---")
    for i, template in enumerate(result.prompt_templates, 1):
        print(f"\n{i}. {template.template_name}")
        print(f"   Usage: {template.usage}")
    
    print("\n--- METADATA ---")
    for key, value in result.metadata.items():
        print(f"{key}: {value}")
    
    print("\n" + "="*80)


def main():
    if not config.validate():
        print("Error: Configuration is invalid. Please check your .env file.")
        print("Make sure OPENAI_API_KEY is set.")
        sys.exit(1)
    
    print("Topic Understanding and Preprocessing Service")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("\nPlease enter a Chinese research topic: ").strip()
        
        if not topic:
            print("Using default example topic...")
            topic = "深度学习在医学图像分析中的应用"
    
    session_id = str(uuid.uuid4())
    
    print(f"\nAnalyzing topic: {topic}")
    print(f"Session ID: {session_id}\n")
    
    service = TopicUnderstandingService()
    
    try:
        result = service.analyze_topic(topic, session_id)
        print_analysis_result(result)
        
        print("\n--- SESSION STORAGE ---")
        retrieved_result = service.get_analysis_result(session_id)
        if retrieved_result:
            print(f"✓ Analysis result successfully stored and retrieved from session")
            print(f"  Session ID: {session_id}")
        else:
            print("✗ Failed to retrieve analysis result from session")
        
    except Exception as e:
        print(f"\nError during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
