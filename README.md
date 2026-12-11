# Stack Overflow Developer Survey Dashboard

Interactive Streamlit dashboard for exploring Stack Overflow Developer Survey trends in compensation, programming languages, and AI.

The dashboard is built with Streamlit and hosted on Streamlit Community Cloud:

[View the live dashboard](https://stackoverflowyearlydashboard.streamlit.app/)

## Run locally

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
## Data layout
- data/survey/ contains the main survey dataset.
- data/simple/ contains summary files used by the Main Page.
- data/attitudes/ contains AI attitude breakdowns by age and education.
- data/language_use_by_X/ contains language-use comparison matrices.
- data/summaries/ contains compensation, language, and model-support summaries.
- data/models/ai/ contains AI model outputs.
- data/models/compensation/ contains compensation model coefficients.
