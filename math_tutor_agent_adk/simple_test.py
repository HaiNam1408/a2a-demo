"""Simple test for Math Tutor Agent without A2A protocol.
This directly calls the ADK agent to verify tools work correctly.
"""
import asyncio
import os
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agent import create_agent

load_dotenv()


async def test_agent():
    """Test the agent directly with sample math problems."""
    
    # Check API key
    if not os.getenv("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY not set in environment")
        return
    
    # Create agent and runner
    agent = create_agent()
    runner = Runner(
        app_name="Math_Tutor_Test",
        agent=agent,
        artifact_service=InMemoryArtifactService(),
        session_service=InMemorySessionService(),
        memory_service=InMemoryMemoryService(),
    )
    
    # Create a session
    session = await runner.session_service.create_session(
        app_name="Math_Tutor_Test",
        user_id="test_user",
        state={},
    )
    
    # Test cases
    test_questions = [
        "Solve 2x + 3 = 0",
        "Solve x^2 - 5x + 6 = 0",
        "Find x in 3x - 9 = 0",
        "Solve 2x^2 + 3x - 2 = 0",
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {question}")
        print('='*60)
        
        # Create user message
        user_message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
        )
        
        # Run the agent
        print("Agent is thinking...")
        async for event in runner.run_async(
            user_id="test_user",
            session_id=session.id,
            new_message=user_message
        ):
            # Print function calls to see tool usage
            if event.get_function_calls():
                print(f"🔧 Calling tools: {[fc.name for fc in event.get_function_calls()]}")
            
            # Print final response
            if event.is_final_response():
                if event.content and event.content.parts:
                    response_text = "\n".join([
                        part.text for part in event.content.parts 
                        if part.text
                    ])
                    print(f"\n✅ Agent Response:\n{response_text}")
                break


if __name__ == "__main__":
    print("Math Tutor Agent - Direct Test")
    print("Testing agent tools without A2A protocol\n")
    asyncio.run(test_agent())
