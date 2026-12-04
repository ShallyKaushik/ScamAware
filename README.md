# ScamAware

ScamAware is a project focused on helping detect and raise awareness about scams.

## Project Structure

```text
ScamAware/
├── frontend/    # Frontend application (upcoming)
├── backend/     # FastAPI backend service
├── samples/     # Sample inputs for testing (upcoming)
├── README.md
└── .gitignore
```

## Getting Started (Backend)

1. Navigate to the `backend` folder:

   ```powershell
   cd backend
   ```

2. Activate the Python virtual environment:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. (Optional) If setting up on a new machine, install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Start the development server:

   ```powershell
   uvicorn main:app --reload
   ```

5. Open your browser or test the health-check route at:

   `http://127.0.0.1:8000/`
