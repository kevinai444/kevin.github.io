import pytest
from src.database.models.session import Session
from src.database.repositories.session_repository import SessionRepository


class TestSessionRepository:
    """Test SessionRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_session(self, db_session):
        """Test creating a session."""
        repo = SessionRepository(db_session)
        session = Session(
            name="Test Session",
            description="Test description",
            status="active",
            user_id="user1"
        )
        
        created_session = await repo.create(session)
        assert created_session.id is not None
        assert created_session.name == "Test Session"
        assert created_session.user_id == "user1"
    
    @pytest.mark.asyncio
    async def test_get_by_id(self, db_session):
        """Test getting a session by ID."""
        repo = SessionRepository(db_session)
        session = Session(name="Test Session", status="active")
        created = await repo.create(session)
        
        retrieved = await repo.get_by_id(created.id)
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == "Test Session"
    
    @pytest.mark.asyncio
    async def test_get_by_name(self, db_session):
        """Test getting a session by name."""
        repo = SessionRepository(db_session)
        session = Session(name="Unique Session", status="active")
        await repo.create(session)
        
        retrieved = await repo.get_by_name("Unique Session")
        assert retrieved is not None
        assert retrieved.name == "Unique Session"
    
    @pytest.mark.asyncio
    async def test_get_by_user_id(self, db_session):
        """Test getting sessions by user ID."""
        repo = SessionRepository(db_session)
        session1 = Session(name="Session 1", user_id="user1", status="active")
        session2 = Session(name="Session 2", user_id="user1", status="active")
        session3 = Session(name="Session 3", user_id="user2", status="active")
        
        await repo.create(session1)
        await repo.create(session2)
        await repo.create(session3)
        
        user1_sessions = await repo.get_by_user_id("user1")
        assert len(user1_sessions) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_status(self, db_session):
        """Test getting sessions by status."""
        repo = SessionRepository(db_session)
        session1 = Session(name="Active Session", status="active")
        session2 = Session(name="Completed Session", status="completed")
        
        await repo.create(session1)
        await repo.create(session2)
        
        active_sessions = await repo.get_by_status("active")
        assert len(active_sessions) == 1
        assert active_sessions[0].status == "active"
    
    @pytest.mark.asyncio
    async def test_update_session(self, db_session):
        """Test updating a session."""
        repo = SessionRepository(db_session)
        session = Session(name="Old Name", status="active")
        created = await repo.create(session)
        
        updated = await repo.update(created.id, {"name": "New Name", "status": "completed"})
        assert updated is not None
        assert updated.name == "New Name"
        assert updated.status == "completed"
    
    @pytest.mark.asyncio
    async def test_delete_session(self, db_session):
        """Test deleting a session."""
        repo = SessionRepository(db_session)
        session = Session(name="To Delete", status="active")
        created = await repo.create(session)
        
        deleted = await repo.delete(created.id)
        assert deleted is True
        
        retrieved = await repo.get_by_id(created.id)
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_get_all(self, db_session):
        """Test getting all sessions."""
        repo = SessionRepository(db_session)
        session1 = Session(name="Session 1", status="active")
        session2 = Session(name="Session 2", status="active")
        
        await repo.create(session1)
        await repo.create(session2)
        
        all_sessions = await repo.get_all()
        assert len(all_sessions) >= 2
    
    @pytest.mark.asyncio
    async def test_count(self, db_session):
        """Test counting sessions."""
        repo = SessionRepository(db_session)
        session1 = Session(name="Session 1", status="active")
        session2 = Session(name="Session 2", status="active")
        
        await repo.create(session1)
        await repo.create(session2)
        
        count = await repo.count()
        assert count == 2
