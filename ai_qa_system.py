import pandas as pd
import numpy as np
import openai
import json
from typing import Dict, List, Any, Optional
from config import OPENAI_API_KEY

class AIQuestionAnsweringSystem:
    def __init__(self):
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
        else:
            print("Warning: OpenAI API key not found. Q&A features will be limited.")
    
    def answer_question(self, question: str, df: pd.DataFrame, analysis: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Answer questions about the data using AI
        """
        try:
            # Prepare data context
            data_context = self._prepare_data_context(df, analysis)
            
            # Generate answer using LLM
            answer = self._generate_llm_answer(question, data_context, df)
            
            # Try to generate relevant visualizations
            visualizations = self._suggest_visualizations(question, df, analysis)
            
            return {
                'question': question,
                'answer': answer,
                'visualizations': visualizations,
                'data_insights': self._extract_data_insights(question, df)
            }
            
        except Exception as e:
            return {
                'question': question,
                'answer': f"Sorry, I encountered an error while processing your question: {str(e)}",
                'visualizations': [],
                'data_insights': []
            }
    
    def _prepare_data_context(self, df: pd.DataFrame, analysis: Dict[str, Any] = None) -> str:
        """Prepare context about the data for the LLM"""
        context_parts = []
        
        # Basic data info
        context_parts.append(f"Dataset has {df.shape[0]} rows and {df.shape[1]} columns.")
        context_parts.append(f"Columns: {', '.join(df.columns)}")
        
        # Data types
        dtypes_info = []
        for col, dtype in df.dtypes.items():
            dtypes_info.append(f"{col}: {dtype}")
        context_parts.append(f"Data types: {'; '.join(dtypes_info)}")
        
        # Sample data
        sample_data = df.head(3).to_dict('records')
        context_parts.append(f"Sample data: {json.dumps(sample_data, default=str)}")
        
        # Missing values
        missing_values = df.isnull().sum()
        if missing_values.sum() > 0:
            missing_info = []
            for col, count in missing_values.items():
                if count > 0:
                    missing_info.append(f"{col}: {count} missing")
            context_parts.append(f"Missing values: {'; '.join(missing_info)}")
        else:
            context_parts.append("No missing values found.")
        
        # Add analysis insights if available
        if analysis:
            if 'insights' in analysis:
                context_parts.append(f"Key insights: {'; '.join(analysis['insights'])}")
            if 'data_types' in analysis:
                context_parts.append(f"Column classifications: {json.dumps(analysis['data_types'])}")
        
        return "\n".join(context_parts)
    
    def _generate_llm_answer(self, question: str, data_context: str, df: pd.DataFrame) -> str:
        """Generate answer using LLM"""
        if not OPENAI_API_KEY:
            return self._fallback_answer(question, df)
        
        try:
            # Prepare prompt
            prompt = f"""
            You are a data analyst assistant. Answer the following question about the dataset:
            
            Question: {question}
            
            Dataset Context:
            {data_context}
            
            Please provide a comprehensive answer that:
            1. Directly addresses the question
            2. Uses specific data points when relevant
            3. Explains any calculations or insights
            4. Suggests follow-up questions if appropriate
            5. Is clear and actionable
            
            If the question requires calculations, show the steps or results.
            If the data doesn't contain relevant information, say so clearly.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"LLM answer generation failed: {e}")
            return self._fallback_answer(question, df)
    
    def _fallback_answer(self, question: str, df: pd.DataFrame) -> str:
        """Fallback answer when LLM is not available"""
        question_lower = question.lower()
        
        # Basic statistical questions
        if any(word in question_lower for word in ['mean', 'average', 'avg']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                means = df[numeric_cols].mean()
                return f"Average values: {means.to_dict()}"
        
        elif any(word in question_lower for word in ['max', 'maximum', 'highest']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                max_vals = df[numeric_cols].max()
                return f"Maximum values: {max_vals.to_dict()}"
        
        elif any(word in question_lower for word in ['min', 'minimum', 'lowest']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                min_vals = df[numeric_cols].min()
                return f"Minimum values: {min_vals.to_dict()}"
        
        elif any(word in question_lower for word in ['count', 'how many', 'number of']):
            return f"The dataset contains {df.shape[0]} rows and {df.shape[1]} columns."
        
        elif any(word in question_lower for word in ['missing', 'null', 'empty']):
            missing = df.isnull().sum()
            if missing.sum() > 0:
                return f"Missing values: {missing[missing > 0].to_dict()}"
            else:
                return "No missing values found in the dataset."
        
        else:
            return f"I can help analyze the dataset with {df.shape[0]} rows and {df.shape[1]} columns. Please ask specific questions about the data."
    
    def _suggest_visualizations(self, question: str, df: pd.DataFrame, analysis: Dict[str, Any] = None) -> List[Dict[str, str]]:
        """Suggest relevant visualizations based on the question"""
        suggestions = []
        question_lower = question.lower()
        
        # Pattern matching for visualization suggestions
        if any(word in question_lower for word in ['distribution', 'histogram', 'frequency']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols[:2]:  # Limit to 2 suggestions
                suggestions.append({
                    'type': 'histogram',
                    'column': col,
                    'reason': 'Shows data distribution'
                })
        
        elif any(word in question_lower for word in ['correlation', 'relationship', 'compare']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) >= 2:
                suggestions.append({
                    'type': 'scatter',
                    'x_column': numeric_cols[0],
                    'y_column': numeric_cols[1],
                    'reason': 'Shows relationship between variables'
                })
        
        elif any(word in question_lower for word in ['trend', 'time', 'over time']):
            date_cols = df.select_dtypes(include=['datetime64']).columns
            if len(date_cols) > 0:
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    suggestions.append({
                        'type': 'line_chart',
                        'x_column': date_cols[0],
                        'y_column': numeric_cols[0],
                        'reason': 'Shows trends over time'
                    })
        
        elif any(word in question_lower for word in ['category', 'group', 'breakdown']):
            categorical_cols = df.select_dtypes(include=['object']).columns
            for col in categorical_cols[:2]:
                suggestions.append({
                    'type': 'bar_chart',
                    'column': col,
                    'reason': 'Shows categorical breakdown'
                })
        
        return suggestions
    
    def _extract_data_insights(self, question: str, df: pd.DataFrame) -> List[str]:
        """Extract relevant data insights for the question"""
        insights = []
        question_lower = question.lower()
        
        # Basic insights based on question patterns
        if any(word in question_lower for word in ['outlier', 'unusual', 'extreme']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                outliers = df[(df[col] < Q1 - 1.5*IQR) | (df[col] > Q3 + 1.5*IQR)]
                if len(outliers) > 0:
                    insights.append(f"Found {len(outliers)} outliers in {col}")
        
        elif any(word in question_lower for word in ['correlation', 'relationship']):
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) >= 2:
                corr_matrix = df[numeric_cols].corr()
                # Find strongest correlations
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.7:  # Strong correlation
                            insights.append(f"Strong correlation ({corr_val:.2f}) between {corr_matrix.columns[i]} and {corr_matrix.columns[j]}")
        
        return insights
    
    def get_suggested_questions(self, df: pd.DataFrame, analysis: Dict[str, Any] = None) -> List[str]:
        """Generate suggested questions based on the data"""
        questions = []
        
        # Basic questions
        questions.append("What is the overall structure of this dataset?")
        questions.append("Are there any missing values in the data?")
        
        # Numeric column questions
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            questions.append(f"What is the average value of {numeric_cols[0]}?")
            questions.append(f"What are the highest and lowest values in {numeric_cols[0]}?")
        
        # Categorical column questions
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            questions.append(f"What are the most common values in {categorical_cols[0]}?")
            questions.append(f"How many unique categories are in {categorical_cols[0]}?")
        
        # Relationship questions
        if len(numeric_cols) >= 2:
            questions.append(f"Is there a correlation between {numeric_cols[0]} and {numeric_cols[1]}?")
        
        # Time-based questions
        date_cols = df.select_dtypes(include=['datetime64']).columns
        if len(date_cols) > 0 and len(numeric_cols) > 0:
            questions.append(f"How does {numeric_cols[0]} change over time?")
        
        return questions[:8]  # Limit to 8 questions
