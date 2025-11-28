import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.llm_client import LLMClient
from src.utils.file_io import read_text
from src.utils.logger import setup_logger

logger = setup_logger("creative_generator")

class CreativeGenerator(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(name="CreativeGenerator", config=config)
        self.llm = LLMClient(
            provider=config['llm']['provider'],
            model_name=config['llm']['model_name']
        )
        self.prompt_template = read_text("prompts/creative_prompt.md")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # input_data expects {'failing_copy': ..., 'issue': ...}
        failing_copy = input_data.get('failing_copy', "N/A")
        issue = input_data.get('issue', "General performance drop")
        
        logger.info("Generating creative improvements")
        
        prompt_input = f"Failing Ad Copy:\n{failing_copy}\n\nPerformance Issue:\n{issue}"
        
        try:
            response = self.llm.generate_completion(
                system_prompt=self.prompt_template,
                user_prompt=prompt_input
            )
            
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].strip()
                
            creatives = json.loads(response)
            logger.info("Creative variations generated")
            return creatives
        except Exception as e:
            logger.error(f"Error generating creatives: {e}")
            logger.error(f"Raw Response: {response}")
            return {"variations": []}
