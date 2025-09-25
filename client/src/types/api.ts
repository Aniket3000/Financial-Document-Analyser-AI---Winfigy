export interface CrewResponse {
  status: "success" | "error";
  file_id?: string;
  report_summary?: string;
}