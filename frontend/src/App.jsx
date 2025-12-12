import { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_URL = 'http://localhost:5000/api'

function App() {
  const [file, setFile] = useState(null)
  const [threshold, setThreshold] = useState(0.7)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [results, setResults] = useState(null)
  const [activeTab, setActiveTab] = useState('panel')

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
    setError(null)
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a CSV file')
      return
    }

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('threshold', threshold)

    try {
      const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      setResults(response.data)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to process file')
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async (reportType, data) => {
    try {
      const response = await axios.post(
        `${API_URL}/export/${reportType}`,
        { data },
        { responseType: 'blob' }
      )

      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `${reportType}_${Date.now()}.csv`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (err) {
      setError('Failed to export CSV')
    }
  }

  return (
    <div className="App">
      <header>
        <h1>☀️ Solar Panel Energy Analyzer</h1>
        <p>Upload solar panel data to analyze efficiency and energy production</p>
      </header>

      <main>
        <div className="upload-section">
          <div className="form-group">
            <label htmlFor="file-upload">Select CSV File:</label>
            <input
              id="file-upload"
              type="file"
              accept=".csv"
              onChange={handleFileChange}
            />
            {file && <span className="file-name">📄 {file.name}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="threshold">Efficiency Threshold:</label>
            <input
              id="threshold"
              type="number"
              min="0"
              max="1"
              step="0.1"
              value={threshold}
              onChange={(e) => setThreshold(parseFloat(e.target.value))}
            />
            <small>Low efficiency is below this threshold</small>
          </div>

          <button onClick={handleUpload} disabled={loading || !file}>
            {loading ? 'Processing...' : 'Analyze Data'}
          </button>
        </div>

        {error && <div className="error">❌ {error}</div>}

        {results && (
          <div className="results-section">
            <div className="stats-cards">
              <div className="stat-card">
                <h3>{results.stats.total_panels}</h3>
                <p>Total Panels</p>
              </div>
              <div className="stat-card">
                <h3>{results.stats.total_plants}</h3>
                <p>Total Plants</p>
              </div>
              <div className="stat-card alert">
                <h3>{results.stats.low_efficiency_count}</h3>
                <p>Low Efficiency Days</p>
              </div>
            </div>

            <div className="tabs">
              <button
                className={activeTab === 'panel' ? 'active' : ''}
                onClick={() => setActiveTab('panel')}
              >
                Panel Summary
              </button>
              <button
                className={activeTab === 'plant' ? 'active' : ''}
                onClick={() => setActiveTab('plant')}
              >
                Plant Summary
              </button>
              <button
                className={activeTab === 'low-eff' ? 'active' : ''}
                onClick={() => setActiveTab('low-eff')}
              >
                Low Efficiency Days
              </button>
            </div>

            {activeTab === 'panel' && (
              <div className="table-container">
                <div className="table-header">
                  <h2>Daily Panel Summary</h2>
                  <button onClick={() => handleExport('panel_summary', results.panel_summary)}>
                    📥 Export CSV
                  </button>
                </div>
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Panel ID</th>
                        <th>Plant ID</th>
                        <th>Daily Energy (kWh)</th>
                        <th>Avg Efficiency</th>
                        <th>Min Efficiency</th>
                        <th>Max Efficiency</th>
                      </tr>
                    </thead>
                    <tbody>
                      {results.panel_summary.slice(0, 50).map((row, idx) => (
                        <tr key={idx}>
                          <td>{row.date}</td>
                          <td>{row.panel_id}</td>
                          <td>{row.plant_id}</td>
                          <td>{row.daily_energy_kwh?.toFixed(2)}</td>
                          <td>{row.avg_efficiency?.toFixed(3)}</td>
                          <td>{row.min_efficiency?.toFixed(3)}</td>
                          <td>{row.max_efficiency?.toFixed(3)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {results.panel_summary.length > 50 && (
                    <p className="info">Showing first 50 rows of {results.panel_summary.length} total</p>
                  )}
                </div>
              </div>
            )}

            {activeTab === 'plant' && (
              <div className="table-container">
                <div className="table-header">
                  <h2>Daily Plant Summary</h2>
                  <button onClick={() => handleExport('plant_summary', results.plant_summary)}>
                    📥 Export CSV
                  </button>
                </div>
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Plant ID</th>
                        <th>Daily Energy (kWh)</th>
                        <th>Avg Efficiency</th>
                        <th>Avg Power</th>
                        <th>Avg Irradiance</th>
                      </tr>
                    </thead>
                    <tbody>
                      {results.plant_summary.map((row, idx) => (
                        <tr key={idx}>
                          <td>{row.date}</td>
                          <td>{row.plant_id}</td>
                          <td>{row.daily_energy_kwh?.toFixed(2)}</td>
                          <td>{row.avg_efficiency?.toFixed(3)}</td>
                          <td>{row.avg_power?.toFixed(2)}</td>
                          <td>{row.avg_irradiance?.toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {activeTab === 'low-eff' && (
              <div className="table-container">
                <div className="table-header">
                  <h2>Low Efficiency Days (Below {threshold})</h2>
                  <button onClick={() => handleExport('low_efficiency', results.low_efficiency_days)}>
                    📥 Export CSV
                  </button>
                </div>
                {results.low_efficiency_days.length > 0 ? (
                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          <th>Date</th>
                          <th>Panel ID</th>
                          <th>Plant ID</th>
                          <th>Daily Energy (kWh)</th>
                          <th>Avg Efficiency</th>
                        </tr>
                      </thead>
                      <tbody>
                        {results.low_efficiency_days.map((row, idx) => (
                          <tr key={idx} className="warning-row">
                            <td>{row.date}</td>
                            <td>{row.panel_id}</td>
                            <td>{row.plant_id}</td>
                            <td>{row.daily_energy_kwh?.toFixed(2)}</td>
                            <td>{row.avg_efficiency?.toFixed(3)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="success">
                    ✅ No low efficiency days detected! All panels are performing well.
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}

export default App
