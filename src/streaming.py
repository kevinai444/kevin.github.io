from typing import Iterator, Dict, Any, Optional, Callable
import json


class StreamChunk:
    def __init__(
        self,
        content: Optional[str] = None,
        finish_reason: Optional[str] = None,
        delta: Optional[Dict[str, Any]] = None,
        raw: Optional[Dict[str, Any]] = None,
    ):
        self.content = content
        self.finish_reason = finish_reason
        self.delta = delta or {}
        self.raw = raw or {}

    def is_final(self) -> bool:
        return self.finish_reason is not None

    def __str__(self) -> str:
        return self.content or ""


class StreamAccumulator:
    def __init__(self):
        self.content = ""
        self.chunks: list[StreamChunk] = []
        self.finish_reason: Optional[str] = None

    def add_chunk(self, chunk: StreamChunk) -> None:
        self.chunks.append(chunk)
        if chunk.content:
            self.content += chunk.content
        if chunk.finish_reason:
            self.finish_reason = chunk.finish_reason

    def get_complete_response(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "finish_reason": self.finish_reason,
            "chunks": len(self.chunks),
        }


def parse_sse_line(line: str) -> Optional[Dict[str, Any]]:
    if not line.strip() or line.startswith(":"):
        return None
    
    if line.startswith("data: "):
        data = line[6:]
        if data.strip() == "[DONE]":
            return {"done": True}
        try:
            return json.loads(data)
        except json.JSONDecodeError:
            return None
    
    return None


def parse_openai_stream_chunk(data: Dict[str, Any]) -> StreamChunk:
    if data.get("done"):
        return StreamChunk(finish_reason="stop")
    
    choices = data.get("choices", [])
    if not choices:
        return StreamChunk()
    
    choice = choices[0]
    delta = choice.get("delta", {})
    content = delta.get("content", "")
    finish_reason = choice.get("finish_reason")
    
    return StreamChunk(
        content=content,
        finish_reason=finish_reason,
        delta=delta,
        raw=data,
    )


def stream_openai_format(
    response_iterator: Iterator[bytes],
    chunk_parser: Optional[Callable[[Dict[str, Any]], StreamChunk]] = None,
) -> Iterator[StreamChunk]:
    if chunk_parser is None:
        chunk_parser = parse_openai_stream_chunk
    
    buffer = ""
    for chunk in response_iterator:
        buffer += chunk.decode("utf-8")
        
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            parsed = parse_sse_line(line)
            
            if parsed:
                stream_chunk = chunk_parser(parsed)
                if stream_chunk.content or stream_chunk.finish_reason:
                    yield stream_chunk
                
                if parsed.get("done") or stream_chunk.finish_reason:
                    return


def collect_stream(stream: Iterator[StreamChunk]) -> Dict[str, Any]:
    accumulator = StreamAccumulator()
    for chunk in stream:
        accumulator.add_chunk(chunk)
    return accumulator.get_complete_response()
