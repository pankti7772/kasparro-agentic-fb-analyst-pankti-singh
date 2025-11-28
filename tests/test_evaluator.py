import pytest
from unittest.mock import MagicMock, patch
from src.agents.evaluator import EvaluatorAgent

@pytest.fixture
def mock_config():
    return {
        "llm": {
            "provider": "gemini",
            "model_name": "gemini-1.5-pro"
        }
    }

@patch('src.agents.evaluator.LLMClient')
def test_evaluator_run(mock_llm_class, mock_config):
    # Setup Mock
    mock_llm_instance = MagicMock()
    mock_llm_class.return_value = mock_llm_instance
    
    # Mock Response
    mock_response = '''
    ```json
    {
        "is_valid": true,
        "confidence_score": 0.9,
        "reasoning": "Data supports the hypothesis."
    }
    ```
    '''
    # Mocking generate_completion which now calls Gemini
    mock_llm_instance.generate_completion.return_value = mock_response
    
    # Initialize Agent
    agent = EvaluatorAgent(mock_config)
    
    # Input Data
    hypothesis = {"hypothesis": "ROAS dropped due to CTR drop."}
    data_summary = {"changes": {"ctr": "-20%"}}
    
    # Run
    result = agent.run({'hypothesis': hypothesis, 'data_summary': data_summary})
    
    # Assertions
    assert result['is_valid'] is True
    assert result['confidence_score'] == 0.9
    assert result['reasoning'] == "Data supports the hypothesis."
