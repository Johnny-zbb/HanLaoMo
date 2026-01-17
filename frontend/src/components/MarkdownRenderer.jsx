import React from 'react';
import ReactMarkdown from 'react-markdown';

const MarkdownRenderer = ({ content }) => {
    return (
        <ReactMarkdown
            components={{
                // Customize image rendering
                img: ({ node, ...props }) => (
                    <img
                        {...props}
                        style={{
                            maxWidth: '100%',
                            height: 'auto',
                            borderRadius: '8px',
                            margin: '10px 0'
                        }}
                        alt={props.alt || '图片'}
                    />
                ),
                // Customize paragraph rendering
                p: ({ node, ...props }) => (
                    <p {...props} style={{ margin: '8px 0' }} />
                )
            }}
        >
            {content}
        </ReactMarkdown>
    );
};

export default MarkdownRenderer;
