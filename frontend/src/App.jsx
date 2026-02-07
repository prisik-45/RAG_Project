import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

function App() {
    const [uploadedFile, setUploadedFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [uploadError, setUploadError] = useState(null);

    const [messages, setMessages] = useState([]);
    const [inputMessage, setInputMessage] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const [isDragging, setIsDragging] = useState(false);

    // Handle file upload
    const handleFileUpload = async (file) => {
        if (!file) return;

        setUploading(true);
        setUploadError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post(`${API_BASE_URL}/api/upload`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });

            setUploadedFile({
                name: file.name,
                size: file.size,
                chunks: response.data.chunks_created,
                vectors: response.data.vectors_upserted
            });

            // Add welcome message
            setMessages([{
                role: 'assistant',
                content: `✅ Successfully processed **${file.name}**! I've analyzed the document and I'm ready to answer your questions about it. What would you like to know?`
            }]);

        } catch (error) {
            setUploadError(error.response?.data?.detail || 'Failed to upload file');
        } finally {
            setUploading(false);
        }
    };

    // Handle drag and drop
    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = () => {
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);

        const file = e.dataTransfer.files[0];
        if (file && (file.type === 'application/pdf' || file.name.endsWith('.docx'))) {
            handleFileUpload(file);
        }
    };

    const handleFileSelect = (e) => {
        const file = e.target.files[0];
        if (file) {
            handleFileUpload(file);
        }
    };

    // Handle chat
    const handleSendMessage = async () => {
        if (!inputMessage.trim() || isLoading) return;

        const userMessage = inputMessage.trim();
        setInputMessage('');

        // Add user message
        setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
        setIsLoading(true);

        try {
            console.log('Sending query:', userMessage);
            const response = await axios.post(`${API_BASE_URL}/api/query`, {
                question: userMessage
            });

            console.log('Received response:', response.data);

            // Add assistant response
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: response.data.answer || 'No answer received',
                sources: response.data.sources || []
            }]);

        } catch (error) {
            console.error('Query error:', error);
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: `❌ Error: ${error.response?.data?.detail || error.message || 'Failed to get response'}`,
                error: true
            }]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    return (
        <div className="app-container">
            {/* Header */}
            <header className="app-header">
                <div className="header-content">
                    <h1 className="app-title">
                        <span className="title-icon">🤖</span>
                        HR Assistant
                    </h1>
                    {uploadedFile && (
                        <div className="uploaded-file-badge">
                            <span className="file-icon">📄</span>
                            <span className="file-name">{uploadedFile.name}</span>
                            <span className="file-status">✓</span>
                        </div>
                    )}
                </div>
            </header>

            {/* Main Content */}
            <main className="app-main">
                {!uploadedFile ? (
                    /* Upload Section */
                    <div className="upload-section">
                        <div className="upload-container">
                            <div className="upload-header">
                                <h2>Welcome to HR Assistant</h2>
                                <p className="text-muted">Upload a document to get started</p>
                            </div>

                            <div
                                className={`upload-dropzone ${isDragging ? 'dragging' : ''} ${uploading ? 'uploading' : ''}`}
                                onDragOver={handleDragOver}
                                onDragLeave={handleDragLeave}
                                onDrop={handleDrop}
                            >
                                {uploading ? (
                                    <div className="upload-progress">
                                        <div className="spinner-large"></div>
                                        <p>Processing your document...</p>
                                    </div>
                                ) : (
                                    <>
                                        <div className="upload-icon">📁</div>
                                        <h3>Drag and drop your file here</h3>
                                        <p className="text-muted">or</p>
                                        <label className="btn btn-primary">
                                            <input
                                                type="file"
                                                accept=".pdf,.docx"
                                                onChange={handleFileSelect}
                                                style={{ display: 'none' }}
                                            />
                                            Choose File
                                        </label>
                                        <p className="text-small text-muted mt-md">
                                            Supported formats: PDF, DOCX (max 10MB)
                                        </p>
                                    </>
                                )}
                            </div>

                            {uploadError && (
                                <div className="upload-error">
                                    <span>⚠️</span>
                                    <span>{uploadError}</span>
                                </div>
                            )}
                        </div>
                    </div>
                ) : (
                    /* Chat Section */
                    <div className="chat-section">
                        <div className="messages-container">
                            {messages.map((msg, idx) => (
                                <div key={idx} className={`message message-${msg.role}`}>
                                    <div className="message-avatar">
                                        {msg.role === 'user' ? '👤' : '🤖'}
                                    </div>
                                    <div className="message-content">
                                        <div className="message-text">
                                            {String(msg.content || '')}
                                        </div>
                                        {msg.sources && Array.isArray(msg.sources) && msg.sources.length > 0 && (
                                            <div className="message-sources">
                                                <p className="sources-title">Sources:</p>
                                                {msg.sources.map((source, i) => (
                                                    <div key={i} className="source-item">
                                                        <span className="source-icon">📄</span>
                                                        <span className="source-text">{String(source || '')}</span>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}

                            {isLoading && (
                                <div className="message message-assistant">
                                    <div className="message-avatar">🤖</div>
                                    <div className="message-content">
                                        <div className="typing-indicator">
                                            <span></span>
                                            <span></span>
                                            <span></span>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Input Area */}
                        <div className="input-container">
                            <div className="input-wrapper">
                                <textarea
                                    value={inputMessage}
                                    onChange={(e) => setInputMessage(e.target.value)}
                                    onKeyPress={handleKeyPress}
                                    placeholder="Ask a question about your document..."
                                    rows="1"
                                    disabled={isLoading}
                                />
                                <button
                                    className="btn btn-primary send-button"
                                    onClick={handleSendMessage}
                                    disabled={!inputMessage.trim() || isLoading}
                                >
                                    {isLoading ? <div className="spinner"></div> : '→'}
                                </button>
                            </div>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;
