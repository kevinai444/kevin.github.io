import pytest
from datetime import datetime
from src.database.models import (
    Session,
    Literature,
    Evaluation,
    Proposal,
    Review,
    Reference,
    LiteratureReference,
    ProposalLiterature,
    ReviewLiterature,
)


class TestModelCreation:
    """Test model instantiation and basic validation."""
    
    def test_session_creation(self):
        """Test Session model creation."""
        session = Session(
            name="Test Session",
            description="A test research session",
            status="active",
            user_id="user123"
        )
        assert session.name == "Test Session"
        assert session.status == "active"
        assert session.user_id == "user123"
    
    def test_literature_creation(self):
        """Test Literature model creation."""
        literature = Literature(
            title="Test Paper",
            authors="John Doe, Jane Smith",
            abstract="This is a test abstract",
            publication_year=2023,
            doi="10.1234/test.2023",
            citation_count=10
        )
        assert literature.title == "Test Paper"
        assert literature.publication_year == 2023
        assert literature.doi == "10.1234/test.2023"
    
    def test_evaluation_creation(self):
        """Test Evaluation model creation."""
        evaluation = Evaluation(
            title="Quality Evaluation",
            evaluation_type="quality",
            score=8.5,
            evaluator="reviewer1"
        )
        assert evaluation.title == "Quality Evaluation"
        assert evaluation.score == 8.5
        assert evaluation.evaluation_type == "quality"
    
    def test_proposal_creation(self):
        """Test Proposal model creation."""
        proposal = Proposal(
            title="Research Proposal",
            description="A novel approach to testing",
            status="draft",
            author="researcher1",
            priority=5
        )
        assert proposal.title == "Research Proposal"
        assert proposal.status == "draft"
        assert proposal.priority == 5
    
    def test_review_creation(self):
        """Test Review model creation."""
        review = Review(
            title="Peer Review",
            content="This is a comprehensive review",
            rating=4.5,
            reviewer="peer1",
            status="completed"
        )
        assert review.title == "Peer Review"
        assert review.rating == 4.5
        assert review.status == "completed"
    
    def test_reference_creation(self):
        """Test Reference model creation."""
        reference = Reference(
            title="Reference Book",
            authors="Author Name",
            publication_year=2020,
            doi="10.5678/ref.2020",
            citation_key="author2020",
            reference_type="book"
        )
        assert reference.title == "Reference Book"
        assert reference.citation_key == "author2020"
        assert reference.reference_type == "book"
    
    def test_literature_reference_creation(self):
        """Test LiteratureReference association model creation."""
        lit_ref = LiteratureReference(
            literature_id=1,
            reference_id=2,
            context="Cited in introduction",
            page_number="42"
        )
        assert lit_ref.literature_id == 1
        assert lit_ref.reference_id == 2
        assert lit_ref.page_number == "42"
    
    def test_proposal_literature_creation(self):
        """Test ProposalLiterature association model creation."""
        prop_lit = ProposalLiterature(
            proposal_id=1,
            literature_id=2,
            relevance_score=0.85,
            notes="Highly relevant"
        )
        assert prop_lit.proposal_id == 1
        assert prop_lit.literature_id == 2
        assert prop_lit.relevance_score == 0.85
    
    def test_review_literature_creation(self):
        """Test ReviewLiterature association model creation."""
        rev_lit = ReviewLiterature(
            review_id=1,
            literature_id=2,
            cited_context="Referenced in analysis",
            importance="high"
        )
        assert rev_lit.review_id == 1
        assert rev_lit.literature_id == 2
        assert rev_lit.importance == "high"
