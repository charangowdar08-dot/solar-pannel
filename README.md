# Solar Panel Energy Analyzer

A minimal web application for analyzing solar panel output data using React, Flask, and PySpark.

## Features

- Upload CSV files with solar panel data
- Compute daily energy summaries per panel and plant
- Calculate efficiency metrics (avg, min, max)
- Detect low-efficiency days
- Export results as downloadable CSV files
- Interactive dashboard with tabbed views

## Project Structure

```
solar panel/
├── backend/
│   ├── app.py              # Flask + PySpark backend
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main React component
│   │   ├── App.css         # Styles
│   │   ├── main.jsx        # React entry point
│   │   └── index.css       # Global styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── sample_data.csv         # Example CSV data
```

## CSV Format

Your CSV file should have the following columns:
- `timestamp`: Date and time (e.g., "2024-01-01 08:00:00")
- `panel_id`: Unique panel identifier (e.g., "P001")
- `plant_id`: Plant identifier (e.g., "PLANT_A")
- `power_output`: Power output in kW
- `irradiance`: Solar irradiance in W/m²

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the Flask server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:3000`

## Usage

1. Start both backend and frontend servers
2. Open your browser to `http://localhost:3000`
3. Upload a CSV file with solar panel data (use `sample_data.csv` for testing)
4. Set the efficiency threshold (default: 0.7)
5. Click "Analyze Data" to process the file
6. View results in three tabs:
   - **Panel Summary**: Daily metrics for each panel
   - **Plant Summary**: Aggregated metrics per plant
   - **Low Efficiency Days**: Days below threshold
7. Export any result set as CSV using the export buttons

## API Endpoints

- `POST /api/upload`: Upload and process CSV file
  - Form data: `file` (CSV file), `threshold` (float)
  - Returns: Processed summary data and statistics

- `POST /api/export/<report_type>`: Export results as CSV
  - Body: `{ "data": [...] }`
  - Returns: CSV file download

- `GET /api/health`: Health check endpoint

## Technologies

- **Frontend**: React 18, Vite, Axios
- **Backend**: Flask 3.0, PySpark 3.5
- **Data Processing**: Apache Spark (distributed computing)
- **Styling**: CSS3 with responsive design

## Notes

- Java 8+ is required for PySpark
- The application uses Spark in local mode for simplicity
- Sample data includes 3 panels across 2 plants for 2 days
- Efficiency is calculated as power_output / irradiance

## Customization

- Adjust the efficiency threshold in the UI (0.0 - 1.0)
- Modify Spark configuration in `app.py` for larger datasets
- Customize styling in `App.css` and `index.css`
