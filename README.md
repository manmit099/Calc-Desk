# Calc Desk

A responsive multifunction calculator with a Python FastAPI backend.

## Features
- Scientific calculator (runs in the browser)
- Currency converter with live exchange rates through the Python API
- Date and time calculator
- Time-zone converter
- Financial calculator (EMI, SIP, compound interest and GST) using Python API endpoints

## Project structure

```text
Calc-Desk/
├── frontend/
│   └── index.html
├── backend/
│   ├── main.py
│   └── requirements.txt
├── README.md
├── .gitignore
├── render.yaml
└── LICENSE
```

## Run on Windows

1. Install Python 3.10 or newer.
2. Open Command Prompt inside the `Calc-Desk` folder.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

4. Activate it:

   ```powershell
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   py -m pip install -r backend/requirements.txt
   ```

6. Start the server:

   ```powershell
   py -m uvicorn backend.main:app --reload
   ```

7. Open http://127.0.0.1:8000 in your browser.
8. Open http://127.0.0.1:8000/docs to explore the API.

## Publish on GitHub

Create a **public** repository named `Calc-Desk`, then upload/push all files in this folder. Do not upload your `.venv` folder.

## Deploy on Render

This project includes `render.yaml` for a simple Render deployment:
1. Push the project to a public GitHub repository.
2. Sign in to Render and choose **New > Blueprint**.
3. Connect your GitHub repository.
4. Review the service and deploy.
5. Open the public URL Render gives you.

Free hosting availability and limits can change. A free web service may sleep when inactive.

## Notes
- Live currency conversion requires an internet connection and depends on the external exchange-rate provider.
- Exchange rates are informational and may be delayed. They are not intended for financial trading.
- Financial calculator outputs are estimates, not financial advice.
- The scientific, date/time and time-zone tools remain client-side in this starter version.
