import argparse
import os
from src.utils.file_io import read_yaml
from src.orchestration.orchestrator import Orchestrator
from src.utils.logger import setup_logger

logger = setup_logger("main")

def main():
    parser = argparse.ArgumentParser(description="Kasparro Agentic FB Analyst")
    parser.add_argument("--query", type=str, default="Why did ROAS drop in the last 7 days?", help="User query to analyze")
    args = parser.parse_args()

    # Load Config
    try:
        config = read_yaml("config/config.yaml")
    except FileNotFoundError:
        logger.error("Config file not found at config/config.yaml")
        return

    # Initialize Orchestrator
    orchestrator = Orchestrator(config)
    
    # Run
    try:
        orchestrator.run(args.query)
        print("\nAnalysis Complete. Check 'reports/' for details.")
    except Exception as e:
        logger.error(f"Execution failed: {e}")
        print(f"\nExecution failed. Check logs for details.")

if __name__ == "__main__":
    main()
