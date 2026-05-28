# Deployment guide

This app is a Streamlit app and can be deployed on Streamlit Community Cloud.

## What’s included
- `app.py` — main Streamlit application
- `requirements.txt` — Python dependencies for hosting
- `questions/` — question bank data files used at runtime

## Deploy steps
1. Push this repository to GitHub.
2. Open https://streamlit.io/cloud and connect the GitHub repository.
3. Choose `app.py` as the app file.
4. Streamlit Cloud will install dependencies from `requirements.txt` automatically.
5. After deployment, open the generated share URL.

## Local run
python -m streamlit run app.py
