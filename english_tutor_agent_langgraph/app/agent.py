from collections.abc import AsyncIterable
from typing import Any, List, Literal
import re
import requests
import logging
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

memory = MemorySaver()


# Common grammar patterns
GRAMMAR_RULES = {
    r"\ba\s+([aeiouAEIOU])": "Use 'an' before words starting with vowels",
    r"\ban\s+([^aeiouAEIOU])": "Use 'a' before words starting with consonants",
    r"\bdoesn't\s+\w+ed\b": "Don't use past tense after doesn't",
    r"\bdon't\s+\w+s\b": "Use doesn't with third person singular, not don't",
}


class GrammarCheckInput(BaseModel):
    """Input schema for grammar checking."""
    
    sentence: str = Field(
        ...,
        description="The sentence to check for grammar errors."
    )


@tool(args_schema=GrammarCheckInput)
def check_grammar(sentence: str) -> str:
    """Check a sentence for common grammar errors and provide suggestions."""
    issues = []
    
    # Check for basic patterns
    for pattern, message in GRAMMAR_RULES.items():
        if re.search(pattern, sentence, re.IGNORECASE):
            issues.append(message)
    
    # Check capitalization
    if sentence and not sentence[0].isupper():
        issues.append("Sentence should start with a capital letter")
    
    # Check ending punctuation
    if sentence and sentence[-1] not in '.!?':
        issues.append("Sentence should end with proper punctuation (. ! ?)")
    
    if issues:
        return "Grammar issues found:\n" + "\n".join(f"- {issue}" for issue in issues)
    return "The sentence looks grammatically correct!"


class VocabularyInput(BaseModel):
    """Input schema for vocabulary help."""
    
    word: str = Field(
        ...,
        description="The word to explain or find synonyms for."
    )


@tool(args_schema=VocabularyInput)
def explain_vocabulary(word: str) -> str:
    """Provide a simple explanation and example usage of an English word."""
    try:
        # Call Dictionary API
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word.lower()}"
        response = requests.get(url, timeout=20)
        
        if response.status_code == 404:
            return f"Sorry, I couldn't find a definition for '{word}'. Please check the spelling or try another word."
        
        response.raise_for_status()
        data = response.json()
        
        logging.info(f"Dictionary API response: {data}")
        
        if not data or len(data) == 0:
            return f"No definition found for '{word}'."

        return data
        
    except requests.exceptions.Timeout:
        return f"Request timeout while looking up '{word}'. Please try again."
    except requests.exceptions.RequestException as e:
        return f"Error fetching definition for '{word}': Unable to connect to dictionary service."
    except Exception as e:
        return f"An error occurred while looking up '{word}'. Please try again."


class SentenceCorrectionInput(BaseModel):
    """Input schema for sentence correction."""
    
    sentence: str = Field(
        ...,
        description="The sentence to correct."
    )


@tool(args_schema=SentenceCorrectionInput)
def correct_sentence(sentence: str) -> str:
    """Correct common mistakes in an English sentence."""
    corrected = sentence
    changes = []
    
    # Fix a/an
    def fix_article(match):
        changes.append(f"Changed '{match.group(0)}' to 'an {match.group(1)}'")
        return f"an {match.group(1)}"
    corrected = re.sub(r"\ba\s+([aeiouAEIOU]\w*)", fix_article, corrected)
    
    # Capitalize first letter
    if corrected and not corrected[0].isupper():
        corrected = corrected[0].upper() + corrected[1:]
        changes.append("Capitalized first letter")
    
    # Add period if missing
    if corrected and corrected[-1] not in '.!?':
        corrected += "."
        changes.append("Added ending punctuation")
    
    if changes:
        return f"Corrected: {corrected}\n\nChanges made:\n" + "\n".join(f"- {c}" for c in changes)
    return f"Your sentence is already correct: {sentence}"


class ResponseFormat(BaseModel):
    """Respond to the user in this format."""

    status: Literal["input_required", "completed", "error"] = "input_required"
    message: str


class EnglishTutorAgent:
    """EnglishTutorAgent - an AI assistant for learning English."""

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    SYSTEM_INSTRUCTION = (
        "You are an English Tutor AI assistant. "
        "Your purpose is to help students learn English by checking grammar, explaining vocabulary, and correcting sentences. "
        "Use the available tools to:\n"
        "- check_grammar: Check sentences for grammar errors\n"
        "- explain_vocabulary: Explain English words with definitions, examples, and synonyms\n"
        "- correct_sentence: Correct mistakes in English sentences\n"
        "Be encouraging and supportive. Explain errors clearly and provide helpful examples. "
        "If the user asks about topics outside of English learning, politely redirect them to English-related questions. "
        "Set response status to input_required if the user needs to provide more information (like a sentence to check). "
        "Set response status to error if there is an error while processing the request. "
        "Set response status to completed if the request is complete."
    )

    def __init__(self):
        self.model = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
        self.tools = [check_grammar, explain_vocabulary, correct_sentence]

        self.graph = create_react_agent(
            self.model,
            tools=self.tools,
            checkpointer=memory,
            prompt=self.SYSTEM_INSTRUCTION,
            response_format=ResponseFormat,
        )

    def invoke(self, query, context_id):
        config: RunnableConfig = {"configurable": {"thread_id": context_id}}
        self.graph.invoke({"messages": [("user", query)]}, config)
        return self.get_agent_response(config)

    async def stream(self, query, context_id) -> AsyncIterable[dict[str, Any]]:
        inputs = {"messages": [("user", query)]}
        config: RunnableConfig = {"configurable": {"thread_id": context_id}}

        for item in self.graph.stream(inputs, config, stream_mode="values"):
            message = item["messages"][-1]
            if (
                isinstance(message, AIMessage)
                and message.tool_calls
                and len(message.tool_calls) > 0
            ):
                tool_name = message.tool_calls[0].get('name', 'tool')
                yield {
                    "is_task_complete": False,
                    "require_user_input": False,
                    "content": f"Analyzing your English with {tool_name}...",
                }
            elif isinstance(message, ToolMessage):
                yield {
                    "is_task_complete": False,
                    "require_user_input": False,
                    "content": "Processing results...",
                }

        yield self.get_agent_response(config)

    def get_agent_response(self, config):
        current_state = self.graph.get_state(config)
        structured_response = current_state.values.get("structured_response")
        if structured_response and isinstance(structured_response, ResponseFormat):
            if structured_response.status == "input_required":
                return {
                    "is_task_complete": False,
                    "require_user_input": True,
                    "content": structured_response.message,
                }
            if structured_response.status == "error":
                return {
                    "is_task_complete": False,
                    "require_user_input": True,
                    "content": structured_response.message,
                }
            if structured_response.status == "completed":
                return {
                    "is_task_complete": True,
                    "require_user_input": False,
                    "content": structured_response.message,
                }

        return {
            "is_task_complete": False,
            "require_user_input": True,
            "content": (
                "We are unable to process your request at the moment. "
                "Please try again."
            ),
        }
