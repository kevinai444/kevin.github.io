#!/usr/bin/env python3

from src import (
    create_client,
    PromptTemplate,
    MessageBuilder,
    create_chat_messages,
)


def example_basic_usage():
    print("=== Basic Usage Example ===\n")
    
    client = create_client(
        provider="openai",
        api_key="your-api-key-here",
        model="gpt-3.5-turbo"
    )
    
    messages = [{"role": "user", "content": "What is 2+2?"}]
    
    print("Note: This is a demonstration. Replace 'your-api-key-here' with a real API key to run.")
    print(f"Messages: {messages}\n")


def example_streaming():
    print("=== Streaming Example ===\n")
    
    client = create_client(
        provider="openai",
        api_key="your-api-key-here",
        model="gpt-3.5-turbo"
    )
    
    print("Streaming response for: 'Write a short story'")
    print("Note: This is a demonstration. Replace 'your-api-key-here' with a real API key to run.\n")


def example_batch_processing():
    print("=== Batch Processing Example ===\n")
    
    client = create_client(
        provider="openai",
        api_key="your-api-key-here",
        model="gpt-3.5-turbo"
    )
    
    batch_helper = client.get_batch_helper()
    
    prompts = [
        "What is 2+2?",
        "What is the capital of France?",
        "Who wrote Romeo and Juliet?"
    ]
    
    print(f"Processing {len(prompts)} prompts in batch:")
    for i, prompt in enumerate(prompts, 1):
        print(f"  {i}. {prompt}")
    print("\nNote: This is a demonstration. Replace 'your-api-key-here' with a real API key to run.\n")


def example_templates():
    print("=== Template Examples ===\n")
    
    template = PromptTemplate(
        "Translate '$text' to $language",
        variables=["text", "language"]
    )
    
    result = template.format(text="Hello, world!", language="Spanish")
    print(f"Template result: {result}\n")
    
    builder = MessageBuilder()
    messages = (builder
        .system("You are a helpful translator")
        .user("Translate 'Hello' to French")
        .assistant("Bonjour")
        .user("Now translate 'Goodbye'")
        .build())
    
    print("Message builder result:")
    for msg in messages:
        print(f"  {msg['role']}: {msg['content']}")
    print()
    
    chat_messages = create_chat_messages(
        system_prompt="You are a math tutor",
        user_message="What is calculus?"
    )
    
    print("Chat messages helper result:")
    for msg in chat_messages:
        print(f"  {msg['role']}: {msg['content']}")
    print()


def example_providers():
    print("=== Multiple Provider Examples ===\n")
    
    providers = [
        ("openai", "gpt-4", "https://api.openai.com/v1"),
        ("openrouter", "anthropic/claude-3-opus", "https://openrouter.ai/api/v1"),
        ("claude", "claude-3-opus-20240229", "https://api.anthropic.com/v1"),
        ("gemini", "gemini-pro", "https://generativelanguage.googleapis.com/v1beta"),
        ("glm", "4", "https://open.bigmodel.cn/api/paas/v4"),
    ]
    
    for provider, model, base_url in providers:
        print(f"Provider: {provider}")
        print(f"  Model: {model}")
        print(f"  Base URL: {base_url}")
        print(f"  Usage: create_client(provider='{provider}', api_key='...', model='{model}')")
        print()


def example_error_handling():
    print("=== Error Handling Example ===\n")
    
    code_example = '''
from src import (
    create_client,
    RateLimitError,
    AuthenticationError,
    TimeoutError,
    APIError
)

client = create_client(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

try:
    response = client.complete(
        messages=[{"role": "user", "content": "Hello"}]
    )
except RateLimitError as e:
    print(f"Rate limit hit: {e}")
except AuthenticationError as e:
    print(f"Authentication failed: {e}")
except TimeoutError as e:
    print(f"Request timed out: {e}")
except APIError as e:
    print(f"API error occurred: {e}")
'''
    
    print("Example error handling code:")
    print(code_example)


def main():
    examples = [
        example_basic_usage,
        example_streaming,
        example_batch_processing,
        example_templates,
        example_providers,
        example_error_handling,
    ]
    
    for example in examples:
        example()
        print("-" * 60)
        print()


if __name__ == "__main__":
    main()
