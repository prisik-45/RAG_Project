/**
 * Document Upload Component
 */
import React, { useState, useRef } from 'react';
import { FaUpload, FaFileAlt, FaCheckCircle, FaTimesCircle } from 'react-icons/fa';
import LoadingSpinner from './LoadingSpinner';
import { uploadDocument } from '../services/api';
import './DocumentUpload.css';

const DocumentUpload = () => {
    const [file, setFile] = useState(null);
    const [isUploading, setIsUploading] = useState(false);
    const [uploadStatus, setUploadStatus] = useState(null); // 'success' | 'error' | null
    const [uploadMessage, setUploadMessage] = useState('');
    const [uploadDetails, setUploadDetails] = useState(null);
    const [isDragging, setIsDragging] = useState(false);
    const fileInputRef = useRef(null);

    const handleFileSelect = (selectedFile) => {
        // Validate file type
        const validTypes = ['.pdf', '.docx', '.doc'];
        const fileExtension = selectedFile.name.substring(selectedFile.name.lastIndexOf('.')).toLowerCase();

        if (!validTypes.includes(fileExtension)) {
            setUploadStatus('error');
            setUploadMessage('Invalid file type. Please upload a PDF or DOCX file.');
            return;
        }

        // Validate file size (10MB max)
        const maxSize = 10 * 1024 * 1024;
        if (selectedFile.size > maxSize) {
            setUploadStatus('error');
            setUploadMessage('File size exceeds 10MB limit.');
            return;
        }

        setFile(selectedFile);
        setUploadStatus(null);
        setUploadMessage('');
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);

        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile) {
            handleFileSelect(droppedFile);
        }
    };

    const handleFileInputChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            handleFileSelect(selectedFile);
        }
    };

    const handleUpload = async () => {
        if (!file || isUploading) return;

        setIsUploading(true);
        setUploadStatus(null);
        setUploadMessage('');

        try {
            const response = await uploadDocument(file);

            setUploadStatus('success');
            setUploadMessage(response.message);
            setUploadDetails({
                filename: response.filename,
                chunks: response.chunks_created,
                vectors: response.vectors_upserted,
            });

            // Reset file after successful upload
            setTimeout(() => {
                setFile(null);
                if (fileInputRef.current) {
                    fileInputRef.current.value = '';
                }
            }, 3000);

        } catch (error) {
            console.error('Upload error:', error);
            setUploadStatus('error');
            setUploadMessage(error.response?.data?.detail || 'Failed to upload document. Please try again.');
        } finally {
            setIsUploading(false);
        }
    };

    return (
        <div className="document-upload">
            <div className="upload-header">
                <h2>Upload HR Documents</h2>
                <p className="text-secondary">
                    Upload PDF or DOCX files containing HR policies, handbooks, or guidelines.
                </p>
            </div>

            <div
                className={`upload-dropzone ${isDragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
            >
                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.docx,.doc"
                    onChange={handleFileInputChange}
                    style={{ display: 'none' }}
                />

                {!file ? (
                    <>
                        <FaUpload className="upload-icon" />
                        <p className="upload-text">
                            <strong>Click to upload</strong> or drag and drop
                        </p>
                        <p className="upload-hint">PDF or DOCX (max 10MB)</p>
                    </>
                ) : (
                    <>
                        <FaFileAlt className="file-icon" />
                        <p className="file-name">{file.name}</p>
                        <p className="file-size">{(file.size / 1024).toFixed(2)} KB</p>
                    </>
                )}
            </div>

            {file && !isUploading && uploadStatus !== 'success' && (
                <button
                    className="btn btn-primary upload-btn"
                    onClick={handleUpload}
                >
                    <FaUpload />
                    Upload Document
                </button>
            )}

            {isUploading && (
                <div className="upload-loading">
                    <LoadingSpinner size="md" text="Processing document..." />
                </div>
            )}

            {uploadStatus && (
                <div className={`upload-status ${uploadStatus}`}>
                    {uploadStatus === 'success' ? (
                        <>
                            <FaCheckCircle className="status-icon" />
                            <div className="status-content">
                                <p className="status-message">{uploadMessage}</p>
                                {uploadDetails && (
                                    <div className="upload-details">
                                        <div className="detail-item">
                                            <span className="detail-label">File:</span>
                                            <span className="detail-value">{uploadDetails.filename}</span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Chunks created:</span>
                                            <span className="detail-value">{uploadDetails.chunks}</span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Vectors stored:</span>
                                            <span className="detail-value">{uploadDetails.vectors}</span>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </>
                    ) : (
                        <>
                            <FaTimesCircle className="status-icon" />
                            <p className="status-message">{uploadMessage}</p>
                        </>
                    )}
                </div>
            )}
        </div>
    );
};

export default DocumentUpload;
