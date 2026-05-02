.PHONY: install ingest backend frontend help

help:
	@echo ""
	@echo "  make install    Install dependencies"
	@echo "  make ingest     Load documents into vector store"
	@echo "  make backend    Start API server (port 8000)"
	@echo "  make frontend   Start UI (port 8501)"
	@echo ""

install:
	pip install -r requirements.txt

ingest:
	python backend/ingest.py

backend:
	uvicorn backend.api:app --reload --host 0.0.0.0 --port 8000

frontend:
	streamlit run frontend/app.py --server.port 8501
