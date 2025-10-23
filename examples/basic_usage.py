"""
Basic usage example of the research persistence layer.

This script demonstrates how to:
1. Initialize the database
2. Create a research session
3. Add literature to the session
4. Create a proposal and link it to literature
5. Add a review to the proposal
6. Query the data
"""

import asyncio
from src.database import init_db, get_session
from src.database.models import (
    Session,
    Literature,
    Proposal,
    Review,
    ProposalLiterature,
)
from src.database.repositories import (
    SessionRepository,
    LiteratureRepository,
    ProposalRepository,
    ReviewRepository,
)


async def main():
    """Run the basic usage example."""
    database_url = "sqlite+aiosqlite:///./example.db"
    
    await init_db(database_url)
    print("✓ Database initialized")
    
    async for db_session in get_session(database_url):
        session_repo = SessionRepository(db_session)
        lit_repo = LiteratureRepository(db_session)
        proposal_repo = ProposalRepository(db_session)
        review_repo = ReviewRepository(db_session)
        
        session = Session(
            name="AI Research Session",
            description="Exploring machine learning applications",
            status="active",
            user_id="researcher123"
        )
        created_session = await session_repo.create(session)
        print(f"✓ Created session: {created_session.name} (ID: {created_session.id})")
        
        literature = Literature(
            title="Deep Learning for Natural Language Processing",
            authors="Smith, J., Johnson, A.",
            abstract="A comprehensive study of deep learning techniques...",
            publication_year=2023,
            doi="10.1234/example.2023",
            session_id=created_session.id
        )
        created_lit = await lit_repo.create(literature)
        print(f"✓ Added literature: {created_lit.title} (ID: {created_lit.id})")
        
        proposal = Proposal(
            title="Novel Transformer Architecture",
            description="Proposing improvements to attention mechanisms",
            status="draft",
            author="researcher123",
            category="deep-learning",
            priority=8,
            session_id=created_session.id
        )
        created_proposal = await proposal_repo.create(proposal)
        print(f"✓ Created proposal: {created_proposal.title} (ID: {created_proposal.id})")
        
        prop_lit = ProposalLiterature(
            proposal_id=created_proposal.id,
            literature_id=created_lit.id,
            relevance_score=0.95,
            notes="Foundational work for the proposed architecture"
        )
        db_session.add(prop_lit)
        await db_session.flush()
        print(f"✓ Linked literature to proposal (relevance: {prop_lit.relevance_score})")
        
        review = Review(
            title="Initial Review",
            content="Promising approach with solid theoretical foundation",
            rating=4.5,
            reviewer="peer_reviewer_1",
            status="completed",
            proposal_id=created_proposal.id
        )
        created_review = await review_repo.create(review)
        print(f"✓ Added review: {created_review.rating}/5.0 stars")
        
        print("\n" + "="*50)
        print("Querying data...")
        print("="*50)
        
        user_sessions = await session_repo.get_by_user_id("researcher123")
        print(f"\n📊 Sessions for user 'researcher123': {len(user_sessions)}")
        for s in user_sessions:
            print(f"   - {s.name} (Status: {s.status})")
        
        session_literature = await lit_repo.get_by_session_id(created_session.id)
        print(f"\n📚 Literature in session: {len(session_literature)}")
        for lit in session_literature:
            print(f"   - {lit.title} ({lit.publication_year})")
        
        high_priority = await proposal_repo.get_by_priority(5)
        print(f"\n💡 High priority proposals (≥5): {len(high_priority)}")
        for p in high_priority:
            print(f"   - {p.title} (Priority: {p.priority})")
        
        proposal_reviews = await review_repo.get_by_proposal_id(created_proposal.id)
        print(f"\n⭐ Reviews for proposal: {len(proposal_reviews)}")
        for r in proposal_reviews:
            print(f"   - {r.title}: {r.rating}/5.0 by {r.reviewer}")
        
        all_literature = await lit_repo.search("learning")
        print(f"\n🔍 Search results for 'learning': {len(all_literature)}")
        for lit in all_literature:
            print(f"   - {lit.title}")
        
        print("\n" + "="*50)
        print("✅ Example completed successfully!")
        print("="*50)


if __name__ == "__main__":
    asyncio.run(main())
