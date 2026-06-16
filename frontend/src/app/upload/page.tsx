import { DocumentUploader } from "@/components/document/DocumentUploader";
import "@/app/tokens.css";

export default function UploadPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <h1 className="text-2xl font-bold mb-2" style={{ color: "var(--eu-blue-900)" }}>
        Document Upload &amp; Analysis
      </h1>
      <p className="text-sm text-gray-500 mb-8">
        Upload your PDF, DOCX, or PNG document. Your file will be processed in-memory.
      </p>
      <DocumentUploader />
    </div>
  );
}
