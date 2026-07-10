import { TranslationView } from "@/components/translation/TranslationView";

export default function ViewerPage() {
  return (
    <div data-testid="viewer-panels">
      <div className="viewer-toolbar" data-testid="viewer-toolbar">
        <h1 className="viewer-title" data-testid="viewer-title">Document Viewer</h1>
        <div className="viewer-filename" data-testid="viewer-filename">
          Document
        </div>
        <select
          data-testid="viewer-lang"
          defaultValue="de"
          aria-label="Target language"
        >
          <option value="de">German</option>
          <option value="fr">French</option>
          <option value="en">English</option>
        </select>
      </div>
      <div data-testid="viewer-panels-content">
        <TranslationView />
      </div>
    </div>
  );
}