import pandas as pd
import numpy as np
import json
import openai
from typing import Dict, List, Any, Tuple
import re
from config import OPENAI_API_KEY

class IntelligentDataParser:
    def __init__(self):
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
        else:
            print("Warning: OpenAI API key not found. Some features may not work.")
    
    def parse_data(self, data_source: str, file_type: str = None) -> Dict[str, Any]:
        """
        Intelligently parse data using LLM to identify structure and meaning
        """
        try:
            # Load data based on file type
            if file_type == 'csv' or data_source.endswith('.csv'):
                df = pd.read_csv(data_source)
            elif file_type == 'excel' or data_source.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(data_source)
            elif file_type == 'json' or data_source.endswith('.json'):
                with open(data_source, 'r') as f:
                    json_data = json.load(f)
                df = pd.json_normalize(json_data)
            else:
                # Try to auto-detect
                df = self._auto_detect_and_load(data_source)
            
            # Use LLM to analyze data structure
            analysis = self._analyze_with_llm(df)
            
            return {
                'dataframe': df,
                'analysis': analysis,
                'columns': list(df.columns),
                'shape': df.shape,
                'dtypes': df.dtypes.to_dict(),
                'sample_data': df.head().to_dict('records')
            }
            
        except Exception as e:
            return {'error': f"Failed to parse data: {str(e)}"}
    
    def _auto_detect_and_load(self, data_source: str) -> pd.DataFrame:
        """Auto-detect file type and load data"""
        if data_source.endswith('.csv'):
            return pd.read_csv(data_source)
        elif data_source.endswith(('.xlsx', '.xls')):
            return pd.read_excel(data_source)
        elif data_source.endswith('.json'):
            with open(data_source, 'r') as f:
                json_data = json.load(f)
            return pd.json_normalize(json_data)
        else:
            # Try CSV as default
            return pd.read_csv(data_source)
    
    def _analyze_with_llm(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Use LLM to analyze data structure and provide insights"""
        if not OPENAI_API_KEY:
            return self._fallback_analysis(df)
        
        try:
            # Prepare data summary for LLM
            data_summary = {
                'columns': list(df.columns),
                'dtypes': df.dtypes.to_dict(),
                'shape': df.shape,
                'sample_rows': df.head(3).to_dict('records'),
                'null_counts': df.isnull().sum().to_dict(),
                'numeric_summary': df.describe().to_dict() if len(df.select_dtypes(include=[np.number]).columns) > 0 else {}
            }
            
            prompt = f"""
            Analyze this dataset and provide insights:
            
            Dataset Summary:
            {json.dumps(data_summary, indent=2, default=str)}
            
            Please provide:
            1. Data type classification (categorical, numerical, temporal, etc.)
            2. Potential relationships between columns
            3. Recommended visualization types for each column
            4. Data quality assessment
            5. Suggested analysis questions
            6. Key insights about the data structure
            
            Respond in JSON format with the following structure:
            {{
                "data_types": {{"column_name": "type"}},
                "relationships": ["relationship_description"],
                "visualization_recommendations": {{"column_name": ["chart_type"]}},
                "data_quality": {{"issues": [], "strengths": []}},
                "analysis_questions": ["question1", "question2"],
                "insights": ["insight1", "insight2"]
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
                temperature=0.3
            )
            
            analysis_text = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                return json.loads(analysis_text)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "raw_analysis": analysis_text,
                    "data_types": self._infer_data_types(df),
                    "visualization_recommendations": self._recommend_visualizations(df)
                }
                
        except Exception as e:
            print(f"LLM analysis failed: {e}")
            return self._fallback_analysis(df)
    
    def _fallback_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Fallback analysis when LLM is not available"""
        return {
            "data_types": self._infer_data_types(df),
            "visualization_recommendations": self._recommend_visualizations(df),
            "data_quality": {
                "issues": ["Missing values" if df.isnull().sum().sum() > 0 else "No missing values"],
                "strengths": ["Complete data" if df.isnull().sum().sum() == 0 else "Some missing data"]
            },
            "analysis_questions": [
                "What are the main trends in the data?",
                "Are there any correlations between variables?",
                "What are the key patterns or outliers?"
            ],
            "insights": [
                f"Dataset has {df.shape[0]} rows and {df.shape[1]} columns",
                f"Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}",
                f"Categorical columns: {len(df.select_dtypes(include=['object']).columns)}"
            ]
        }
    
    def _infer_data_types(self, df: pd.DataFrame) -> Dict[str, str]:
        """Infer data types for each column"""
        data_types = {}
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                data_types[col] = 'numerical'
            elif df[col].dtype == 'object':
                # Check if it's actually a date
                if self._is_date_column(df[col]):
                    data_types[col] = 'temporal'
                else:
                    data_types[col] = 'categorical'
            elif 'datetime' in str(df[col].dtype):
                data_types[col] = 'temporal'
            else:
                data_types[col] = 'other'
        return data_types
    
    def _is_date_column(self, series: pd.Series) -> bool:
        """Check if a column contains date-like data"""
        try:
            pd.to_datetime(series.dropna().head(10))
            return True
        except:
            return False
    
    def _recommend_visualizations(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Recommend visualization types for each column"""
        recommendations = {}
        data_types = self._infer_data_types(df)
        
        for col, dtype in data_types.items():
            if dtype == 'numerical':
                recommendations[col] = ['histogram', 'box_plot', 'scatter']
            elif dtype == 'categorical':
                recommendations[col] = ['bar_chart', 'pie_chart']
            elif dtype == 'temporal':
                recommendations[col] = ['line_chart', 'time_series']
            else:
                recommendations[col] = ['bar_chart']
        
        return recommendations
