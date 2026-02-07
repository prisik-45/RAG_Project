/**
 * Message Component - Individual chat message
 */
import React from 'react';
import { FaUser, FaRobot } from 'react-icons/fa';
import './Message.css';

const Message = ({ message }) => {
    const { role, content, sources, timestamp } = message;
    const isUser = role === 'user';

    return (
        <div className={`message ${isUser ? 'message-user' : 'message-assistant'} fade-in`}>
            <div className="message-icon">
                {isUser ? <FaUser /> : <FaRobot />}
            </div>

            <div className="message-content">
                <div className="message-header">
                    <span className="message-role">{isUser ? 'You' : 'HR Assistant'}</span>
                    {timestamp && (
                        <span className="message-time">
                            {new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                    )}
                </div>

                <div className="message-text">{content}</div>

                {sources && sources.length > 0 && (
                    <div className="message-sources">
                        <div className="sources-header">Sources:</div>
                        {sources.map((source, idx) => (
                            <div key={idx} className="source-item">
                                <div className="source-filename">
                                    📄 {source.metadata?.filename || 'Unknown'}
                                    <span className="source-score">
                                        {(source.score * 100).toFixed(0)}% match
                                    </span>
                                </div>
                                <div className="source-text">{source.text.substring(0, 150)}...</div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
};

export default Message;
