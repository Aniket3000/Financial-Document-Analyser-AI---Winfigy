import React, { useState, ChangeEvent } from 'react';
import api from "../../backendApi";
import { CrewResponse } from '../../types/api';
import { useRef } from 'react';
import { AnalysisCard } from './AnalysisCard';

const FileUpload: React.FC = () => {
    const [selectedFile, setSelectedFile] = useState<File | null>(null);
    const [isUploading, setIsUploading] = useState<boolean>(false);

    const [message, setMessage] = useState<string>('');
    const [analysisResult, setAnalysisResult] = useState<CrewResponse | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);


    const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0] || null;
        setSelectedFile(file);
        setMessage('');
    };

    const handleFileUpload = async () => {
        if (!selectedFile) {
            setMessage("Please select a file first.");
            return;
        }
        setIsUploading(true);
        setMessage("Uploading and running analysis...");
        
        const formData = new FormData();
        formData.append("file", selectedFile);

        try {
            const response = await api.post('/analyze_and_upload/', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            
            setMessage(`File uploaded successfully with ID: ${response.data.analysis_id}`);
            console.log("File uploaded successfully:", response.data);
            setAnalysisResult(response.data);

        } catch (error) {
            console.error("File upload failed:", error);
            setMessage("File upload failed! Check the console for details.");

        } finally {
            setIsUploading(false);
        }
    };

    return (
        <div className='file-upload-div p-6 border rounded-lg bg-white dark:bg-gray-1000'>
            <h2>Upload Financial Statements for AI Analysis!!</h2>
            <hr /><br /><br />
            <input ref={fileInputRef} type="file" id='custom-file-input' style={{display: 'none'}} onChange={handleFileChange}/>
            <label htmlFor="custom-file-input" className="custom-button">Choose File</label>
            <span className='nofile'>Click to select</span>
            <br /><br />

            {selectedFile && (
                <p>Selected file: <strong>{selectedFile.name}</strong></p>
            )}
            <br />
            <button 
                onClick={handleFileUpload} 
                disabled={!selectedFile || isUploading}
                style={{ 
                    padding: '10px 15px', 
                    fontSize: '16px', 
                    cursor: 'pointer', 
                    backgroundColor: '#050bff',
                    color: 'white',
                    borderRadius: '4px',
                    width: '150px'
    
                }}
            >
                {isUploading ? 'Uploading...' : 'Upload File'}
            </button>

            {message && (
                <p style={{ marginTop: '15px', color: isUploading ? 'blue' : (message.includes('success') ? 'green' : 'red') }}>
                    {message}
                </p>
            )}

            {analysisResult && analysisResult.status === "success" && (
                <AnalysisCard response={analysisResult} />
            )}

        </div>
    );
};

export default FileUpload;