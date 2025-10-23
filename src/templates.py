from typing import Dict, List, Any, Optional
from string import Template


class PromptTemplate:
    def __init__(self, template: str, variables: Optional[List[str]] = None):
        self.template = template
        self.variables = variables or []
        self._string_template = Template(template)

    def format(self, **kwargs: Any) -> str:
        if self.variables:
            missing = set(self.variables) - set(kwargs.keys())
            if missing:
                raise ValueError(f"Missing required variables: {missing}")
        
        return self._string_template.safe_substitute(**kwargs)

    def __call__(self, **kwargs: Any) -> str:
        return self.format(**kwargs)


class ChatPromptTemplate:
    def __init__(self, messages: List[Dict[str, str]]):
        self.messages = messages
        self.templates = {
            i: PromptTemplate(msg["content"])
            for i, msg in enumerate(messages)
        }

    def format(self, **kwargs: Any) -> List[Dict[str, str]]:
        formatted_messages = []
        for i, msg in enumerate(self.messages):
            formatted_content = self.templates[i].format(**kwargs)
            formatted_messages.append({
                "role": msg["role"],
                "content": formatted_content
            })
        return formatted_messages

    def __call__(self, **kwargs: Any) -> List[Dict[str, str]]:
        return self.format(**kwargs)


class MessageBuilder:
    def __init__(self):
        self.messages: List[Dict[str, str]] = []

    def system(self, content: str) -> "MessageBuilder":
        self.messages.append({"role": "system", "content": content})
        return self

    def user(self, content: str) -> "MessageBuilder":
        self.messages.append({"role": "user", "content": content})
        return self

    def assistant(self, content: str) -> "MessageBuilder":
        self.messages.append({"role": "assistant", "content": content})
        return self

    def build(self) -> List[Dict[str, str]]:
        return self.messages.copy()

    def clear(self) -> "MessageBuilder":
        self.messages = []
        return self


COMMON_TEMPLATES = {
    "simple_instruction": PromptTemplate(
        "You are a helpful assistant. $instruction",
        variables=["instruction"]
    ),
    "question_answer": PromptTemplate(
        "Question: $question\n\nAnswer:",
        variables=["question"]
    ),
    "context_question": PromptTemplate(
        "Context: $context\n\nQuestion: $question\n\nAnswer:",
        variables=["context", "question"]
    ),
    "chat_with_history": ChatPromptTemplate([
        {"role": "system", "content": "$system_prompt"},
        {"role": "user", "content": "$user_message"}
    ]),
}


def create_chat_messages(
    system_prompt: Optional[str] = None,
    user_message: Optional[str] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> List[Dict[str, str]]:
    messages = []
    
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    if history:
        messages.extend(history)
    
    if user_message:
        messages.append({"role": "user", "content": user_message})
    
    return messages
