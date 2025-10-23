import pytest
from src.database.models import (
    Session,
    Literature,
    Proposal,
    Review,
    Reference,
    LiteratureReference,
    ProposalLiterature,
    ReviewLiterature,
)
from src.database.repositories import (
    SessionRepository,
    LiteratureRepository,
    ProposalRepository,
    ReviewRepository,
    ReferenceRepository,
)


class TestPersistenceFlow:
    """Test complete persistence flows with relationships."""
    
    @pytest.mark.asyncio
    async def test_session_with_literature_flow(self, db_session):
        """Test creating a session with associated literature."""
        session_repo = SessionRepository(db_session)
        lit_repo = LiteratureRepository(db_session)
        
        session = Session(name="Research Session", status="active")
        created_session = await session_repo.create(session)
        
        lit1 = Literature(
            title="Paper 1",
            authors="Author A",
            session_id=created_session.id
        )
        lit2 = Literature(
            title="Paper 2",
            authors="Author B",
            session_id=created_session.id
        )
        
        await lit_repo.create(lit1)
        await lit_repo.create(lit2)
        
        session_literature = await lit_repo.get_by_session_id(created_session.id)
        assert len(session_literature) == 2
    
    @pytest.mark.asyncio
    async def test_proposal_with_reviews_flow(self, db_session):
        """Test creating a proposal with reviews."""
        proposal_repo = ProposalRepository(db_session)
        review_repo = ReviewRepository(db_session)
        
        proposal = Proposal(
            title="Test Proposal",
            status="under-review"
        )
        created_proposal = await proposal_repo.create(proposal)
        
        review1 = Review(
            title="Review 1",
            content="Good work",
            rating=4.5,
            reviewer="reviewer1",
            proposal_id=created_proposal.id,
            status="completed"
        )
        review2 = Review(
            title="Review 2",
            content="Excellent",
            rating=5.0,
            reviewer="reviewer2",
            proposal_id=created_proposal.id,
            status="completed"
        )
        
        await review_repo.create(review1)
        await review_repo.create(review2)
        
        proposal_reviews = await review_repo.get_by_proposal_id(created_proposal.id)
        assert len(proposal_reviews) == 2
    
    @pytest.mark.asyncio
    async def test_literature_reference_association_flow(self, db_session):
        """Test literature to reference association."""
        lit_repo = LiteratureRepository(db_session)
        ref_repo = ReferenceRepository(db_session)
        
        literature = Literature(
            title="Research Paper",
            authors="Main Author"
        )
        created_lit = await lit_repo.create(literature)
        
        reference = Reference(
            title="Referenced Work",
            authors="Other Author",
            citation_key="other2020"
        )
        created_ref = await ref_repo.create(reference)
        
        lit_ref = LiteratureReference(
            literature_id=created_lit.id,
            reference_id=created_ref.id,
            context="Cited in methodology",
            page_number="42"
        )
        db_session.add(lit_ref)
        await db_session.flush()
        
        assert lit_ref.id is not None
        assert lit_ref.literature_id == created_lit.id
        assert lit_ref.reference_id == created_ref.id
    
    @pytest.mark.asyncio
    async def test_proposal_literature_association_flow(self, db_session):
        """Test proposal to literature association."""
        proposal_repo = ProposalRepository(db_session)
        lit_repo = LiteratureRepository(db_session)
        
        proposal = Proposal(title="Test Proposal")
        created_proposal = await proposal_repo.create(proposal)
        
        literature = Literature(title="Relevant Paper")
        created_lit = await lit_repo.create(literature)
        
        prop_lit = ProposalLiterature(
            proposal_id=created_proposal.id,
            literature_id=created_lit.id,
            relevance_score=0.85,
            notes="Highly relevant to methodology"
        )
        db_session.add(prop_lit)
        await db_session.flush()
        
        assert prop_lit.id is not None
        assert prop_lit.relevance_score == 0.85
    
    @pytest.mark.asyncio
    async def test_review_literature_association_flow(self, db_session):
        """Test review to literature association."""
        review_repo = ReviewRepository(db_session)
        lit_repo = LiteratureRepository(db_session)
        
        review = Review(title="Peer Review", status="completed")
        created_review = await review_repo.create(review)
        
        literature = Literature(title="Cited Paper")
        created_lit = await lit_repo.create(literature)
        
        rev_lit = ReviewLiterature(
            review_id=created_review.id,
            literature_id=created_lit.id,
            cited_context="Referenced in evaluation",
            importance="high"
        )
        db_session.add(rev_lit)
        await db_session.flush()
        
        assert rev_lit.id is not None
        assert rev_lit.importance == "high"
    
    @pytest.mark.asyncio
    async def test_complete_research_workflow(self, db_session):
        """Test a complete research workflow with all entities."""
        session_repo = SessionRepository(db_session)
        lit_repo = LiteratureRepository(db_session)
        proposal_repo = ProposalRepository(db_session)
        
        session = Session(name="Complete Workflow", status="active")
        created_session = await session_repo.create(session)
        
        literature = Literature(
            title="Background Research",
            session_id=created_session.id
        )
        created_lit = await lit_repo.create(literature)
        
        proposal = Proposal(
            title="Research Hypothesis",
            session_id=created_session.id,
            status="draft"
        )
        created_proposal = await proposal_repo.create(proposal)
        
        prop_lit = ProposalLiterature(
            proposal_id=created_proposal.id,
            literature_id=created_lit.id,
            relevance_score=0.9
        )
        db_session.add(prop_lit)
        await db_session.flush()
        
        session_literature = await lit_repo.get_by_session_id(created_session.id)
        session_proposals = await proposal_repo.get_by_session_id(created_session.id)
        
        assert len(session_literature) == 1
        assert len(session_proposals) == 1
        assert prop_lit.id is not None
