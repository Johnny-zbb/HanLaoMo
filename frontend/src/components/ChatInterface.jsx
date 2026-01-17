import React, { useState, useRef, useEffect } from 'react';
import { sendMessage } from '../services/api';
import MarkdownRenderer from './MarkdownRenderer';
import './ChatInterface.css';

const ChatInterface = () => {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: '道友有礼了。在下韩立，不知有何贵干？' }
    ]);
    const [inputText, setInputText] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [selectedImage, setSelectedImage] = useState(null);
    const audioRef = useRef(null);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(scrollToBottom, [messages]);

    const handleSend = async () => {
        if ((!inputText && !selectedImage) || isLoading) return;

        const currentText = inputText;
        const currentImage = selectedImage;

        setInputText('');
        setSelectedImage(null);
        setIsLoading(true);

        // Add user message to UI
        setMessages(prev => [
            ...prev,
            {
                role: 'user',
                content: currentText,
                image: currentImage ? URL.createObjectURL(currentImage) : null
            },
            {
                role: 'assistant',
                content: '',
                isStreaming: true
            }
        ]);

        try {
            await sendMessage(currentText, currentImage, (chunk) => {
                console.log("Processing chunk:", chunk);
                setMessages(prev => {
                    const newMessages = [...prev];
                    const lastMsg = { ...newMessages[newMessages.length - 1] };

                    if (chunk.type === "text") {
                        if (lastMsg.role === 'assistant') {
                            lastMsg.content = (lastMsg.content || "") + chunk.content;
                        }
                    } else if (chunk.type === "audio") {
                        if (audioRef.current) {
                            audioRef.current.src = `http://localhost:8000${chunk.url}`;
                            audioRef.current.play().catch(e => console.error("Auto-play failed:", e));
                        }
                    }

                    newMessages[newMessages.length - 1] = lastMsg;
                    return newMessages;
                });
            });
        } catch (e) {
            console.error(e);
            setMessages(prev => {
                const newMessages = [...prev];
                const lastMsg = newMessages[newMessages.length - 1];
                lastMsg.content += "\n（通信似乎有些不稳...）";
                return newMessages;
            });
        } finally {
            setIsLoading(false);
            setMessages(prev => {
                const newMessages = [...prev];
                const lastMsg = newMessages[newMessages.length - 1];
                if (lastMsg) lastMsg.isStreaming = false;
                return newMessages;
            });
        }
    };

    const handleImageSelect = (e) => {
        if (e.target.files && e.target.files[0]) {
            setSelectedImage(e.target.files[0]);
        }
    };

    return (
        <div className="chat-container">
            <div className="messages-area">
                {messages.map((msg, index) => (
                    <div key={index} className={`message ${msg.role}`}>
                        <div className="message-content">
                            {msg.image && <img src={msg.image} alt="User upload" className="message-image" />}
                            {msg.role === 'assistant' ? (
                                <MarkdownRenderer content={msg.content || ''} />
                            ) : (
                                <p>{msg.content}</p>
                            )}
                            {msg.isStreaming && <span className="cursor">|</span>}
                        </div>
                    </div>
                ))}
                <div ref={messagesEndRef} />
            </div>

            <div className="input-area">
                {selectedImage && (
                    <div className="image-preview">
                        <span>图片已选择: {selectedImage.name}</span>
                        <button onClick={() => setSelectedImage(null)}>x</button>
                    </div>
                )}
                <div className="controls">
                    <input
                        type="text"
                        value={inputText}
                        onChange={(e) => setInputText(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                        placeholder="与韩立对话..."
                        disabled={isLoading}
                    />
                    <label className="image-upload-btn">
                        📷
                        <input type="file" onChange={handleImageSelect} accept="image/*" hidden />
                    </label>
                    <button onClick={handleSend} disabled={isLoading}>
                        {isLoading ? '...' : '发送'}
                    </button>
                </div>
            </div>
            <audio ref={audioRef} hidden />
        </div>
    );
};

export default ChatInterface;
