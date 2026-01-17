import React, { useState, useEffect, useRef } from 'react';

const TypewriterText = ({ content, isStreaming }) => {
    const [displayedContent, setDisplayedContent] = useState('');
    const requestRef = useRef();

    useEffect(() => {
        let lastTime = Date.now();
        const speed = 30; // ms per char

        const animate = () => {
            const now = Date.now();
            if (now - lastTime >= speed) {
                setDisplayedContent(prev => {
                    if (prev.length < content.length) {
                        lastTime = now;
                        return prev + content.charAt(prev.length);
                    }
                    return prev;
                });
            }
            // Only continue animation if there's more content to display
            // and the current displayedContent length is less than the full content length
            if (displayedContent.length < content.length) {
                requestRef.current = requestAnimationFrame(animate);
            }
        };

        // Reset displayed content if content changes significantly (e.g., new message)
        // or if it's the first render for new content.
        // This handles cases where content might shrink or be completely different.
        if (content.startsWith(displayedContent) && displayedContent.length <= content.length) {
            // If new content is an extension of current displayed content, continue animating
            requestRef.current = requestAnimationFrame(animate);
        } else {
            // If content changed drastically or reset, start fresh
            setDisplayedContent('');
            requestRef.current = requestAnimationFrame(animate);
        }

        return () => cancelAnimationFrame(requestRef.current);
    }, [content]); // Depend on content updating

    return (
        <span>
            {displayedContent}
            {isStreaming && <span className="cursor" style={{ display: 'inline-block', width: '2px', height: '1em', backgroundColor: 'currentColor', marginLeft: '2px', animation: 'blink 1s step-end infinite' }}>|</span>}
            <style>{`
@keyframes blink { 0 %, 100 % { opacity: 1; } 50 % { opacity: 0; } }
`}</style>
        </span>
    );
};

export default TypewriterText;
