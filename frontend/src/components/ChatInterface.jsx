/**
 * Chat Interface Component
 */
import React, { useState, useRef, useEffect } from 'react';
import { FaPaperPlane } from 'react-icons/fa';
import Message from './Message';
import LoadingSpinner from './LoadingSpinner';
import { queryAssistant } from '../services/api';
import './ChatInterface.css';

const ChatInterface = () => {
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: 'Hello! I\'m your HR Assistant. I can help answer questions about company policies, benefits, vacation time, and more. Upload HR documents using the "Upload" tab, then ask me anything!',
            timestamp: new Date().toISOString(),
        }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);
    const inputRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!input.trim() || isLoading) return;

        const userMessage = {
            role: 'user',
            content: input.trim(),
            timestamp: new Date().toISOString(),
        };

        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        try {
            const response = await queryAssistant(input.trim());

            const assistantMessage = {
                role: 'assistant',
                content: response.answer,
                sources: response.sources,
                timestamp: new Date().toISOString(),
            };

            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            console.error('Error querying assistant:', error);

            const errorMessage = {
                role: 'assistant',
                content: `Sorry, I encountered an error: ${error.response?.data?.detail || error.message}. Please make sure the backend is running and try again.`,
                timestamp: new Date().toISOString(),
            };

            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
            inputRef.current?.focus();
        }
    };

    return (
        <div className="chat-interface">
            <div className="chat-messages">
                {messages.map((message, index) => (
                    <Message key={index} message={message} />
                ))}

                {isLoading && (
                    <div className="loading-message fade-in">
                        <LoadingSpinner size="sm" text="Thinking..." />
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            <form className="chat-input-form" onSubmit={handleSubmit}>
                <input
                    ref={inputRef}
                    type="text"
                    className="input chat-input"
                    placeholder="Ask a question about HR policies..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    disabled={isLoading}
                />
                <button
                    type="submit"
                    className="btn btn-primary chat-send-btn"
                    disabled={!input.trim() || isLoading}
                >
                    <FaPaperPlane />
                    <span>Send</span>
                </button>
            </form>
        </div>
    );
};

export default ChatInterface;
