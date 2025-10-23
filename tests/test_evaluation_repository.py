import pytest
from src.database.models.evaluation import Evaluation
from src.database.models.session import Session
from src.database.repositories.evaluation_repository import EvaluationRepository
from src.database.repositories.session_repository import SessionRepository


class TestEvaluationRepository:
    """Test EvaluationRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_evaluation(self, db_session):
        """Test creating an evaluation."""
        repo = EvaluationRepository(db_session)
        evaluation = Evaluation(
            title="Quality Assessment",
            evaluation_type="quality",
            score=8.5,
            evaluator="evaluator1"
        )
        
        created = await repo.create(evaluation)
        assert created.id is not None
        assert created.title == "Quality Assessment"
        assert created.score == 8.5
    
    @pytest.mark.asyncio
    async def test_get_by_type(self, db_session):
        """Test getting evaluations by type."""
        repo = EvaluationRepository(db_session)
        eval1 = Evaluation(title="Quality 1", evaluation_type="quality", score=8.0)
        eval2 = Evaluation(title="Quality 2", evaluation_type="quality", score=7.5)
        eval3 = Evaluation(title="Relevance 1", evaluation_type="relevance", score=9.0)
        
        await repo.create(eval1)
        await repo.create(eval2)
        await repo.create(eval3)
        
        quality_evals = await repo.get_by_type("quality")
        assert len(quality_evals) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_score_range(self, db_session):
        """Test getting evaluations by score range."""
        repo = EvaluationRepository(db_session)
        eval1 = Evaluation(title="High Score", evaluation_type="quality", score=9.0)
        eval2 = Evaluation(title="Medium Score", evaluation_type="quality", score=7.0)
        eval3 = Evaluation(title="Low Score", evaluation_type="quality", score=5.0)
        
        await repo.create(eval1)
        await repo.create(eval2)
        await repo.create(eval3)
        
        high_scores = await repo.get_by_score_range(7.0, 10.0)
        assert len(high_scores) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_target(self, db_session):
        """Test getting evaluations for a specific target."""
        repo = EvaluationRepository(db_session)
        eval1 = Evaluation(title="Eval 1", evaluation_type="quality", target_id=1, target_type="proposal")
        eval2 = Evaluation(title="Eval 2", evaluation_type="relevance", target_id=1, target_type="proposal")
        eval3 = Evaluation(title="Eval 3", evaluation_type="quality", target_id=2, target_type="proposal")
        
        await repo.create(eval1)
        await repo.create(eval2)
        await repo.create(eval3)
        
        target_evals = await repo.get_by_target(1, "proposal")
        assert len(target_evals) == 2
