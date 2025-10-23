import pytest
from src.database.models.proposal import Proposal
from src.database.models.session import Session
from src.database.repositories.proposal_repository import ProposalRepository
from src.database.repositories.session_repository import SessionRepository


class TestProposalRepository:
    """Test ProposalRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_proposal(self, db_session):
        """Test creating a proposal."""
        repo = ProposalRepository(db_session)
        proposal = Proposal(
            title="Research Proposal",
            description="A novel approach",
            status="draft",
            author="researcher1",
            priority=5
        )
        
        created = await repo.create(proposal)
        assert created.id is not None
        assert created.title == "Research Proposal"
        assert created.priority == 5
    
    @pytest.mark.asyncio
    async def test_get_by_status(self, db_session):
        """Test getting proposals by status."""
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="Draft Proposal", status="draft")
        prop2 = Proposal(title="Active Proposal", status="active")
        prop3 = Proposal(title="Another Draft", status="draft")
        
        await repo.create(prop1)
        await repo.create(prop2)
        await repo.create(prop3)
        
        drafts = await repo.get_by_status("draft")
        assert len(drafts) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_author(self, db_session):
        """Test getting proposals by author."""
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="Proposal 1", author="alice")
        prop2 = Proposal(title="Proposal 2", author="alice")
        prop3 = Proposal(title="Proposal 3", author="bob")
        
        await repo.create(prop1)
        await repo.create(prop2)
        await repo.create(prop3)
        
        alice_proposals = await repo.get_by_author("alice")
        assert len(alice_proposals) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_category(self, db_session):
        """Test getting proposals by category."""
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="ML Proposal", category="machine-learning")
        prop2 = Proposal(title="DB Proposal", category="database")
        prop3 = Proposal(title="Another ML", category="machine-learning")
        
        await repo.create(prop1)
        await repo.create(prop2)
        await repo.create(prop3)
        
        ml_proposals = await repo.get_by_category("machine-learning")
        assert len(ml_proposals) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_priority(self, db_session):
        """Test getting proposals by priority."""
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="Low Priority", priority=2)
        prop2 = Proposal(title="High Priority", priority=8)
        prop3 = Proposal(title="Medium Priority", priority=5)
        
        await repo.create(prop1)
        await repo.create(prop2)
        await repo.create(prop3)
        
        high_priority = await repo.get_by_priority(5)
        assert len(high_priority) == 2
        assert high_priority[0].priority >= 5
    
    @pytest.mark.asyncio
    async def test_search_by_title(self, db_session):
        """Test searching proposals by title."""
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="Machine Learning Research")
        prop2 = Proposal(title="Deep Learning Applications")
        prop3 = Proposal(title="Database Optimization")
        
        await repo.create(prop1)
        await repo.create(prop2)
        await repo.create(prop3)
        
        results = await repo.search_by_title("Learning")
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_session_id(self, db_session):
        """Test getting proposals by session ID."""
        session_repo = SessionRepository(db_session)
        session = Session(name="Test Session", status="active")
        created_session = await session_repo.create(session)
        
        repo = ProposalRepository(db_session)
        prop1 = Proposal(title="Proposal 1", session_id=created_session.id)
        prop2 = Proposal(title="Proposal 2", session_id=created_session.id)
        
        await repo.create(prop1)
        await repo.create(prop2)
        
        session_proposals = await repo.get_by_session_id(created_session.id)
        assert len(session_proposals) == 2
