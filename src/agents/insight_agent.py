import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.llm_client import LLMClient
from src.utils.file_io import read_text
from src.utils.logger import setup_logger

logger = setup_logger("insight_agent")

class InsightAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(name="InsightAgent", config=config)
        self.llm = LLMClient(
            provider=config['llm']['provider'],
            model_name=config['llm']['model_name']
        )
        self.prompt_template = read_text("prompts/insight_prompt.md")

    def run(self, data_summary: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Generating insights from data summary")
        
        data_str = json.dumps(data_summary, indent=2)
        
        try:
            response = self.llm.generate_completion(
                system_prompt=self.prompt_template,
                user_prompt=f"Data Summaries:\n{data_str}"
            )
            
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].strip()
                
            hypothesis = json.loads(response)
            logger.info(f"Hypothesis generated: {hypothesis.get('hypothesis')}")
            return hypothesis
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            logger.error(f"Raw Response: {response}")
            return {
                "hypothesis": "Error generating hypothesis",
                "observation": "N/A",
                "primary_driver": "N/A"
            }
