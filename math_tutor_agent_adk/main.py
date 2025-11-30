import logging
import os

import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)
from agent import create_agent
from agent_executor import MathTutorAgentExecutor
from dotenv import load_dotenv
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MissingAPIKeyError(Exception):
    """Exception for missing API key."""

    pass


def main():
    """Starts the agent server."""
    host = "localhost"
    port = 10001
    try:
        if not os.getenv("GEMINI_API_KEY"):
            raise MissingAPIKeyError(
                "GEMINI_API_KEY environment variable not set and GEMINI_API_KEY is not TRUE."
            )

        capabilities = AgentCapabilities(streaming=True, push_notifications=True)
        skills = [
            AgentSkill(
                id="solve_linear_equation",
                name="Solve Linear Equation",
                description="Solves linear equations of the form b*x + c = 0.",
                tags=["linear equation", "algebra", "math"],
                examples=["Solve 2x + 3 = 0", "Find x in 5x - 10 = 0"],
            ),
            AgentSkill(
                id="solve_quadratic_equation",
                name="Solve Quadratic Equation",
                description="Solves quadratic equations of the form a*x^2 + b*x + c = 0.",
                tags=["quadratic equation", "algebra", "math"],
                examples=["Solve x^2 - 5x + 6 = 0",
                          "Find x in 2x^2 + 3x - 2 = 0"],
            ),
        ]
        agent_card = AgentCard(
            name="Math Tutor Agent",
            description="An AI agent that helps users solve linear and quadratic equations step-by-step.",
            url=f"http://{host}:{port}/",
            version="1.0.0",
            defaultInputModes=["text/plain"],
            defaultOutputModes=["text/plain"],
            capabilities=capabilities,
            skills=skills,
        )

        adk_agent = create_agent()
        runner = Runner(
            app_name=adk_agent.name,
            agent=adk_agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )
        agent_executor = MathTutorAgentExecutor(runner)

        request_handler = DefaultRequestHandler(
            agent_executor=agent_executor,
            task_store=InMemoryTaskStore(),
        )
        server = A2AStarletteApplication(
            agent_card=agent_card, http_handler=request_handler
        )

        uvicorn.run(server.build(), host=host, port=port)
    except MissingAPIKeyError as e:
        logger.error(f"Error: {e}")
        exit(1)
    except Exception as e:
        logger.error(f"An error occurred during server startup: {e}")
        exit(1)


if __name__ == "__main__":
    main()
