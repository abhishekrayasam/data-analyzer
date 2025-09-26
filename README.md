# AI Data Analyzer 📊

An intelligent data analysis and visualization application that uses AI to parse data, identify structure, create meaningful visualizations, and answer contextual questions about your data.

## Features

- 🤖 **AI-Powered Data Analysis**: Uses LLM to intelligently parse and understand data structure
- 📊 **Automatic Visualization**: Generates meaningful charts and graphs based on data analysis
- ❓ **Intelligent Q&A**: Ask questions about your data and get AI-powered answers
- 🔍 **Interactive Exploration**: Explore data with custom visualizations and filters
- 📈 **Multiple Chart Types**: Histograms, bar charts, scatter plots, line charts, and more
- 🎯 **Smart Recommendations**: AI suggests relevant visualizations and analysis questions

## Installation

1. Clone or download this repository
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up OpenAI API key for enhanced AI features:
   - Create a `.env` file in the project root
   - Add your OpenAI API key: `OPENAI_API_KEY=your_key_here`

## Usage

1. Run the application:
```bash
streamlit run app.py
```

2. Open your browser and navigate to the provided URL (usually `http://localhost:8501`)

3. Upload your data file or load sample data to get started

## Supported File Formats

- CSV files (`.csv`)
- Excel files (`.xlsx`, `.xls`)
- JSON files (`.json`)
- Text files (`.txt`)

## How It Works

### 1. Data Parsing
The application uses an intelligent parser that:
- Automatically detects file format
- Uses AI to analyze data structure and types
- Identifies relationships between columns
- Assesses data quality

### 2. Visualization Generation
Based on the AI analysis, the system:
- Recommends appropriate chart types for each column
- Automatically generates visualizations
- Provides custom chart creation tools

### 3. Question Answering
The AI assistant can:
- Answer specific questions about your data
- Provide statistical insights
- Suggest relevant visualizations
- Generate follow-up questions

## Components

- **`data_parser.py`**: Intelligent data parsing and analysis
- **`visualization_engine.py`**: Chart generation and visualization tools
- **`ai_qa_system.py`**: AI-powered question answering system
- **`app.py`**: Main Streamlit web application
- **`config.py`**: Configuration and environment settings

## Example Questions

- "What is the average sales by region?"
- "Are there any outliers in the data?"
- "What is the correlation between price and sales?"
- "How does customer count change over time?"
- "What are the most common product categories?"

## Requirements

- Python 3.7+
- Streamlit
- Pandas
- Plotly
- OpenAI API (optional, for enhanced features)
- NumPy
- Scikit-learn

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the application.

## Support

If you encounter any issues or have questions, please create an issue in the repository.
