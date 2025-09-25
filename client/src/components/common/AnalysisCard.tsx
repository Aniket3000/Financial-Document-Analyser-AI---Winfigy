// src/AnalysisCard.tsx
import React from 'react';
import ReactMarkdown from 'react-markdown';
import { CrewResponse } from '../../types/api';

interface AnalysisCardProps {
    response: CrewResponse;
}

export const AnalysisCard: React.FC<AnalysisCardProps> = ({ response }) => {
    return (
        <div style={{ /* ... same card styling ... */ }}>
            <h3>Analysis Results</h3>
            <p><strong>Status:</strong> {response.status}</p>
            
            <div style={{ marginTop: '15px', padding: '15px', backgroundColor: 'white', borderRadius: '5px' }}>
                <h4>Analysis:</h4>
                <ReactMarkdown>{response.report_summary}</ReactMarkdown>
            </div>
            
            <p style={{ marginTop: '10px', fontSize: '12px', color: '#888' }}>
                File ID: {response.file_id}
            </p>
        </div>
    );
};
