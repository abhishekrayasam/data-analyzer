import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from io import StringIO
import json
import os
from typing import Dict, Any, List

# Import our custom modules
from data_parser import IntelligentDataParser
from visualization_engine import VisualizationEngine
from ai_qa_system import AIQuestionAnsweringSystem
from config import APP_TITLE, APP_DESCRIPTION

# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'parsed_data' not in st.session_state:
    st.session_state.parsed_data = None
if 'analysis' not in st.session_state:
    st.session_state.analysis = None
if 'visualizations' not in st.session_state:
    st.session_state.visualizations = []

# Initialize components
@st.cache_resource
def get_components():
    return {
        'parser': IntelligentDataParser(),
        'viz_engine': VisualizationEngine(),
        'qa_system': AIQuestionAnsweringSystem()
    }

components = get_components()

# Main header
st.markdown(f'<h1 class="main-header">📊 {APP_TITLE}</h1>', unsafe_allow_html=True)
st.markdown(f'<p style="text-align: center; font-size: 1.2rem; color: #666;">{APP_DESCRIPTION}</p>', unsafe_allow_html=True)

# Sidebar for data upload
with st.sidebar:
    st.header("📁 Data Upload")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a data file",
        type=['csv', 'xlsx', 'json', 'txt'],
        help="Upload CSV, Excel, or JSON files for analysis"
    )
    
    # API Key input
    st.header("🔑 Configuration")
    api_key = st.text_input(
        "OpenAI API Key (Optional)",
        type="password",
        help="Enter your OpenAI API key for enhanced AI features"
    )
    
    if api_key:
        os.environ['OPENAI_API_KEY'] = api_key
    
    # Sample data option
    st.header("📋 Sample Data")
    if st.button("Load Sample Dataset"):
        # Create sample data
        import numpy as np
        sample_data = pd.DataFrame({
            'Date': pd.date_range('2023-01-01', periods=100, freq='D'),
            'Sales': np.random.normal(1000, 200, 100).cumsum(),
            'Customers': np.random.poisson(50, 100),
            'Product_Category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home'], 100),
            'Region': np.random.choice(['North', 'South', 'East', 'West'], 100),
            'Profit_Margin': np.random.uniform(0.1, 0.3, 100)
        })
        
        # Process sample data
        st.session_state.parsed_data = {
            'dataframe': sample_data,
            'columns': list(sample_data.columns),
            'shape': sample_data.shape,
            'dtypes': sample_data.dtypes.to_dict(),
            'sample_data': sample_data.head().to_dict('records')
        }
        
        # Analyze sample data
        with st.spinner("Analyzing sample data..."):
            analysis = components['parser']._analyze_with_llm(sample_data)
            st.session_state.analysis = analysis
        
        # Generate visualizations
        with st.spinner("Generating visualizations..."):
            visualizations = components['viz_engine'].auto_create_visualizations(sample_data, analysis)
            st.session_state.visualizations = visualizations
        
        st.session_state.data_loaded = True
        st.success("Sample data loaded successfully!")
        st.rerun()

# Main content area
if uploaded_file is not None:
    # Process uploaded file
    if not st.session_state.data_loaded or st.session_state.parsed_data is None:
        with st.spinner("Processing uploaded file..."):
            # Save uploaded file temporarily
            file_path = f"temp_{uploaded_file.name}"
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            # Parse the data
            parsed_result = components['parser'].parse_data(file_path)
            
            if 'error' in parsed_result:
                st.error(f"Error processing file: {parsed_result['error']}")
            else:
                st.session_state.parsed_data = parsed_result
                st.session_state.analysis = parsed_result['analysis']
                
                # Generate visualizations
                with st.spinner("Generating visualizations..."):
                    visualizations = components['viz_engine'].auto_create_visualizations(
                        parsed_result['dataframe'], 
                        parsed_result['analysis']
                    )
                    st.session_state.visualizations = visualizations
                
                st.session_state.data_loaded = True
                st.success("Data loaded and analyzed successfully!")
                
                # Clean up temp file
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                st.rerun()

# Display data if loaded
if st.session_state.data_loaded and st.session_state.parsed_data:
    df = st.session_state.parsed_data['dataframe']
    analysis = st.session_state.analysis
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Visualizations", "🤖 AI Assistant", "🔍 Data Explorer"])
    
    with tab1:
        st.markdown('<h2 class="section-header">Dataset Overview</h2>', unsafe_allow_html=True)
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", df.shape[0])
        with col2:
            st.metric("Total Columns", df.shape[1])
        with col3:
            st.metric("Numeric Columns", len(df.select_dtypes(include=['number']).columns))
        with col4:
            st.metric("Missing Values", df.isnull().sum().sum())
        
        # Data types and sample
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Data Types")
            dtype_df = pd.DataFrame({
                'Column': df.columns,
                'Type': [str(dtype) for dtype in df.dtypes],
                'Non-Null Count': df.count()
            })
            st.dataframe(dtype_df, use_container_width=True)
        
        with col2:
            st.subheader("Sample Data")
            st.dataframe(df.head(10), use_container_width=True)
        
        # Analysis insights
        if analysis and 'insights' in analysis:
            st.subheader("AI Analysis Insights")
            for insight in analysis['insights']:
                st.info(f"💡 {insight}")
    
    with tab2:
        st.markdown('<h2 class="section-header">Auto-Generated Visualizations</h2>', unsafe_allow_html=True)
        
        if st.session_state.visualizations:
            for i, viz in enumerate(st.session_state.visualizations):
                st.subheader(viz['title'])
                st.plotly_chart(viz['figure'], use_container_width=True)
                
                if i < len(st.session_state.visualizations) - 1:
                    st.divider()
        else:
            st.info("No visualizations generated yet. Try uploading data or loading sample data.")
        
        # Custom visualization section
        st.markdown('<h3 class="section-header">Create Custom Visualization</h3>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            chart_type = st.selectbox(
                "Select Chart Type",
                components['viz_engine'].get_available_chart_types()
            )
            
            x_column = st.selectbox(
                "X-Axis Column",
                df.columns,
                key="custom_x"
            )
        
        with col2:
            y_column = st.selectbox(
                "Y-Axis Column (Optional)",
                [None] + list(df.columns),
                key="custom_y"
            )
            
            color_column = st.selectbox(
                "Color Column (Optional)",
                [None] + list(df.columns),
                key="custom_color"
            )
        
        if st.button("Generate Custom Chart"):
            try:
                fig = components['viz_engine'].create_visualization(
                    df, chart_type, x_column, y_column, color_column
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error creating chart: {str(e)}")
    
    with tab3:
        st.markdown('<h2 class="section-header">AI-Powered Question & Answer</h2>', unsafe_allow_html=True)
        
        # Suggested questions
        if analysis:
            st.subheader("💡 Suggested Questions")
            suggested_questions = components['qa_system'].get_suggested_questions(df, analysis)
            
            cols = st.columns(2)
            for i, question in enumerate(suggested_questions):
                with cols[i % 2]:
                    if st.button(f"❓ {question}", key=f"suggested_{i}"):
                        st.session_state.selected_question = question
        
        # Question input
        st.subheader("Ask a Question")
        question = st.text_input(
            "Enter your question about the data:",
            value=st.session_state.get('selected_question', ''),
            placeholder="e.g., What is the average sales by region?"
        )
        
        if st.button("Get Answer") and question:
            with st.spinner("Analyzing your question..."):
                answer_result = components['qa_system'].answer_question(question, df, analysis)
                
                st.subheader("🤖 AI Answer")
                st.write(answer_result['answer'])
                
                # Show data insights
                if answer_result['data_insights']:
                    st.subheader("📊 Data Insights")
                    for insight in answer_result['data_insights']:
                        st.info(f"💡 {insight}")
                
                # Show suggested visualizations
                if answer_result['visualizations']:
                    st.subheader("📈 Suggested Visualizations")
                    for viz_suggestion in answer_result['visualizations']:
                        if st.button(f"Show {viz_suggestion['type'].replace('_', ' ').title()}", 
                                   key=f"viz_{viz_suggestion['type']}"):
                            try:
                                if viz_suggestion['type'] == 'scatter':
                                    fig = components['viz_engine'].create_visualization(
                                        df, 'scatter', 
                                        viz_suggestion.get('x_column'), 
                                        viz_suggestion.get('y_column')
                                    )
                                else:
                                    fig = components['viz_engine'].create_visualization(
                                        df, viz_suggestion['type'], 
                                        viz_suggestion.get('column')
                                    )
                                st.plotly_chart(fig, use_container_width=True)
                            except Exception as e:
                                st.error(f"Error creating visualization: {str(e)}")
    
    with tab4:
        st.markdown('<h2 class="section-header">Data Explorer</h2>', unsafe_allow_html=True)
        
        # Column selector
        selected_columns = st.multiselect(
            "Select columns to explore:",
            df.columns,
            default=df.columns[:5] if len(df.columns) > 5 else df.columns
        )
        
        if selected_columns:
            # Show selected data
            st.subheader("Selected Data")
            st.dataframe(df[selected_columns], use_container_width=True)
            
            # Show statistics for numeric columns
            numeric_selected = df[selected_columns].select_dtypes(include=['number']).columns
            if len(numeric_selected) > 0:
                st.subheader("Statistical Summary")
                st.dataframe(df[numeric_selected].describe(), use_container_width=True)
            
            # Show value counts for categorical columns
            categorical_selected = df[selected_columns].select_dtypes(include=['object']).columns
            if len(categorical_selected) > 0:
                st.subheader("Value Counts")
                for col in categorical_selected:
                    st.write(f"**{col}:**")
                    st.dataframe(df[col].value_counts().head(10), use_container_width=True)

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <h2>Welcome to AI Data Analyzer! 🚀</h2>
        <p style="font-size: 1.1rem; color: #666; margin: 1rem 0;">
            Upload your data file or load sample data to get started with intelligent analysis and visualization.
        </p>
        <div style="background-color: #f8f9fa; padding: 1.5rem; border-radius: 0.5rem; margin: 2rem 0;">
            <h3>Features:</h3>
            <ul style="text-align: left; display: inline-block;">
                <li>🤖 AI-powered data structure analysis</li>
                <li>📊 Automatic visualization generation</li>
                <li>❓ Intelligent question answering</li>
                <li>🔍 Interactive data exploration</li>
                <li>📈 Custom chart creation</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>Built with ❤️ using Streamlit and AI</div>",
    unsafe_allow_html=True
)
