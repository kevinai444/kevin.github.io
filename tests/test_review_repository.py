import pytest
from src.database.models.review import Review
from src.database.models.proposal import Proposal
from src.database.repositories.review_repository import ReviewRepository
from src.database.repositories.proposal_repository import ProposalRepository


class TestReviewRepository:
    """Test ReviewRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_review(self, db_session):
        """Test creating a review."""
        repo = ReviewRepository(db_session)
        review = Review(
            title="Peer Review",
            content="Excellent work",
            rating=5.0,
            reviewer="reviewer1",
            status="completed"
        )
        
        created = await repo.create(review)
        assert created.id is not None
        assert created.title == "Peer Review"
        assert created.rating == 5.0
    
    @pytest.mark.asyncio
    async def test_get_by_proposal_id(self, db_session):
        """Test getting reviews by proposal ID."""
        proposal_repo = ProposalRepository(db_session)
        proposal = Proposal(title="Test Proposal")
        created_proposal = await proposal_repo.create(proposal)
        
        repo = ReviewRepository(db_session)
        review1 = Review(title="Review 1", status="completed", proposal_id=created_proposal.id)
        review2 = Review(title="Review 2", status="completed", proposal_id=created_proposal.id)
        
        await repo.create(review1)
        await repo.create(review2)
        
        reviews = await repo.get_by_proposal_id(created_proposal.id)
        assert len(reviews) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_reviewer(self, db_session):
        """Test getting reviews by reviewer."""
        repo = ReviewRepository(db_session)
        review1 = Review(title="Review 1", reviewer="alice", status="completed")
        review2 = Review(title="Review 2", reviewer="alice", status="pending")
        review3 = Review(title="Review 3", reviewer="bob", status="completed")
        
        await repo.create(review1)
        await repo.create(review2)
        await repo.create(review3)
        
        alice_reviews = await repo.get_by_reviewer("alice")
        assert len(alice_reviews) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_rating_range(self, db_session):
        """Test getting reviews by rating range."""
        repo = ReviewRepository(db_session)
        review1 = Review(title="High Rating", rating=5.0, status="completed")
        review2 = Review(title="Medium Rating", rating=3.5, status="completed")
        review3 = Review(title="Low Rating", rating=2.0, status="completed")
        
        await repo.create(review1)
        await repo.create(review2)
        await repo.create(review3)
        
        high_ratings = await repo.get_by_rating_range(4.0, 5.0)
        assert len(high_ratings) == 1
        assert high_ratings[0].rating == 5.0
