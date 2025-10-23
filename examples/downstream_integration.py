import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.topic_service import TopicUnderstandingService
from src.storage.session_store import SessionStore
import uuid
import json


def simulate_search_module(query_variants):
    print("\n" + "="*60)
    print("DOWNSTREAM MODULE: Search Service")
    print("="*60)
    
    print("\nReceived query variants for search:")
    
    chinese_queries = [q for q in query_variants if q.language == "zh"]
    english_queries = [q for q in query_variants if q.language == "en"]
    
    print(f"\nChinese queries ({len(chinese_queries)}):")
    for i, q in enumerate(chinese_queries[:5], 1):
        print(f"  {i}. [{q.variant_type}] {q.query_text}")
    
    print(f"\nEnglish queries ({len(english_queries)}):")
    for i, q in enumerate(english_queries[:5], 1):
        print(f"  {i}. [{q.variant_type}] {q.query_text}")
    
    print("\n✓ Search module would execute these queries across databases")
    return {"status": "search_initiated", "total_queries": len(query_variants)}


def simulate_database_selection_module(keywords, concepts):
    print("\n" + "="*60)
    print("DOWNSTREAM MODULE: Database Selection Service")
    print("="*60)
    
    print("\nAnalyzing keywords and concepts for database selection:")
    print(f"Keywords: {', '.join(keywords.chinese_keywords[:3])}")
    print(f"Main concept: {concepts.main_concept}")
    print(f"Technical terms: {', '.join(concepts.technical_terms[:3])}")
    
    recommended_databases = []
    
    keywords_str = ' '.join(keywords.chinese_keywords + concepts.technical_terms).lower()
    
    if any(term in keywords_str for term in ['医学', '医疗', '健康', '临床']):
        recommended_databases.extend(['PubMed', 'CNKI Medical', 'Wanfang Medical'])
    
    if any(term in keywords_str for term in ['计算机', '软件', '算法', '深度学习', '人工智能']):
        recommended_databases.extend(['IEEE Xplore', 'ACM Digital Library', 'arXiv'])
    
    if any(term in keywords_str for term in ['金融', '经济', '管理', '商业']):
        recommended_databases.extend(['SSRN', 'EconLit', 'CNKI Economics'])
    
    if not recommended_databases:
        recommended_databases = ['Google Scholar', 'CNKI', 'Web of Science']
    
    print(f"\n✓ Recommended databases: {', '.join(set(recommended_databases))}")
    return {"databases": list(set(recommended_databases))}


def simulate_paper_filtering_module(research_directions):
    print("\n" + "="*60)
    print("DOWNSTREAM MODULE: Paper Filtering Service")
    print("="*60)
    
    print("\nUsing research directions to filter relevant papers:")
    
    filtering_criteria = []
    for direction in research_directions:
        print(f"\nDirection: {direction.direction}")
        print(f"  Focus areas: {', '.join(direction.focus_areas)}")
        
        criteria = {
            "direction": direction.direction,
            "must_include": direction.focus_areas,
            "methodology": direction.methodology
        }
        filtering_criteria.append(criteria)
    
    print(f"\n✓ Generated {len(filtering_criteria)} filtering criteria sets")
    return {"criteria": filtering_criteria}


def simulate_translation_module(translations):
    print("\n" + "="*60)
    print("DOWNSTREAM MODULE: Cross-Language Paper Analysis")
    print("="*60)
    
    print("\nUsing bilingual translations for cross-language search:")
    
    for i, trans in enumerate(translations, 1):
        print(f"\n{i}. Original: {trans.original_text}")
        print(f"   Translation: {trans.translated_text}")
        if trans.quality_score:
            print(f"   Quality: {trans.quality_score:.2f}")
    
    print("\n✓ Can search both Chinese and English databases effectively")
    return {"bilingual_ready": True, "translations": len(translations)}


def simulate_cache_module(session_id, result):
    print("\n" + "="*60)
    print("DOWNSTREAM MODULE: Cache/Resume Service")
    print("="*60)
    
    print(f"\nSession ID: {session_id}")
    print(f"Timestamp: {result.timestamp}")
    print(f"Original topic: {result.original_topic}")
    
    cache_data = {
        "session_id": session_id,
        "topic": result.original_topic,
        "keywords": result.keywords.chinese_keywords,
        "num_queries": len(result.query_variants),
        "num_directions": len(result.research_directions)
    }
    
    print(f"\n✓ Cached analysis data for resume capability")
    print(f"  - Keywords: {len(cache_data['keywords'])}")
    print(f"  - Query variants: {cache_data['num_queries']}")
    print(f"  - Research directions: {cache_data['num_directions']}")
    
    return cache_data


def demonstrate_full_pipeline():
    print("\n" + "="*80)
    print("DEMONSTRATION: Full Pipeline with Downstream Integration")
    print("="*80)
    
    topic = "深度学习在医学图像分析中的应用"
    session_id = str(uuid.uuid4())
    
    print(f"\nStarting analysis for topic: {topic}")
    print(f"Session ID: {session_id}\n")
    
    service = TopicUnderstandingService()
    store = SessionStore()
    
    print("="*60)
    print("PREPROCESSING MODULE: Topic Understanding")
    print("="*60)
    
    result = service.analyze_topic(topic, session_id)
    
    print(f"\n✓ Analysis completed")
    print(f"  - Extracted {len(result.keywords.chinese_keywords)} keywords")
    print(f"  - Identified {len(result.concepts.sub_concepts)} sub-concepts")
    print(f"  - Generated {len(result.translations)} translations")
    print(f"  - Created {len(result.query_variants)} query variants")
    print(f"  - Analyzed {len(result.research_directions)} research directions")
    
    downstream_results = {}
    
    downstream_results['search'] = simulate_search_module(result.query_variants)
    
    downstream_results['database'] = simulate_database_selection_module(
        result.keywords, 
        result.concepts
    )
    
    downstream_results['filtering'] = simulate_paper_filtering_module(
        result.research_directions
    )
    
    downstream_results['translation'] = simulate_translation_module(
        result.translations
    )
    
    downstream_results['cache'] = simulate_cache_module(session_id, result)
    
    print("\n" + "="*60)
    print("PIPELINE SUMMARY")
    print("="*60)
    
    print("\nPreprocessing Module Output:")
    print(f"  ✓ Keywords: {', '.join(result.keywords.chinese_keywords)}")
    print(f"  ✓ Translations: {len(result.translations)} variants")
    print(f"  ✓ Queries: {len(result.query_variants)} search variants")
    print(f"  ✓ Stored in session: {session_id}")
    
    print("\nDownstream Modules Activated:")
    print(f"  ✓ Search Service: {downstream_results['search']['total_queries']} queries")
    print(f"  ✓ Database Selection: {len(downstream_results['database']['databases'])} databases")
    print(f"  ✓ Filtering: {len(downstream_results['filtering']['criteria'])} criteria")
    print(f"  ✓ Translation: {downstream_results['translation']['translations']} translations")
    print(f"  ✓ Cache: Session data stored")
    
    print("\n" + "="*60)
    print("DOWNSTREAM RETRIEVAL DEMONSTRATION")
    print("="*60)
    
    print(f"\nSimulating downstream module retrieving data from session...")
    retrieved_result = store.get_analysis_result(session_id)
    
    if retrieved_result:
        print(f"✓ Successfully retrieved analysis from session store")
        print(f"  Session ID: {session_id}")
        print(f"  Topic: {retrieved_result.original_topic}")
        print(f"  Keywords available: {len(retrieved_result.keywords.chinese_keywords)}")
        print(f"  Query variants available: {len(retrieved_result.query_variants)}")
        
        print("\n✓ Downstream modules can access all preprocessing data!")
    else:
        print("✗ Failed to retrieve data")
    
    print("\n" + "="*80)
    print("✓ FULL PIPELINE DEMONSTRATION COMPLETED")
    print("="*80)


def demonstrate_session_persistence():
    print("\n" + "="*80)
    print("DEMONSTRATION: Session Persistence for Downstream Modules")
    print("="*80)
    
    store = SessionStore()
    service = TopicUnderstandingService()
    
    topics = [
        "人工智能在金融风险预测中的应用",
        "区块链技术在供应链管理中的创新",
        "量子计算对密码学的影响研究"
    ]
    
    session_ids = []
    
    print("\nProcessing multiple topics and storing in sessions...")
    for i, topic in enumerate(topics, 1):
        session_id = f"session-{uuid.uuid4()}"
        print(f"\n{i}. Processing: {topic}")
        print(f"   Session ID: {session_id}")
        
        result = service.analyze_topic(topic, session_id)
        session_ids.append(session_id)
        
        print(f"   ✓ Stored: {len(result.keywords.chinese_keywords)} keywords")
    
    print("\n" + "-"*60)
    print("Simulating downstream module accessing all sessions...")
    
    all_sessions = store.list_sessions()
    print(f"\nTotal sessions available: {len(all_sessions)}")
    
    for session_id in session_ids:
        result = store.get_analysis_result(session_id)
        if result:
            print(f"\n✓ Session: {session_id}")
            print(f"  Topic: {result.original_topic}")
            print(f"  Keywords: {', '.join(result.keywords.chinese_keywords[:3])}")
    
    print("\n" + "="*80)
    print("✓ SESSION PERSISTENCE DEMONSTRATION COMPLETED")
    print("="*80)


if __name__ == "__main__":
    print("\nDownstream Integration Examples")
    print("="*80)
    
    try:
        demonstrate_full_pipeline()
        
        print("\n\n")
        
        demonstrate_session_persistence()
        
        print("\n✓ All downstream integration demonstrations completed!")
        
    except Exception as e:
        print(f"\n✗ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()
