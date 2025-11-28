import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.llm_client import LLMClient
from src.utils.file_io import read_text
from src.utils.logger import setup_logger

logger = setup_logger("evaluator_agent")

class EvaluatorAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(name="EvaluatorAgent", config=config)
        self.llm = LLMClient(
            provider=config['llm']['provider'],
            model_name=config['llm']['model_name']
        )
        self.prompt_template = read_text("prompts/evaluator_prompt.md")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # input_data expects {'hypothesis': ..., 'data_summary': ...}
        hypothesis = input_data.get('hypothesis')
        data_summary = input_data.get('data_summary')
        
        logger.info("Evaluating hypothesis")
        
        prompt_input = f"Hypothesis:\n{json.dumps(hypothesis, indent=2)}\n\nData Summaries:\n{json.dumps(data_summary, indent=2)}"
        
        try:
            response = self.llm.generate_completion(
                system_prompt=self.prompt_template,
                user_prompt=prompt_input
            )
            
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].strip()
                
            evaluation = json.loads(response)
            logger.info(f"Evaluation result: {evaluation.get('is_valid')} (Confidence: {evaluation.get('confidence_score')})")
            return evaluation
        except Exception as e:
            logger.error(f"Error evaluating hypothesis: {e}")
            logger.error(f"Raw Response: {response}")
            return {"is_valid": False, "confidence_score": 0.0, "reasoning": f"Error: {str(e)}"}
