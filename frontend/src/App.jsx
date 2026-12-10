
import React, { useEffect, useState } from "react";

import {
    Brain,
    GraduationCap,
    Users,
    TrendingUp,
    Activity,
    LayoutDashboard,
    History,
    Sparkles,
    RefreshCw,
    AlertCircle,
    CheckCircle,
    XCircle
} from "lucide-react";

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    CartesianGrid
} from "recharts";

import {
    checkHealth,
    predictStudent,
    explainPrediction,
    getHistory,
    getAnalytics,
    getModelMetrics
} from "./api";


const initialForm = {

    first_term_gpa: "3.0",

    second_term_gpa: "3.0",

    funding: "2",

    fast_track: "2",

    coop: "2",

    previous_education: "1",

    high_school_average: "80",

    math_score: "30",

    english_grade: "8"
};


function App() {

    const [form, setForm] = useState(initialForm);

    const [result, setResult] = useState(null);

    const [explanation, setExplanation] = useState("");

    const [history, setHistory] = useState([]);

    const [analytics, setAnalytics] = useState(null);

    const [metrics, setMetrics] = useState(null);

    const [loading, setLoading] = useState(false);

    const [explaining, setExplaining] = useState(false);

    const [error, setError] = useState("");

    const [apiStatus, setApiStatus] = useState(false);

    const [activePage, setActivePage] = useState("dashboard");


    useEffect(() => {

        loadDashboard();

    }, []);


    async function loadDashboard() {

        try {

            await checkHealth();

            setApiStatus(true);

            const [
                historyData,
                analyticsData,
                metricsData
            ] = await Promise.all([
                getHistory(),
                getAnalytics(),
                getModelMetrics()
            ]);

            setHistory(historyData);

            setAnalytics(analyticsData);

            setMetrics(metricsData);

        } catch (err) {

            setApiStatus(false);

            console.error(err);

        }
    }


    function handleChange(event) {

        const { name, value } = event.target;

        setForm(previous => ({
            ...previous,
            [name]: value
        }));
    }


    async function handlePrediction(event) {

        event.preventDefault();

        setLoading(true);

        setError("");

        setResult(null);

        setExplanation("");


        try {

            const student = {

                first_term_gpa:
                    Number(form.first_term_gpa),

                second_term_gpa:
                    form.second_term_gpa === ""
                        ? null
                        : Number(form.second_term_gpa),

                funding: Number(form.funding),

                fast_track: Number(form.fast_track),

                coop: Number(form.coop),

                previous_education:
                    Number(form.previous_education),

                high_school_average:
                    form.high_school_average === ""
                        ? null
                        : Number(form.high_school_average),

                math_score:
                    form.math_score === ""
                        ? null
                        : Number(form.math_score),

                english_grade:
                    Number(form.english_grade)
            };


            const prediction = await predictStudent(student);

            setResult(prediction);

            setActivePage("prediction");

            await loadDashboard();

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "Unable to generate prediction. Check the backend."
            );

        } finally {

            setLoading(false);

        }
    }


    async function handleExplanation() {

        if (!result) return;

        setExplaining(true);

        setError("");

        try {

            const response = await explainPrediction(result);

            setExplanation(response.explanation);

        } catch (err) {

            setError(
                "Unable to generate the AI explanation."
            );

        } finally {

            setExplaining(false);

        }
    }


    function resetForm() {

        setForm(initialForm);

        setResult(null);

        setExplanation("");

        setError("");

    }


    const SelectField = ({
        label,
        name,
        options
    }) => (

        <div className="form-group">

            <label htmlFor={name}>
                {label}
            </label>

            <select
                id={name}
                name={name}
                value={form[name]}
                onChange={handleChange}
                required
            >

                {options.map(option => (

                    <option
                        key={option.value}
                        value={option.value}
                    >
                        {option.label}
                    </option>

                ))}

            </select>

        </div>
    );


    const NumberField = ({
        label,
        name,
        min,
        max,
        step,
        required = false
    }) => (

        <div className="form-group">

            <label htmlFor={name}>
                {label}
            </label>

            <input
                id={name}
                type="number"
                name={name}
                value={form[name]}
                min={min}
                max={max}
                step={step}
                required={required}
                onChange={handleChange}
                placeholder="Leave blank if unavailable"
            />

        </div>
    );


    return (

        <div className="app-container">

            <aside className="sidebar">

                <div className="brand">

                    <div className="brand-icon">
                        <Brain size={28} />
                    </div>

                    <div>
                        <h2>SSIS</h2>
                        <span>Student Intelligence</span>
                    </div>

                </div>


                <nav>

                    <button
                        className={
                            activePage === "dashboard"
                                ? "nav-item active"
                                : "nav-item"
                        }
                        onClick={() => setActivePage("dashboard")}
                    >
                        <LayoutDashboard size={19} />
                        Dashboard
                    </button>


                    <button
                        className={
                            activePage === "prediction"
                                ? "nav-item active"
                                : "nav-item"
                        }
                        onClick={() => setActivePage("prediction")}
                    >
                        <Brain size={19} />
                        Predictions
                    </button>


                    <button
                        className={
                            activePage === "history"
                                ? "nav-item active"
                                : "nav-item"
                        }
                        onClick={() => setActivePage("history")}
                    >
                        <History size={19} />
                        Prediction History
                    </button>

                </nav>


                <div className="sidebar-bottom">

                    <div className="connection-status">

                        <span
                            className={
                                apiStatus
                                    ? "status-dot online"
                                    : "status-dot offline"
                            }
                        />

                        {apiStatus
                            ? "Backend Connected"
                            : "Backend Disconnected"}

                    </div>

                    <small>
                        COMP258 Group Project
                    </small>

                </div>

            </aside>


            <main className="main-content">

                <header className="topbar">

                    <div>
                        <h1>
                            {activePage === "dashboard"
                                ? "Dashboard"
                                : activePage === "prediction"
                                    ? "Student Predictions"
                                    : "Prediction History"}
                        </h1>

                        <p>
                            Academic performance and student success analytics
                        </p>
                    </div>


                    <button
                        className="refresh-button"
                        onClick={loadDashboard}
                    >
                        <RefreshCw size={17} />
                        Refresh
                    </button>

                </header>


                {error && (

                    <div className="error-message">
                        <AlertCircle size={18} />
                        {String(error)}
                    </div>

                )}


                {activePage === "dashboard" && (

                    <>

                        <section className="welcome-section">

                            <div>
                                <h2>
                                    Welcome to Student Success Intelligence
                                </h2>

                                <p>
                                    Monitor academic outcomes and generate
                                    neural-network predictions.
                                </p>
                            </div>

                            <Brain size={58} />

                        </section>


                        <section className="stats-grid">

                            <div className="stat-card">

                                <div className="stat-icon blue">
                                    <Activity />
                                </div>

                                <div>
                                    <p>Total Predictions</p>

                                    <h2>
                                        {analytics?.total_predictions ?? 0}
                                    </h2>
                                </div>

                            </div>


                            <div className="stat-card">

                                <div className="stat-icon green">
                                    <CheckCircle />
                                </div>

                                <div>
                                    <p>Predicted Persisted</p>

                                    <h2>
                                        {analytics?.predicted_persisted ?? 0}
                                    </h2>
                                </div>

                            </div>


                            <div className="stat-card">

                                <div className="stat-icon red">
                                    <AlertCircle />
                                </div>

                                <div>
                                    <p>Predicted At Risk</p>

                                    <h2>
                                        {analytics?.predicted_at_risk ?? 0}
                                    </h2>
                                </div>

                            </div>


                            <div className="stat-card">

                                <div className="stat-icon purple">
                                    <TrendingUp />
                                </div>

                                <div>
                                    <p>Average Predicted GPA</p>

                                    <h2>
                                        {analytics?.average_predicted_gpa ?? 0}
                                    </h2>
                                </div>

                            </div>

                        </section>


                        <section className="dashboard-grid">

                            <div className="panel">

                                <div className="panel-header">
                                    <h3>Prediction Overview</h3>
                                    <Activity size={20} />
                                </div>


                                <ResponsiveContainer
                                    width="100%"
                                    height={280}
                                >

                                    <BarChart
                                        data={[
                                            {
                                                name: "Persisted",
                                                students:
                                                    analytics?.predicted_persisted ?? 0
                                            },
                                            {
                                                name: "At Risk",
                                                students:
                                                    analytics?.predicted_at_risk ?? 0
                                            }
                                        ]}
                                    >

                                        <CartesianGrid strokeDasharray="3 3" />

                                        <XAxis dataKey="name" />

                                        <YAxis allowDecimals={false} />

                                        <Tooltip />

                                        <Bar
                                            dataKey="students"
                                            fill="#4778dc"
                                            radius={[6, 6, 0, 0]}
                                        />

                                    </BarChart>

                                </ResponsiveContainer>

                            </div>


                            <div className="panel">

                                <div className="panel-header">
                                    <h3>Machine Learning Models</h3>
                                    <Brain size={20} />
                                </div>


                                <div className="model-information">

                                    <div>
                                        <span>Classification Model</span>
                                        <strong>MLP Classifier</strong>
                                    </div>

                                    <div>
                                        <span>Regression Model</span>
                                        <strong>MLP Regressor</strong>
                                    </div>

                                    <div>
                                        <span>Persistence Accuracy</span>
                                        <strong>
                                            {metrics
                                                ? `${(metrics.classification.accuracy * 100).toFixed(2)}%`
                                                : "Loading..."}
                                        </strong>
                                    </div>

                                    <div>
                                        <span>Regression MAE</span>
                                        <strong>
                                            {metrics
                                                ? metrics.regression.mae.toFixed(3)
                                                : "Loading..."}
                                        </strong>
                                    </div>

                                </div>

                            </div>

                        </section>


                        <section className="panel quick-action">

                            <div>
                                <h3>Generate a New Prediction</h3>

                                <p>
                                    Enter academic information to estimate
                                    student persistence and GPA.
                                </p>
                            </div>

                            <button
                                className="primary-button"
                                onClick={() => setActivePage("prediction")}
                            >
                                Start Prediction
                            </button>

                        </section>

                    </>

                )}


                {activePage === "prediction" && (

                    <section className="panel prediction-panel">

                        <div className="panel-header">

                            <div>
                                <h2>Student Information</h2>

                                <p>
                                    Enter the academic information below.
                                </p>
                            </div>

                            <GraduationCap size={28} />

                        </div>


                        <form onSubmit={handlePrediction}>

                            <div className="form-section">

                                <h3>Academic Performance</h3>

                                <div className="form-grid">

                                    <NumberField
                                        label="First Term GPA"
                                        name="first_term_gpa"
                                        min="0"
                                        max="4.5"
                                        step="0.01"
                                        required
                                    />

                                    <NumberField
                                        label="Second Term GPA (optional)"
                                        name="second_term_gpa"
                                        min="0"
                                        max="4.5"
                                        step="0.01"
                                    />

                                    <NumberField
                                        label="High School Average"
                                        name="high_school_average"
                                        min="0"
                                        max="110"
                                        step="0.1"
                                    />

                                    <NumberField
                                        label="Math Score"
                                        name="math_score"
                                        min="0"
                                        max="50"
                                        step="0.1"
                                    />

                                </div>

                            </div>


                            <div className="form-section">

                                <h3>Program Information</h3>

                                <div className="form-grid">

                                    <SelectField
                                        label="Funding"
                                        name="funding"
                                        options={[
                                            { value: "1", label: "Apprentice_PS" },
                                            { value: "2", label: "GPOG_FT" },
                                            { value: "3", label: "International Offshore" },
                                            { value: "4", label: "International Regular" },
                                            { value: "5", label: "International Transfer" },
                                            { value: "6", label: "Joint Program Ryerson" },
                                            { value: "7", label: "Joint Program UTSC" },
                                            { value: "8", label: "Second Career Program" },
                                            { value: "9", label: "Work Safety Insurance Board" }
                                        ]}
                                    />


                                    <SelectField
                                        label="Fast Track"
                                        name="fast_track"
                                        options={[
                                            { value: "1", label: "Yes" },
                                            { value: "2", label: "No" }
                                        ]}
                                    />


                                    <SelectField
                                        label="Co-op"
                                        name="coop"
                                        options={[
                                            { value: "1", label: "Yes" },
                                            { value: "2", label: "No" }
                                        ]}
                                    />


                                    <SelectField
                                        label="Previous Education"
                                        name="previous_education"
                                        options={[
                                            { value: "1", label: "High School" },
                                            { value: "2", label: "Post-Secondary" },
                                            { value: "0", label: "Other / Unknown" }
                                        ]}
                                    />


                                    <SelectField
                                        label="English Grade"
                                        name="english_grade"
                                        options={[
                                            { value: "1", label: "Level 130" },
                                            { value: "2", label: "Level 131" },
                                            { value: "3", label: "Level 140" },
                                            { value: "4", label: "Level 141" },
                                            { value: "5", label: "Level 150" },
                                            { value: "6", label: "Level 151" },
                                            { value: "7", label: "Level 160" },
                                            { value: "8", label: "Level 161" },
                                            { value: "9", label: "Level 170" },
                                            { value: "10", label: "Level 171" },
                                            { value: "11", label: "Level 180" }
                                        ]}
                                    />

                                </div>

                            </div>


                            <div className="form-actions">

                                <button
                                    type="button"
                                    className="secondary-button"
                                    onClick={resetForm}
                                >
                                    Reset
                                </button>


                                <button
                                    type="submit"
                                    className="primary-button"
                                    disabled={loading}
                                >

                                    {loading
                                        ? "Processing..."
                                        : "Generate Prediction"}

                                </button>

                            </div>

                        </form>


                        {result && (

                            <div className="result-section">

                                <h2>
                                    <Brain size={24} />
                                    Neural Network Results
                                </h2>


                                <div className="result-grid">

                                    <div className="result-card">

                                        <span>Persistence Prediction</span>

                                        <h2>
                                            {result.persistence_prediction === 1
                                                ? "Likely to Persist"
                                                : "At Risk"}
                                        </h2>

                                        <p>
                                            {(
                                                result.persistence_probability * 100
                                            ).toFixed(2)}% predicted persistence probability
                                        </p>

                                    </div>


                                    <div className="result-card">

                                        <span>Predicted Second-Term GPA</span>

                                        <h2>
                                            {result.predicted_second_term_gpa}
                                            / 4.5
                                        </h2>

                                        <p>
                                            Estimated academic performance
                                        </p>

                                    </div>

                                </div>


                                <div className="explanation-panel">

                                    <div className="panel-header">

                                        <h3>
                                            <Sparkles size={21} />
                                            Generative AI Explanation
                                        </h3>

                                    </div>


                                    {!explanation && (

                                        <button
                                            className="primary-button"
                                            onClick={handleExplanation}
                                            disabled={explaining}
                                        >

                                            {explaining
                                                ? "Generating Explanation..."
                                                : "Explain My Results"}

                                        </button>

                                    )}


                                    {explanation && (

                                        <p className="explanation-text">
                                            {explanation}
                                        </p>

                                    )}

                                </div>


                                <div className="disclaimer">

                                    Predictions are estimates based on
                                    historical data. They should not be used
                                    as the sole basis for academic decisions.
                                    Human review is required.

                                </div>

                            </div>

                        )}

                    </section>

                )}


                {activePage === "history" && (

                    <section className="panel">

                        <div className="panel-header">
                            <h2>Previous Predictions</h2>
                            <History size={22} />
                        </div>


                        {history.length === 0 ? (

                            <p className="empty-state">
                                No predictions have been recorded yet.
                            </p>

                        ) : (

                            <div className="table-wrapper">

                                <table>

                                    <thead>

                                        <tr>
                                            <th>ID</th>
                                            <th>First Term GPA</th>
                                            <th>Predicted GPA</th>
                                            <th>Persistence</th>
                                            <th>Probability</th>
                                            <th>Date</th>
                                        </tr>

                                    </thead>


                                    <tbody>

                                        {history.map(record => (

                                            <tr key={record.id}>

                                                <td>{record.id}</td>

                                                <td>
                                                    {record.first_term_gpa}
                                                </td>

                                                <td>
                                                    {record.predicted_second_term_gpa}
                                                </td>

                                                <td>

                                                    {record.persistence_prediction === 1
                                                        ? "Persisted"
                                                        : "At Risk"}

                                                </td>

                                                <td>
                                                    {(
                                                        record.persistence_probability * 100
                                                    ).toFixed(1)}%
                                                </td>

                                                <td>
                                                    {record.created_at
                                                        ? new Date(
                                                            record.created_at
                                                        ).toLocaleString()
                                                        : "N/A"}
                                                </td>

                                            </tr>

                                        ))}

                                    </tbody>

                                </table>

                            </div>

                        )}

                    </section>

                )}


                <footer>

                    Student Success Intelligence System

                    <span>
                        COMP258 Neural Networks Group Project
                    </span>

                </footer>

            </main>

        </div>

    );

}

export default App;
