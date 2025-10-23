#!/usr/bin/env python3
import argparse
import sys
import uuid
import json
from src.services.topic_service import TopicUnderstandingService
from src.services.keyword_service import KeywordExtractionService
from src.services.translation_service import TranslationService
from src.services.query_service import QueryGenerationService
from src.services.concept_service import ConceptExtractionService
from src.storage.session_store import SessionStore
from src.config import config


def analyze_command(args):
    if not config.validate():
        print("Error: Invalid configuration. Please set OPENAI_API_KEY in .env file.")
        sys.exit(1)
    
    service = TopicUnderstandingService()
    session_id = args.session_id or str(uuid.uuid4())
    
    print(f"Analyzing topic: {args.topic}")
    print(f"Session ID: {session_id}\n")
    
    result = service.analyze_topic(args.topic, session_id)
    
    if args.output == "json":
        print(json.dumps(result.model_dump(mode='json'), ensure_ascii=False, indent=2))
    else:
        print_analysis_summary(result)


def keywords_command(args):
    if not config.validate():
        print("Error: Invalid configuration. Please set OPENAI_API_KEY in .env file.")
        sys.exit(1)
    
    service = KeywordExtractionService()
    keywords = service.extract_keywords(args.topic)
    
    if args.output == "json":
        print(json.dumps(keywords.model_dump(), ensure_ascii=False, indent=2))
    else:
        print(f"Chinese Keywords: {', '.join(keywords.chinese_keywords)}")
        print(f"English Keywords: {', '.join(keywords.english_keywords)}")


def translate_command(args):
    if not config.validate():
        print("Error: Invalid configuration. Please set OPENAI_API_KEY in .env file.")
        sys.exit(1)
    
    service = TranslationService()
    
    if args.alternatives:
        translations = service.generate_alternative_translations(args.text, num_alternatives=args.alternatives)
    else:
        translations = [service.translate_topic(args.text)]
    
    if args.output == "json":
        print(json.dumps([t.model_dump() for t in translations], ensure_ascii=False, indent=2))
    else:
        for i, trans in enumerate(translations, 1):
            print(f"{i}. {trans.translated_text}")
            if trans.quality_score:
                print(f"   Quality: {trans.quality_score:.2f}")


def queries_command(args):
    if not config.validate():
        print("Error: Invalid configuration. Please set OPENAI_API_KEY in .env file.")
        sys.exit(1)
    
    keyword_service = KeywordExtractionService()
    query_service = QueryGenerationService()
    
    keywords = keyword_service.extract_keywords(args.topic)
    queries = query_service.generate_queries(args.topic, keywords, num_variants=args.num)
    
    if args.output == "json":
        print(json.dumps([q.model_dump() for q in queries], ensure_ascii=False, indent=2))
    else:
        for i, query in enumerate(queries, 1):
            print(f"{i}. [{query.language}] [{query.variant_type}] {query.query_text}")


def session_command(args):
    store = SessionStore()
    
    if args.action == "list":
        sessions = store.list_sessions()
        print(f"Total sessions: {len(sessions)}")
        for session_id in sessions:
            print(f"  - {session_id}")
    
    elif args.action == "get":
        if not args.session_id:
            print("Error: --session-id required for 'get' action")
            sys.exit(1)
        
        result = store.get_analysis_result(args.session_id)
        if result:
            if args.output == "json":
                print(json.dumps(result.model_dump(mode='json'), ensure_ascii=False, indent=2))
            else:
                print_analysis_summary(result)
        else:
            print(f"Session not found: {args.session_id}")
    
    elif args.action == "delete":
        if not args.session_id:
            print("Error: --session-id required for 'delete' action")
            sys.exit(1)
        
        success = store.delete_session(args.session_id)
        if success:
            print(f"Deleted session: {args.session_id}")
        else:
            print(f"Failed to delete session: {args.session_id}")
    
    elif args.action == "clear":
        if args.confirm:
            success = store.clear_all_sessions()
            if success:
                print("All sessions cleared")
            else:
                print("Failed to clear sessions")
        else:
            print("Warning: This will delete all sessions. Use --confirm to proceed.")


def print_analysis_summary(result):
    print("\n" + "="*70)
    print("TOPIC ANALYSIS SUMMARY")
    print("="*70)
    
    print(f"\nTopic: {result.original_topic}")
    print(f"Session: {result.session_id}")
    print(f"Timestamp: {result.timestamp}")
    
    print("\n--- Keywords ---")
    print(f"Chinese: {', '.join(result.keywords.chinese_keywords)}")
    print(f"English: {', '.join(result.keywords.english_keywords)}")
    
    print("\n--- Concepts ---")
    print(f"Main: {result.concepts.main_concept}")
    print(f"Sub-concepts: {', '.join(result.concepts.sub_concepts)}")
    
    print("\n--- Research Directions ---")
    for i, direction in enumerate(result.research_directions, 1):
        print(f"{i}. {direction.direction}")
    
    print("\n--- Translations ---")
    for i, trans in enumerate(result.translations, 1):
        print(f"{i}. {trans.translated_text}")
    
    print("\n--- Query Variants (first 5) ---")
    for i, query in enumerate(result.query_variants[:5], 1):
        print(f"{i}. [{query.language}] {query.query_text}")
    
    print("\n" + "="*70)


def main():
    parser = argparse.ArgumentParser(
        description="Topic Understanding and Preprocessing CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    analyze_parser = subparsers.add_parser("analyze", help="Analyze a research topic")
    analyze_parser.add_argument("topic", help="Chinese research topic")
    analyze_parser.add_argument("--session-id", help="Custom session ID")
    analyze_parser.add_argument("--output", choices=["text", "json"], default="text")
    
    keywords_parser = subparsers.add_parser("keywords", help="Extract keywords only")
    keywords_parser.add_argument("topic", help="Chinese research topic")
    keywords_parser.add_argument("--output", choices=["text", "json"], default="text")
    
    translate_parser = subparsers.add_parser("translate", help="Translate text")
    translate_parser.add_argument("text", help="Chinese text to translate")
    translate_parser.add_argument("--alternatives", type=int, help="Number of alternative translations")
    translate_parser.add_argument("--output", choices=["text", "json"], default="text")
    
    queries_parser = subparsers.add_parser("queries", help="Generate search queries")
    queries_parser.add_argument("topic", help="Chinese research topic")
    queries_parser.add_argument("--num", type=int, default=10, help="Number of queries")
    queries_parser.add_argument("--output", choices=["text", "json"], default="text")
    
    session_parser = subparsers.add_parser("session", help="Manage sessions")
    session_parser.add_argument("action", choices=["list", "get", "delete", "clear"])
    session_parser.add_argument("--session-id", help="Session ID")
    session_parser.add_argument("--output", choices=["text", "json"], default="text")
    session_parser.add_argument("--confirm", action="store_true", help="Confirm clear action")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == "analyze":
            analyze_command(args)
        elif args.command == "keywords":
            keywords_command(args)
        elif args.command == "translate":
            translate_command(args)
        elif args.command == "queries":
            queries_command(args)
        elif args.command == "session":
            session_command(args)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
