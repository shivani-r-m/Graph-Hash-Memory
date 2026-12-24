# How to Run Graph+Hash Memory API

## Prerequisites
- **Python 3.8+**
- **Node.js 16+** & **npm**

## 1. Backend Setup (FastAPI)
The backend runs on port `8000`.

1. Open a terminal and navigate to the `backend` folder:
   ```bash
   cd graph_hash_memory_project/backend
   ```

2. Create and activate a virtual environment (optional but recommended):
   - **Windows**:
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Mac/Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```
   - The API will be available at [http://localhost:8000](http://localhost:8000).
   - Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs).

## 2. Frontend Setup (React + Vite)
The frontend runs on port `8080` (or the next available port).

1. Open a **new** terminal window and navigate to the `frontend` folder:
   ```bash
   cd graph_hash_memory_project/frontend
   ```

2. Install Node dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```
   - The UI will be available at [http://localhost:8080](http://localhost:8080).

## 3. Data
- The graph data is stored in `backend/data/graph.json`.
- The system uses a local JSON file for persistence, so no external database setup is required.
