
import axios from "axios";

const API = axios.create({
    baseURL: "http://localhost:8000",
    headers: {
        "Content-Type": "application/json"
    }
});


export const checkHealth = async () => {

    const response = await API.get("/api/health");

    return response.data;
};


export const predictStudent = async (student) => {

    const response = await API.post(
        "/api/predict",
        student
    );

    return response.data;
};


export const explainPrediction = async (results) => {

    const response = await API.post(
        "/api/explain",
        {
            persistence_prediction:
                results.persistence_prediction,

            persistence_probability:
                results.persistence_probability,

            predicted_second_term_gpa:
                results.predicted_second_term_gpa
        }
    );

    return response.data;
};


export const getHistory = async () => {

    const response = await API.get("/api/history");

    return response.data;
};


export const getAnalytics = async () => {

    const response = await API.get("/api/analytics");

    return response.data;
};


export const getModelMetrics = async () => {

    const response = await API.get(
        "/api/model-metrics"
    );

    return response.data;
};
