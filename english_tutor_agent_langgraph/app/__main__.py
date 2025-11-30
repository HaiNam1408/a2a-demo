import logging
import os
import sys

import httpx
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore, InMemoryPushNotificationConfigStore, BasePushNotificationSender
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)
from app.agent import EnglishTutorAgent
from app.agent_executor import EnglishTutorAgentExecutor
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MissingAPIKeyError(Exception):
    """Exception for missing API key."""


def main():
    """Starts English Tutor Agent server."""
    host = "localhost"
    port = 10002
    try:
        if not os.getenv("GEMINI_API_KEY"):
            raise MissingAPIKeyError("GEMINI_API_KEY environment variable not set.")

        capabilities = AgentCapabilities(streaming=True, push_notifications=True)
        skills = [
            AgentSkill(
                id="check_grammar",
                name="Grammar Checker",
                description="Checks English sentences for grammar errors",
                tags=["grammar", "english", "learning"],
                examples=["Check this sentence: i dont like apples"],
            ),
            AgentSkill(
                id="explain_vocabulary",
                name="Vocabulary Explainer",
                description="Explains English words with definitions and examples",
                tags=["vocabulary", "english", "learning"],
                examples=["What does 'happy' mean?"],
            ),
            AgentSkill(
                id="correct_sentence",
                name="Sentence Corrector",
                description="Corrects mistakes in English sentences",
                tags=["correction", "english", "learning"],
                examples=["Correct this: i want a apple"],
            ),
        ]
        agent_card = AgentCard(
            name="English Tutor Agent",
            description="An AI assistant that helps students learn English through grammar checking, vocabulary explanations, and sentence corrections",
            url=f"http://{host}:{port}/",
            version="1.0.0",
            defaultInputModes=EnglishTutorAgent.SUPPORTED_CONTENT_TYPES,
            defaultOutputModes=EnglishTutorAgent.SUPPORTED_CONTENT_TYPES,
            capabilities=capabilities,
            skills=skills,
        )

        httpx_client = httpx.AsyncClient()
        push_notification_config_store = InMemoryPushNotificationConfigStore()
        push_notification_sender = BasePushNotificationSender(httpx_client,
                        config_store=push_notification_config_store)
        
        request_handler = DefaultRequestHandler(
            agent_executor=EnglishTutorAgentExecutor(),
            task_store=InMemoryTaskStore(),
            push_config_store=push_notification_config_store,
            push_sender=push_notification_sender
        )
        
        logger.info(f"Creating A2A Starlette Application with agent_card: {agent_card.name}")
        server = A2AStarletteApplication(
            agent_card=agent_card, http_handler=request_handler
        )
        
        built_app = server.build()
        logger.info(f"Server routes: {[r.path for r in built_app.routes]}")

        uvicorn.run(built_app, host=host, port=port)

    except MissingAPIKeyError as e:
        logger.error(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"An error occurred during server startup: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
