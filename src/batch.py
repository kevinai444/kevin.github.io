from typing import List, Dict, Any, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import asyncio


class BatchResult:
    def __init__(
        self,
        results: List[Any],
        errors: List[Optional[Exception]],
        input_data: List[Any],
    ):
        self.results = results
        self.errors = errors
        self.input_data = input_data
        self.success_count = sum(1 for e in errors if e is None)
        self.error_count = len(errors) - self.success_count

    def get_successful(self) -> List[tuple[int, Any]]:
        return [
            (i, result)
            for i, (result, error) in enumerate(zip(self.results, self.errors))
            if error is None
        ]

    def get_failed(self) -> List[tuple[int, Exception, Any]]:
        return [
            (i, error, self.input_data[i])
            for i, error in enumerate(self.errors)
            if error is not None
        ]

    def is_all_successful(self) -> bool:
        return self.error_count == 0


def batch_process(
    items: List[Any],
    process_fn: Callable[[Any], Any],
    max_workers: int = 5,
    stop_on_error: bool = False,
) -> BatchResult:
    results = [None] * len(items)
    errors = [None] * len(items)
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_index = {
            executor.submit(process_fn, item): i
            for i, item in enumerate(items)
        }
        
        for future in as_completed(future_to_index):
            index = future_to_index[future]
            try:
                results[index] = future.result()
            except Exception as e:
                errors[index] = e
                if stop_on_error:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
    
    return BatchResult(results, errors, items)


async def batch_process_async(
    items: List[Any],
    process_fn: Callable[[Any], Any],
    max_concurrency: int = 5,
    stop_on_error: bool = False,
) -> BatchResult:
    results = [None] * len(items)
    errors = [None] * len(items)
    semaphore = asyncio.Semaphore(max_concurrency)
    
    async def process_with_semaphore(item: Any, index: int):
        async with semaphore:
            try:
                if asyncio.iscoroutinefunction(process_fn):
                    result = await process_fn(item)
                else:
                    result = process_fn(item)
                results[index] = result
            except Exception as e:
                errors[index] = e
                if stop_on_error:
                    raise
    
    tasks = [
        process_with_semaphore(item, i)
        for i, item in enumerate(items)
    ]
    
    if stop_on_error:
        await asyncio.gather(*tasks)
    else:
        await asyncio.gather(*tasks, return_exceptions=True)
    
    return BatchResult(results, errors, items)


class BatchCompletionHelper:
    def __init__(self, completion_fn: Callable[[Dict[str, Any]], Any]):
        self.completion_fn = completion_fn

    def process_messages(
        self,
        messages_list: List[List[Dict[str, str]]],
        max_workers: int = 5,
        **common_params: Any,
    ) -> BatchResult:
        def process_single(messages: List[Dict[str, str]]) -> Any:
            params = {"messages": messages, **common_params}
            return self.completion_fn(**params)
        
        return batch_process(messages_list, process_single, max_workers)

    def process_prompts(
        self,
        prompts: List[str],
        max_workers: int = 5,
        **common_params: Any,
    ) -> BatchResult:
        messages_list = [
            [{"role": "user", "content": prompt}]
            for prompt in prompts
        ]
        return self.process_messages(messages_list, max_workers, **common_params)

    async def process_messages_async(
        self,
        messages_list: List[List[Dict[str, str]]],
        max_concurrency: int = 5,
        **common_params: Any,
    ) -> BatchResult:
        async def process_single(messages: List[Dict[str, str]]) -> Any:
            params = {"messages": messages, **common_params}
            if asyncio.iscoroutinefunction(self.completion_fn):
                return await self.completion_fn(**params)
            return self.completion_fn(**params)
        
        return await batch_process_async(messages_list, process_single, max_concurrency)

    async def process_prompts_async(
        self,
        prompts: List[str],
        max_concurrency: int = 5,
        **common_params: Any,
    ) -> BatchResult:
        messages_list = [
            [{"role": "user", "content": prompt}]
            for prompt in prompts
        ]
        return await self.process_messages_async(messages_list, max_concurrency, **common_params)
