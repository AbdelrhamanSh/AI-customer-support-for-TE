@echo off
call .venv\Scripts\activate
python -m app.services.train_model
streamlit run app/ui/dashboard.py
