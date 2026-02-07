/**
 * API client for backend communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

/**
 * Upload a document (PDF or DOCX)
 */
export const uploadDocument = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/api/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    return response.data;
};

/**
 * Query the HR assistant
 */
export const queryAssistant = async (question) => {
    const response = await apiClient.post('/api/query', { question });
    return response.data;
};

/**
 * Health check
 */
export const healthCheck = async () => {
    const response = await apiClient.get('/api/health');
    return response.data;
};

export default apiClient;
