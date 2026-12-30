"""First LangChain agent (runs locally with Ollama): reviews a requirement like a QA engineer."""
import os
import re

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()  # reads settings (like MODEL) from the .env file

# Which AI model to use. Taken from .env; falls back to llama3.2 if .env has no MODEL.
MODEL = os.getenv("MODEL", "ollama:llama3.2")

# The requirement (user story) we want the agent to review.
STORY = """As a user, I want to reset my password quickly.
The system should send a reset link and it should expire after some time."""


# TOOL: a plain Python function the AI is allowed to ask us to run.
# Purpose: find vague words that make a requirement hard to test ("quickly", "some", ...).
# How it works:
#   - @tool turns this function into a tool the AI can call.
#   - The docstring below is sent to the AI as the tool's description, so the AI
#     knows when to use it. (That's why it's kept short and clear.)
#   - The AI decides what text to pass in as `requirement`.
#   - We check each word in the `vague` list; \b means "whole word only", so
#     "some" matches "some time" but not "something".
#   - Returns the words found, e.g. "quickly, some, should", or "none".
#     This return value is what you see printed as the "Tool Message".
@tool
def find_vague_words(requirement: str) -> str:
    """Find vague, untestable words in a requirement."""
    vague = ["quickly", "fast", "easy", "some", "appropriate", "user-friendly", "should"]
    found = [w for w in vague if re.search(rf"\b{w}\b", requirement, re.IGNORECASE)]
    return ", ".join(found) or "none"


# BUILD THE AGENT: like opening a new chat window with instructions already loaded.
# Purpose: combine the three things an agent needs:
#   1. model         - the AI "brain" (e.g. ollama:llama3.2) that reads and writes text
#   2. tools         - the Python functions the AI may call (here: find_vague_words)
#   3. system_prompt - hidden instructions sent before every message: the AI's role
#                      (senior QA analyst) and the steps it must follow
# Returns a ready-to-use agent; nothing is sent to the AI until .invoke() is called.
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


# MAIN: runs only when you start this file directly (python first_agent.py),
# not when another file imports it (e.g. a test that imports find_vague_words).
if __name__ == "__main__":
    # Build the agent and send STORY as a "user" message (like typing it into chat
    # and pressing Send). invoke() waits while the agent loops:
    #   AI reads story -> asks for find_vague_words -> we run it -> AI writes final review.
    # `result["messages"]` holds the whole conversation: Human, AI tool call, Tool, final AI.
    result = build_agent().invoke({"messages": [{"role": "user", "content": STORY}]})

    # Print every step so you can see the agent loop (useful for testing it)
    for message in result["messages"]:
        message.pretty_print()
