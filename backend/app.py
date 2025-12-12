from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import os
import tempfile
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)

# Try to initialize Spark, fallback to pandas if Java not available
USE_SPARK = False
try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, sum as spark_sum, avg, min as spark_min, max as spark_max, to_date, date_format
    
    spark = SparkSession.builder \
        .appName("SolarPanelAnalysis") \
        .master("local[*]") \
        .config("spark.driver.memory", "2g") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    USE_SPARK = True
    print("✓ Using PySpark for data processing")
except Exception as e:
    print("⚠ PySpark not available (Java required). Using pandas instead.")
    print("  Install Java 8+ to enable PySpark: https://adoptium.net/")
    USE_SPARK = False

def process_solar_data_spark(file_path, efficiency_threshold=0.7):
    """
    Process solar panel CSV data using PySpark
    Expected CSV columns: timestamp, panel_id, plant_id, power_output, irradiance
    """
    # Read CSV
    df = spark.read.csv(file_path, header=True, inferSchema=True)
    
    # Convert timestamp to date
    df = df.withColumn("date", to_date(col("timestamp")))
    
    # Calculate efficiency (power_output / irradiance ratio)
    df = df.withColumn("efficiency", 
                       col("power_output") / (col("irradiance") + 0.001))  # Avoid division by zero
    
    # Daily summaries per panel
    daily_panel_summary = df.groupBy("date", "panel_id", "plant_id").agg(
        spark_sum("power_output").alias("daily_energy_kwh"),
        avg("efficiency").alias("avg_efficiency"),
        spark_min("efficiency").alias("min_efficiency"),
        spark_max("efficiency").alias("max_efficiency"),
        avg("power_output").alias("avg_power"),
        avg("irradiance").alias("avg_irradiance")
    )
    
    # Detect low-efficiency days
    low_efficiency_days = daily_panel_summary.filter(
        col("avg_efficiency") < efficiency_threshold
    )
    
    # Daily summaries per plant
    daily_plant_summary = df.groupBy("date", "plant_id").agg(
        spark_sum("power_output").alias("daily_energy_kwh"),
        avg("efficiency").alias("avg_efficiency"),
        avg("power_output").alias("avg_power"),
        avg("irradiance").alias("avg_irradiance")
    )
    
    return {
        'panel_summary': daily_panel_summary,
        'plant_summary': daily_plant_summary,
        'low_efficiency': low_efficiency_days
    }

def process_solar_data_pandas(file_path, efficiency_threshold=0.7):
    """
    Process solar panel CSV data using pandas (fallback when Java/Spark not available)
    Expected CSV columns: timestamp, panel_id, plant_id, power_output, irradiance
    """
    # Read CSV
    df = pd.read_csv(file_path)
    
    # Convert timestamp to date
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    
    # Calculate efficiency (power_output / irradiance ratio)
    df['efficiency'] = df['power_output'] / (df['irradiance'] + 0.001)  # Avoid division by zero
    
    # Daily summaries per panel
    daily_panel_summary = df.groupby(['date', 'panel_id', 'plant_id']).agg({
        'power_output': ['sum', 'mean'],
        'efficiency': ['mean', 'min', 'max'],
        'irradiance': 'mean'
    }).reset_index()
    
    daily_panel_summary.columns = [
        'date', 'panel_id', 'plant_id', 'daily_energy_kwh', 'avg_power',
        'avg_efficiency', 'min_efficiency', 'max_efficiency', 'avg_irradiance'
    ]
    
    # Detect low-efficiency days
    low_efficiency_days = daily_panel_summary[
        daily_panel_summary['avg_efficiency'] < efficiency_threshold
    ].copy()
    
    # Daily summaries per plant
    daily_plant_summary = df.groupby(['date', 'plant_id']).agg({
        'power_output': ['sum', 'mean'],
        'efficiency': 'mean',
        'irradiance': 'mean'
    }).reset_index()
    
    daily_plant_summary.columns = [
        'date', 'plant_id', 'daily_energy_kwh', 'avg_power',
        'avg_efficiency', 'avg_irradiance'
    ]
    
    return {
        'panel_summary': daily_panel_summary,
        'plant_summary': daily_plant_summary,
        'low_efficiency': low_efficiency_days
    }

def process_solar_data(file_path, efficiency_threshold=0.7):
    """Route to appropriate processing function based on availability"""
    if USE_SPARK:
        return process_solar_data_spark(file_path, efficiency_threshold)
    else:
        return process_solar_data_pandas(file_path, efficiency_threshold)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle CSV upload and process data"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'Only CSV files are allowed'}), 400
        
        # Get efficiency threshold from request
        threshold = float(request.form.get('threshold', 0.7))
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name
        
        # Process the data
        results = process_solar_data(tmp_path, threshold)
        
        # Convert to pandas for JSON response (if using Spark)
        if USE_SPARK:
            panel_summary_pd = results['panel_summary'].toPandas()
            plant_summary_pd = results['plant_summary'].toPandas()
            low_efficiency_pd = results['low_efficiency'].toPandas()
        else:
            panel_summary_pd = results['panel_summary']
            plant_summary_pd = results['plant_summary']
            low_efficiency_pd = results['low_efficiency']
        
        # Convert dates to string format
        for df in [panel_summary_pd, plant_summary_pd, low_efficiency_pd]:
            if 'date' in df.columns:
                df['date'] = df['date'].astype(str)
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        return jsonify({
            'success': True,
            'panel_summary': panel_summary_pd.to_dict(orient='records'),
            'plant_summary': plant_summary_pd.to_dict(orient='records'),
            'low_efficiency_days': low_efficiency_pd.to_dict(orient='records'),
            'stats': {
                'total_panels': panel_summary_pd['panel_id'].nunique(),
                'total_plants': plant_summary_pd['plant_id'].nunique(),
                'low_efficiency_count': len(low_efficiency_pd)
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/<report_type>', methods=['POST'])
def export_csv(report_type):
    """Export results as CSV"""
    try:
        data = request.json.get('data', [])
        
        if not data:
            return jsonify({'error': 'No data to export'}), 400
        
        # Create pandas DataFrame
        import pandas as pd
        df = pd.DataFrame(data)
        
        # Save to temporary file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_{timestamp}.csv"
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='w') as tmp:
            df.to_csv(tmp.name, index=False)
            tmp_path = tmp.name
        
        return send_file(
            tmp_path,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy', 
        'processing_engine': 'PySpark' if USE_SPARK else 'Pandas'
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🌞 Solar Panel Analyzer Backend")
    print("="*50)
    print(f"Processing Engine: {'PySpark ⚡' if USE_SPARK else 'Pandas 🐼'}")
    print("Server: http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000, use_reloader=False)
