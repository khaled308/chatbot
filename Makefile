.PHONY: dev

dev:
	uvicorn main:app --reload --app-dir src