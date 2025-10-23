import pytest
from src.streaming import (
    StreamChunk,
    StreamAccumulator,
    parse_sse_line,
    parse_openai_stream_chunk,
    collect_stream
)


class TestStreamChunk:
    def test_chunk_creation(self):
        chunk = StreamChunk(content="Hello", finish_reason=None)
        assert chunk.content == "Hello"
        assert not chunk.is_final()

    def test_final_chunk(self):
        chunk = StreamChunk(content="", finish_reason="stop")
        assert chunk.is_final()

    def test_chunk_str(self):
        chunk = StreamChunk(content="Hello")
        assert str(chunk) == "Hello"


class TestStreamAccumulator:
    def test_accumulate_chunks(self):
        accumulator = StreamAccumulator()
        
        accumulator.add_chunk(StreamChunk(content="Hello"))
        accumulator.add_chunk(StreamChunk(content=" "))
        accumulator.add_chunk(StreamChunk(content="World"))
        accumulator.add_chunk(StreamChunk(finish_reason="stop"))
        
        assert accumulator.content == "Hello World"
        assert accumulator.finish_reason == "stop"
        assert len(accumulator.chunks) == 4

    def test_get_complete_response(self):
        accumulator = StreamAccumulator()
        accumulator.add_chunk(StreamChunk(content="Test"))
        accumulator.add_chunk(StreamChunk(finish_reason="stop"))
        
        response = accumulator.get_complete_response()
        assert response["content"] == "Test"
        assert response["finish_reason"] == "stop"
        assert response["chunks"] == 2


class TestSSEParsing:
    def test_parse_sse_data_line(self):
        line = 'data: {"test": "value"}'
        result = parse_sse_line(line)
        assert result == {"test": "value"}

    def test_parse_sse_done(self):
        line = "data: [DONE]"
        result = parse_sse_line(line)
        assert result == {"done": True}

    def test_parse_sse_comment(self):
        line = ": this is a comment"
        result = parse_sse_line(line)
        assert result is None

    def test_parse_sse_empty_line(self):
        result = parse_sse_line("")
        assert result is None


class TestOpenAIStreamChunkParsing:
    def test_parse_content_chunk(self):
        data = {
            "choices": [{
                "delta": {"content": "Hello"},
                "finish_reason": None
            }]
        }
        chunk = parse_openai_stream_chunk(data)
        assert chunk.content == "Hello"
        assert chunk.finish_reason is None

    def test_parse_final_chunk(self):
        data = {
            "choices": [{
                "delta": {},
                "finish_reason": "stop"
            }]
        }
        chunk = parse_openai_stream_chunk(data)
        assert chunk.finish_reason == "stop"

    def test_parse_done_chunk(self):
        data = {"done": True}
        chunk = parse_openai_stream_chunk(data)
        assert chunk.finish_reason == "stop"


class TestCollectStream:
    def test_collect_stream(self):
        def mock_stream():
            yield StreamChunk(content="Hello")
            yield StreamChunk(content=" ")
            yield StreamChunk(content="World")
            yield StreamChunk(finish_reason="stop")
        
        result = collect_stream(mock_stream())
        assert result["content"] == "Hello World"
        assert result["finish_reason"] == "stop"
        assert result["chunks"] == 4
