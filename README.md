# First QA Agent

A small AI agent that reviews a user story the way a senior QA analyst would. It finds vague words, lists ambiguities, writes questions for the product owner, and suggests 5 test scenarios.

It runs fully on your machine using [LangChain](https://python.langchain.com/) and a local [Ollama](https://ollama.com/) model. No API key or internet connection is needed.

## How it works

An **agent** is a language model in a loop that can decide to call **tools**, which are ordinary Python functions. The model reads the task, chooses whether to call a tool, reads the tool's result, and repeats until it can give a final answer.

```mermaid
flowchart TD
    A([python first_agent.py]) --> B[load_dotenv reads .env<br/>MODEL = ollama:llama3.2]
    B --> C[build_agent creates the agent<br/>model + tools + system prompt]
    C --> D[invoke: send STORY<br/>as a Human Message]
    D --> E{LLM thinks:<br/>do I need a tool?}
    E -- "Yes (system prompt says:<br/>check vague words first)" --> F[AI Message with a Tool Call<br/>find_vague_words requirement=...]
    F --> G[Python runs find_vague_words<br/>regex search for vague words]
    G --> H[Tool Message<br/>'some, should']
    H --> E
    E -- "No, I have enough info" --> I[Final AI Message<br/>ambiguities, PO questions,<br/>5 test scenarios]
    I --> J[Loop over result messages<br/>and pretty_print each one]
    J --> K([Process finished with exit code 0])
```

### Who does what

```mermaid
sequenceDiagram
    participant You as first_agent.py
    participant Agent as LangChain agent loop
    participant LLM as Ollama (llama3.2)
    participant Tool as find_vague_words()

    You->>Agent: invoke(STORY)
    Agent->>LLM: system prompt + story + tool description
    LLM-->>Agent: "Call find_vague_words(requirement=...)"
    Agent->>Tool: run the Python function
    Tool-->>Agent: "some, should"
    Agent->>LLM: here is the tool result
    LLM-->>Agent: final answer (ambiguities, questions, scenarios)
    Agent-->>You: all messages
    You->>You: pretty_print each message
```

## The code, piece by piece

| Part of `first_agent.py` | What it does |
|---|---|
| `load_dotenv()` and `MODEL` | Reads `.env` so you can switch models without editing code. |
| `STORY` | The requirement (user story) being reviewed. |
| `@tool find_vague_words` | A normal Python function. `@tool` turns it into a tool the LLM can call. The docstring tells the LLM what the tool is for. |
| `build_agent()` | Creates the agent from the model, the list of tools, and the system prompt (the agent's role and instructions). |
| `.invoke({...})` | Starts the loop with your story as the first message. |
| `for message in result["messages"]` | Prints every step so you can see how the agent reasoned. |

## Reading the output

Each block in the console output is one message in the conversation:

| Block | Meaning |
|---|---|
| **Human Message** | The input: your `STORY`. |
| **Ai Message** with *Tool Calls* | The LLM chose to call `find_vague_words` and decided what text to pass to it (`Args`). The LLM wrote this request, but Python runs the function. |
| **Tool Message** | What the Python function returned: `some, should`. |
| **Ai Message** (final) | The LLM's answer, written using the story plus the tool result. |
| `exit code 0` | The script finished without errors. |

## What to watch for (QA notes)

LLM output is not deterministic, so each run can differ. Review it the way you would review a junior tester's work:

- **Incomplete tool input:** the model may pass only part of the story to the tool (for example, only the second sentence), which misses `quickly`. A larger model usually follows instructions better.
- **Wrong expected results:** a "negative test" may say the user *can* reset with an expired link. The correct expected result is that they *cannot*.
- **Invented details:** numbers like "24 hours" or "10 minutes" are the model's guesses, not requirements.

## Setup and run

```powershell
# 1. Install Ollama and pull a model
ollama pull llama3.2

# 2. Create the virtual environment and install packages
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install langchain langchain-ollama python-dotenv

# 3. Create .env containing this line
#    MODEL=ollama:llama3.2

# 4. Run
python first_agent.py
```

## Ideas to try next

- Change `STORY` to your own requirement.
- Add more words to the `vague` list.
- Add a second tool, such as `check_acceptance_criteria`, and watch the agent decide when to use it.
- Try a stronger model (`ollama pull qwen3`) and compare the results.
