import { useEffect, useState } from "react";
import {
  Table,
  TableBody,
  TableCell,
  TableHeader,
  TableRow,
} from "../../ui/table";
import api from "../../../backendApi";

interface Document {
    id: string;
    filename: string;
    analysis_report: string;
    gridfs_file_id: string;
    uploaded_at: string;
}

interface TableDataItem {
    id: number;
    uploadDocumentName: string;
    financialReport: React.ReactNode;
    uploadDate: string;
}

export default function AnalyzedDocuments() {
  const [documents, setDocuments] = useState<TableDataItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');
  const token = localStorage.getItem("jwt_token");

  useEffect(() => {
    const fetchDocuments = async () => {
      try {
        const response = await api.get('/user/documents/');
        const fetchedDocs: Document[] = response.data;
        
        const transformedData: TableDataItem[] = fetchedDocs.map((doc: Document, index: number) => ({
            id: index + 1,
            uploadDocumentName: doc.filename,
            financialReport: (
                <button
                  onClick={() => handleDownloadReport(doc.id, doc.filename)}
                  className="text-blue-500 underline bg-transparent border-none cursor-pointer p-0" // Basic button styling to look like a link
                >
                  Download Financial Report
                </button>

            ),
            uploadDate: new Date(doc.uploaded_at).toLocaleDateString(),
        }));

        setDocuments(transformedData);
      } catch (err) {
          setError("Failed to fetch documents.");
      } finally {
          setLoading(false);
      }
    };

    if (token) {
      fetchDocuments();
    }
  }, [token]);

  const handleDownloadReport = async (analysisId: string, originalFilename: string) => {
    try {
      // Make the GET request using your authenticated Axios instance
      const response = await api.get(`/download_report_as_pdf/${analysisId}`, {
          responseType: 'blob' // Important: Response type must be 'blob' for binary files
      });

      // Create a URL for the blob data
      const url = window.URL.createObjectURL(new Blob([response.data]));
      
      // Create a temporary link element
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${originalFilename.split('.')[0] || analysisId}.pdf`);
      
      // Append to body, click, and remove
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      // Revoke the object URL to free up memory
      window.URL.revokeObjectURL(url);

    } catch (error: any) {
      console.error("Failed to download report:", error.response || error);
      if (error.response && error.response.status === 401) {
          alert("You are not authorized to download this report. Please log in again.");
      } else {
          alert("Failed to download report. Please try again.");
      }
    }
  };
    
  if (loading) return <p>Loading documents...</p>;
  if (error) return <p style={{ color: 'red' }}>{error}</p>;

  return (
    <div className="overflow-hidden rounded-xl border border-gray-200 bg-white dark:border-white/[0.05] dark:bg-white/[0.03]">
      <div className="max-w-full overflow-x-auto">
        {documents.length == 0 ? (
          <p>You have no documents analyzed</p>
        ) : (
        <Table>
          {/* Table Header */}
          <TableHeader className="border-b border-gray-100 dark:border-white/[0.05]">
            <TableRow>
              <TableCell
                isHeader
                className="px-5 py-3 font-medium text-gray-500 text-start text-theme-xs dark:text-gray-400"
              >
                Analysed Document Name
              </TableCell>
              <TableCell
                isHeader
                className="px-5 py-3 font-medium text-gray-500 text-start text-theme-xs dark:text-gray-400"
              >
                Download Financial Report
              </TableCell>
              <TableCell
                isHeader
                className="px-5 py-3 font-medium text-gray-500 text-start text-theme-xs dark:text-gray-400"
              >
                Upload Date
              </TableCell>
            </TableRow>
          </TableHeader>

          {/* Table Body */}
          <TableBody className="divide-y divide-gray-100 dark:divide-white/[0.05]">
            {documents.map((doc) => (
              <TableRow key={doc.id}>
                <TableCell className="px-4 py-3 text-gray-500 text-start text-theme-sm dark:text-gray-400">
                  {doc.uploadDocumentName}
                </TableCell>
                <TableCell className="px-4 py-3 text-gray-500 text-theme-sm dark:text-gray-400">
                  {doc.financialReport}
                </TableCell>
                <TableCell className="px-4 py-3 text-gray-500 text-theme-sm dark:text-gray-400">
                  {doc.uploadDate}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>)}
      </div>
    </div>
  );
}
