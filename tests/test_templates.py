import pytest
from src import PromptTemplate, ChatPromptTemplate, MessageBuilder, create_chat_messages


class TestPromptTemplate:
    def test_simple_template(self):
        template = PromptTemplate("Hello $name!")
        result = template.format(name="World")
        assert result == "Hello World!"

    def test_template_with_variables(self):
        template = PromptTemplate(
            "Translate $text to $language",
            variables=["text", "language"]
        )
        result = template.format(text="Hello", language="French")
        assert result == "Translate Hello to French"

    def test_template_missing_variable(self):
        template = PromptTemplate(
            "Hello $name",
            variables=["name"]
        )
        with pytest.raises(ValueError):
            template.format()

    def test_template_callable(self):
        template = PromptTemplate("Hello $name!")
        result = template(name="World")
        assert result == "Hello World!"


class TestChatPromptTemplate:
    def test_chat_template(self):
        template = ChatPromptTemplate([
            {"role": "system", "content": "You are a $role"},
            {"role": "user", "content": "$question"}
        ])
        
        messages = template.format(
            role="helper",
            question="What is AI?"
        )
        
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "You are a helper"
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == "What is AI?"


class TestMessageBuilder:
    def test_build_messages(self):
        builder = MessageBuilder()
        messages = (builder
            .system("You are helpful")
            .user("Hello")
            .assistant("Hi there")
            .build())
        
        assert len(messages) == 3
        assert messages[0] == {"role": "system", "content": "You are helpful"}
        assert messages[1] == {"role": "user", "content": "Hello"}
        assert messages[2] == {"role": "assistant", "content": "Hi there"}

    def test_builder_clear(self):
        builder = MessageBuilder()
        builder.user("Hello")
        builder.clear()
        messages = builder.build()
        
        assert len(messages) == 0


class TestChatMessagesHelper:
    def test_create_chat_messages(self):
        messages = create_chat_messages(
            system_prompt="You are helpful",
            user_message="Hello"
        )
        
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"

    def test_create_chat_messages_with_history(self):
        history = [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello"}
        ]
        
        messages = create_chat_messages(
            system_prompt="You are helpful",
            history=history,
            user_message="How are you?"
        )
        
        assert len(messages) == 4
        assert messages[0]["role"] == "system"
        assert messages[1] == history[0]
        assert messages[2] == history[1]
        assert messages[3]["role"] == "user"
