import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.llm_client import LLMClient
from src.utils.file_io import read_text
from src.utils.logger import setup_logger

logger = setup_logger("planner_agent")

class PlannerAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(name="PlannerAgent", config=config)
        self.llm = LLMClient(
            provider=config['llm']['provider'],
            model_name=config['llm']['model_name']
        )
        self.prompt_template = read_text("prompts/planner_prompt.md")

    def run(self, user_query: str) -> Dict[str, Any]:
        logger.info(f"Planning for query: {user_query}")
        
        try:
            response = self.llm.generate_completion(
                system_prompt=self.prompt_template,
                user_prompt=f"User Query: {user_query}"
            )
            
            # Clean up response if it contains markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].strip()
                
            plan = json.loads(response)
            logger.info("Plan generated successfully")
            return plan
        except Exception as e:
            logger.error(f"Error generating plan: {e}")
            logger.error(f"Raw Response: {response}")
            # Fallback plan for robustness
            return {
                "type": "diagnosis",
                "steps": [
                    {"agent": "data_agent", "action": "get_weekly_comparison", "params": {}},
                    {"agent": "insight_agent", "action": "generate_hypothesis"},
                    {"agent": "evaluator_agent", "action": "validate_hypothesis"},
                    {"agent": "creative_generator", "action": "generate_improvements"}
                ]
            }
