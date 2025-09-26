import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import json

class VisualizationEngine:
    def __init__(self):
        self.chart_templates = {
            'histogram': self._create_histogram,
            'bar_chart': self._create_bar_chart,
            'line_chart': self._create_line_chart,
            'scatter': self._create_scatter,
            'box_plot': self._create_box_plot,
            'pie_chart': self._create_pie_chart,
            'heatmap': self._create_heatmap,
            'time_series': self._create_time_series,
            'correlation_matrix': self._create_correlation_matrix
        }
    
    def create_visualization(self, df: pd.DataFrame, chart_type: str, 
                           x_col: str = None, y_col: str = None, 
                           color_col: str = None, **kwargs) -> go.Figure:
        """
        Create a visualization based on chart type and parameters
        """
        if chart_type not in self.chart_templates:
            raise ValueError(f"Unsupported chart type: {chart_type}")
        
        return self.chart_templates[chart_type](df, x_col, y_col, color_col, **kwargs)
    
    def auto_create_visualizations(self, df: pd.DataFrame, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Automatically create visualizations based on data analysis
        """
        visualizations = []
        
        # Get recommendations from analysis
        recommendations = analysis.get('visualization_recommendations', {})
        data_types = analysis.get('data_types', {})
        
        for col, chart_types in recommendations.items():
            for chart_type in chart_types[:2]:  # Limit to 2 charts per column
                try:
                    fig = self._create_auto_chart(df, col, chart_type, data_types)
                    if fig:
                        visualizations.append({
                            'title': f"{chart_type.replace('_', ' ').title()} - {col}",
                            'figure': fig,
                            'chart_type': chart_type,
                            'column': col
                        })
                except Exception as e:
                    print(f"Failed to create {chart_type} for {col}: {e}")
        
        # Add correlation matrix if we have numeric columns
        numeric_cols = [col for col, dtype in data_types.items() if dtype == 'numerical']
        if len(numeric_cols) > 1:
            try:
                fig = self._create_correlation_matrix(df[numeric_cols])
                visualizations.append({
                    'title': "Correlation Matrix",
                    'figure': fig,
                    'chart_type': 'correlation_matrix',
                    'columns': numeric_cols
                })
            except Exception as e:
                print(f"Failed to create correlation matrix: {e}")
        
        return visualizations
    
    def _create_auto_chart(self, df: pd.DataFrame, col: str, chart_type: str, data_types: Dict[str, str]) -> Optional[go.Figure]:
        """Create a chart automatically based on column and chart type"""
        try:
            if chart_type == 'histogram' and data_types.get(col) == 'numerical':
                return self._create_histogram(df, col)
            elif chart_type == 'bar_chart' and data_types.get(col) == 'categorical':
                return self._create_bar_chart(df, col)
            elif chart_type == 'pie_chart' and data_types.get(col) == 'categorical':
                return self._create_pie_chart(df, col)
            elif chart_type == 'box_plot' and data_types.get(col) == 'numerical':
                return self._create_box_plot(df, col)
            elif chart_type == 'scatter' and data_types.get(col) == 'numerical':
                # Find another numeric column for y-axis
                numeric_cols = [c for c, dtype in data_types.items() if dtype == 'numerical' and c != col]
                if numeric_cols:
                    return self._create_scatter(df, col, numeric_cols[0])
            elif chart_type == 'line_chart' and data_types.get(col) == 'temporal':
                return self._create_line_chart(df, col)
        except Exception as e:
            print(f"Error creating auto chart {chart_type} for {col}: {e}")
            return None
    
    def _create_histogram(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create histogram"""
        fig = px.histogram(df, x=x_col, color=color_col, nbins=30, 
                          title=f"Distribution of {x_col}")
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title="Count",
            showlegend=True if color_col else False
        )
        return fig
    
    def _create_bar_chart(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create bar chart"""
        if y_col:
            # Grouped bar chart
            fig = px.bar(df, x=x_col, y=y_col, color=color_col,
                        title=f"{y_col} by {x_col}")
        else:
            # Count bar chart
            value_counts = df[x_col].value_counts().head(20)  # Limit to top 20
            fig = px.bar(x=value_counts.index, y=value_counts.values,
                        title=f"Count of {x_col}")
            fig.update_layout(xaxis_title=x_col, yaxis_title="Count")
        
        return fig
    
    def _create_line_chart(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create line chart"""
        if y_col:
            fig = px.line(df, x=x_col, y=y_col, color=color_col,
                         title=f"{y_col} over {x_col}")
        else:
            # If no y_col, try to find a numeric column
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                y_col = numeric_cols[0]
                fig = px.line(df, x=x_col, y=y_col, color=color_col,
                             title=f"{y_col} over {x_col}")
            else:
                raise ValueError("No numeric column found for line chart")
        
        return fig
    
    def _create_scatter(self, df: pd.DataFrame, x_col: str, y_col: str, color_col: str = None, **kwargs) -> go.Figure:
        """Create scatter plot"""
        fig = px.scatter(df, x=x_col, y=y_col, color=color_col,
                        title=f"{y_col} vs {x_col}")
        return fig
    
    def _create_box_plot(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create box plot"""
        if y_col:
            fig = px.box(df, x=x_col, y=y_col, color=color_col,
                        title=f"Box Plot: {y_col} by {x_col}")
        else:
            fig = px.box(df, y=x_col, title=f"Box Plot: {x_col}")
        
        return fig
    
    def _create_pie_chart(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create pie chart"""
        value_counts = df[x_col].value_counts().head(10)  # Limit to top 10
        fig = px.pie(values=value_counts.values, names=value_counts.index,
                    title=f"Distribution of {x_col}")
        return fig
    
    def _create_heatmap(self, df: pd.DataFrame, x_col: str = None, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create heatmap"""
        # Create correlation heatmap for numeric columns
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) < 2:
            raise ValueError("Need at least 2 numeric columns for heatmap")
        
        corr_matrix = numeric_df.corr()
        fig = px.imshow(corr_matrix, 
                       title="Correlation Heatmap",
                       color_continuous_scale='RdBu_r')
        return fig
    
    def _create_time_series(self, df: pd.DataFrame, x_col: str, y_col: str = None, color_col: str = None, **kwargs) -> go.Figure:
        """Create time series plot"""
        # Convert x_col to datetime if it's not already
        if not pd.api.types.is_datetime64_any_dtype(df[x_col]):
            df = df.copy()
            df[x_col] = pd.to_datetime(df[x_col], errors='coerce')
        
        if y_col:
            fig = px.line(df, x=x_col, y=y_col, color=color_col,
                         title=f"Time Series: {y_col}")
        else:
            # Find numeric columns for y-axis
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                y_col = numeric_cols[0]
                fig = px.line(df, x=x_col, y=y_col, color=color_col,
                             title=f"Time Series: {y_col}")
            else:
                raise ValueError("No numeric column found for time series")
        
        return fig
    
    def _create_correlation_matrix(self, df: pd.DataFrame) -> go.Figure:
        """Create correlation matrix"""
        corr_matrix = df.corr()
        fig = px.imshow(corr_matrix, 
                       text_auto=True,
                       aspect="auto",
                       title="Correlation Matrix",
                       color_continuous_scale='RdBu_r')
        return fig
    
    def get_available_chart_types(self) -> List[str]:
        """Get list of available chart types"""
        return list(self.chart_templates.keys())
    
    def get_chart_recommendations(self, df: pd.DataFrame, column: str) -> List[str]:
        """Get chart recommendations for a specific column"""
        dtype = df[column].dtype
        
        if pd.api.types.is_numeric_dtype(dtype):
            return ['histogram', 'box_plot', 'scatter']
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            return ['line_chart', 'time_series']
        else:
            return ['bar_chart', 'pie_chart']
