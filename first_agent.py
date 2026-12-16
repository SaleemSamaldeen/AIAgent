"""First LangChain agent (runs locally with Ollama): reviews a requirement like a QA engineer."""
import os
import re

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()  # reads your API key from .env

MODEL = os.getenv("MODEL", "ollama:llama3.2")

STORY = """As a user, I want to reset my password quickly.
The system should send a reset link and it should expire after some time."""


@tool
def find_vague_words(requirement: str) -> str:
    """Find vague, untestable words in a requirement."""
    vague = ["quickly", "fast", "easy", "some", "appropriate", "user-friendly", "should"]
    found = [w for w in vague if re.search(rf"\b{w}\b", requirement, re.IGNORECASE)]
    return ", ".join(found) or "none"


def build_agent(model=MODEL):
    return create_agent(
        model=model,
        tools=[find_vague_words],
        system_prompt=(
            "You are a senior QA analyst. Always check the requirement with "
            "find_vague_words first, passing the FULL requirement text exactly as "
            "given (every sentence, not a summary or a part). Then list the "
            "ambiguities, the questions for the product owner, and 5 test scenarios."
        ),
    )


if __name__ == "__main__":
    result = build_agent().invoke({"messages": [{"role": "user", "content": STORY}]})

    # Print every step so you can see the agent loop (useful for testing it)
    for message in result["messages"]:
        message.pretty_print()