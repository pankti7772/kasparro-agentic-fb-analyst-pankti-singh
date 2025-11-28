import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List
from src.agents.base_agent import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger("data_agent")

class DataAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(name="DataAgent", config=config)
        self.data_path = config['data']['raw_data_path']
        self.df = self._load_data()

    def _load_data(self) -> pd.DataFrame:
        try:
            df = pd.read_csv(self.data_path)
            df['date'] = pd.to_datetime(df['date'])
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {'query_type': 'comparison', 'target_date': '2025-11-29'}
        """
        query_type = input_data.get('query_type', 'comparison')
        target_date_str = input_data.get('target_date')
        
        if not target_date_str:
            # Default to max date in data if not provided
            target_date = self.df['date'].max()
        else:
            target_date = pd.to_datetime(target_date_str)

        if query_type == 'comparison':
            return self._get_weekly_comparison(target_date)
        else:
            return {"error": "Unsupported query type"}

    def _get_weekly_comparison(self, target_date: datetime) -> Dict[str, Any]:
        # Last 7 days (inclusive of target_date? Usually exclusive or inclusive depending on def. Let's say inclusive)
        # Actually, "last 7 days" usually means [target_date - 6, target_date]
        
        end_date_current = target_date
        start_date_current = end_date_current - timedelta(days=6)
        
        end_date_prev = start_date_current - timedelta(days=1)
        start_date_prev = end_date_prev - timedelta(days=6)
        
        current_period = self.df[(self.df['date'] >= start_date_current) & (self.df['date'] <= end_date_current)]
        prev_period = self.df[(self.df['date'] >= start_date_prev) & (self.df['date'] <= end_date_prev)]
        
        summary = {
            "current_period": {
                "start": start_date_current.strftime('%Y-%m-%d'),
                "end": end_date_current.strftime('%Y-%m-%d'),
                "metrics": self._calculate_metrics(current_period)
            },
            "previous_period": {
                "start": start_date_prev.strftime('%Y-%m-%d'),
                "end": end_date_prev.strftime('%Y-%m-%d'),
                "metrics": self._calculate_metrics(prev_period)
            }
        }
        
        # Calculate drops/changes
        summary['changes'] = self._calculate_changes(summary['current_period']['metrics'], summary['previous_period']['metrics'])
        
        # Breakdown by AdSet/Creative for deeper insight
        summary['breakdowns'] = self._get_breakdowns(current_period, prev_period)
        
        return summary

    def _calculate_metrics(self, df: pd.DataFrame) -> Dict[str, float]:
        if df.empty:
            return {"spend": 0, "impressions": 0, "clicks": 0, "purchases": 0, "revenue": 0, "ctr": 0, "roas": 0, "cpc": 0, "cpm": 0}
            
        spend = df['spend'].sum()
        impressions = df['impressions'].sum()
        clicks = df['clicks'].sum()
        purchases = df['purchases'].sum()
        revenue = df['revenue'].sum()
        
        ctr = (clicks / impressions * 100) if impressions > 0 else 0
        roas = (revenue / spend) if spend > 0 else 0
        cpc = (spend / clicks) if clicks > 0 else 0
        cpm = (spend / impressions * 1000) if impressions > 0 else 0
        
        return {
            "spend": round(spend, 2),
            "impressions": int(impressions),
            "clicks": int(clicks),
            "purchases": int(purchases),
            "revenue": round(revenue, 2),
            "ctr": round(ctr, 2),
            "roas": round(roas, 2),
            "cpc": round(cpc, 2),
            "cpm": round(cpm, 2)
        }

    def _calculate_changes(self, current: Dict[str, float], previous: Dict[str, float]) -> Dict[str, str]:
        changes = {}
        for key, val in current.items():
            prev_val = previous.get(key, 0)
            if prev_val == 0:
                changes[key] = "N/A"
            else:
                pct_change = ((val - prev_val) / prev_val) * 100
                changes[key] = f"{pct_change:.2f}%"
        return changes

    def _get_breakdowns(self, current_df: pd.DataFrame, prev_df: pd.DataFrame) -> Dict[str, Any]:
        # Breakdown by AdSet and Creative to help Insight Agent
        breakdowns = {}
        
        for dim in ['adset_name', 'creative_type', 'audience_type']:
            curr_grp = current_df.groupby(dim).apply(self._calculate_metrics).to_dict()
            prev_grp = prev_df.groupby(dim).apply(self._calculate_metrics).to_dict()
            breakdowns[dim] = {"current": curr_grp, "previous": prev_grp}
            
        return breakdowns
