@echo off
call .venv\Scripts\activate
uvicorn app.api.main:app --reload
