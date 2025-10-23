import pytest
from src.batch import BatchResult, batch_process


class TestBatchResult:
    def test_batch_result_all_success(self):
        results = [1, 2, 3]
        errors = [None, None, None]
        inputs = ["a", "b", "c"]
        
        batch_result = BatchResult(results, errors, inputs)
        
        assert batch_result.success_count == 3
        assert batch_result.error_count == 0
        assert batch_result.is_all_successful()

    def test_batch_result_with_errors(self):
        results = [1, None, 3]
        errors = [None, Exception("Error"), None]
        inputs = ["a", "b", "c"]
        
        batch_result = BatchResult(results, errors, inputs)
        
        assert batch_result.success_count == 2
        assert batch_result.error_count == 1
        assert not batch_result.is_all_successful()

    def test_get_successful(self):
        results = [1, None, 3]
        errors = [None, Exception("Error"), None]
        inputs = ["a", "b", "c"]
        
        batch_result = BatchResult(results, errors, inputs)
        successful = batch_result.get_successful()
        
        assert len(successful) == 2
        assert successful[0] == (0, 1)
        assert successful[1] == (2, 3)

    def test_get_failed(self):
        error = Exception("Error")
        results = [1, None, 3]
        errors = [None, error, None]
        inputs = ["a", "b", "c"]
        
        batch_result = BatchResult(results, errors, inputs)
        failed = batch_result.get_failed()
        
        assert len(failed) == 1
        assert failed[0][0] == 1
        assert failed[0][1] == error
        assert failed[0][2] == "b"


class TestBatchProcess:
    def test_batch_process_all_success(self):
        def process(x):
            return x * 2
        
        items = [1, 2, 3, 4, 5]
        result = batch_process(items, process, max_workers=2)
        
        assert result.is_all_successful()
        assert result.results == [2, 4, 6, 8, 10]

    def test_batch_process_with_errors(self):
        def process(x):
            if x == 3:
                raise ValueError("Error on 3")
            return x * 2
        
        items = [1, 2, 3, 4, 5]
        result = batch_process(items, process, max_workers=2)
        
        assert not result.is_all_successful()
        assert result.success_count == 4
        assert result.error_count == 1

    def test_batch_process_empty_list(self):
        def process(x):
            return x * 2
        
        items = []
        result = batch_process(items, process, max_workers=2)
        
        assert result.is_all_successful()
        assert len(result.results) == 0
