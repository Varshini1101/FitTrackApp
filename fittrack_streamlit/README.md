# 💪 FitTrack Data Analyzer
### Built with Vibe Coding — Mastering Agentic AI Bootcamp · The Gen Academy

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open in browser
The app will open automatically at `http://localhost:8501`

---

## 📂 Project Structure

```
fittrack_streamlit/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── sample_fitness_data.csv # Sample dataset (70 days of fitness logs)
└── README.md               # This file
```

---

## 🧠 Vibe Coding Prompts Used

This app was built iteratively using the following AI prompts:

### Prompt 1 — Load CSV
> "Load a CSV file into a Streamlit app. Auto-detect column types (numeric, categorical, date).
> Show row/column counts at the top. Handle errors gracefully."

### Prompt 2 — Streamlit UI
> "Build a sidebar with filters for every categorical column. Add a date range picker if date
> columns exist. Add numeric range sliders for key metrics."

### Prompt 3 — Charts & Visualizations
> "Add Plotly charts: bar chart for category breakdown, line chart for trends over time,
> scatter plot for correlation, histogram for distributions, and a heatmap for correlation matrix."

### Prompt 4 — UX Improvements
> "Add metric cards at the top showing key stats. Add a tab layout (Overview / Charts / Analysis /
> AI Insights / Raw Data). Make charts dark-themed with custom colors. Add download buttons."

### Prompt 5 — AI-powered insights
> "Integrate the Anthropic Claude API. Send a CSV sample + column stats to Claude. Ask it to
> write a smart summary with key trends, anomalies, and actionable insights."

### Prompt 6 — Additional analysis workflows
> "Add a correlation heatmap. Add a pivot table / group-by builder. Add top/bottom N rows by
> any column. Add distribution histograms for all numeric columns."

---

## 🔑 Features

| Feature | Description |
|---|---|
| 📂 CSV Upload | Upload any CSV — auto-detects column types |
| 🔍 Smart Filters | Sidebar filters for categories, date ranges, numeric ranges |
| 📊 Overview Tab | Distribution charts, trend lines, box plots |
| 📈 Charts Tab | 7 chart types (scatter, bar, line, histogram, box, violin, pie) |
| 🔬 Analysis Tab | Correlation heatmap, group-by builder, top/bottom N, distribution grid |
| 🤖 AI Insights Tab | Claude-powered summaries, anomaly detection, recommendations |
| 📋 Raw Data Tab | Search, sort, paginate, download full or filtered data |
| ⬇ Export | Download filtered or full data as CSV at any time |

---

## 🤖 AI Analysis Modes

The AI Insights tab supports 6 analysis modes powered by Claude:

1. **Smart summary & key trends** — Overview of the dataset with key patterns
2. **Anomaly & outlier detection** — Flags unusual values and suspicious patterns
3. **Actionable recommendations** — 5 specific things you can act on
4. **Data quality audit** — Missing values, inconsistencies, cleaning suggestions
5. **Predictive insights** — Forward-looking predictions based on trends
6. **Custom question** — Ask anything about your data

> **Note:** You need an Anthropic API key to use AI features. Get one at https://console.anthropic.com

---

## 📊 Sample Datasets

The app ships with two built-in sample datasets:

### Fitness Dataset (default)
70+ days of workout logs including:
- Activity type (Running, Cycling, HIIT, Yoga, etc.)
- Intensity level (Low / Medium / High)
- Duration, calories burned, heart rate
- Sleep hours, water intake, weight, mood

### Stock Dataset
252 trading days for 5 tickers (AAPL, MSFT, GOOGL, NVDA, AMZN):
- Open, High, Low, Close prices
- Volume and daily % change

---

## 🎓 Learnings from Vibe Coding

1. **AI massively accelerates UI scaffolding** — Prompting for a sidebar filter system took ~30 seconds vs. 30 minutes of writing Streamlit docs
2. **Iterative prompting works better than one giant prompt** — Each feature was added in steps
3. **AI handles boilerplate perfectly** — Column detection, type casting, error handling
4. **You still need to guide the AI** — Vague prompts produce generic code; specific prompts produce production-quality output
5. **The AI + human loop is the real workflow** — AI generates, human reviews and refines

---

## 🛠 Tech Stack

- **Streamlit** — Python web app framework
- **Pandas** — Data manipulation
- **Plotly** — Interactive charts
- **Anthropic Claude** — AI-powered analysis
- **NumPy** — Numerical computation

---

*Submitted for Week 1 Project — Mastering Agentic AI Bootcamp*
