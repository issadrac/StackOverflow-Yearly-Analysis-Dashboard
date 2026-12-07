# Stack Overflow Developer Survey Dashboard

Interactive Streamlit dashboard for exploring Stack Overflow developer survey trends in compensation, programming languages, and AI.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
## StackOverflow-Yearly-Analysis-Dashboard
This dashboard analyzes yearly data for StackOverflow in 3 main parts. Those 3 parts are developer compensation, language differences, and AI. The dashboard is created using Streamlit and hosted on the Streamlit Community Cloud.
https://stackoverflowyearlydashboard.streamlit.app/

## Data layout

- `data/survey/` contains the main survey dataset.
- `data/simple/` contains the three summary files used by the Main Page.
- `data/attitudes/` contains AI attitude breakdowns by age and education.
- `data/summaries/` contains compensation, language, and model-support summaries.
- `data/models/ai/` contains AI model outputs.
- `data/models/compensation/` contains compensation model coefficients.

