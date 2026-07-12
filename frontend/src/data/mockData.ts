export const LANDING_SECTIONS = [
  {
    id: "hero",
    headline: "Cross-border documents, understood.",
    subheadline:
      "Upload, translate, and search legal documents across EU languages — with formatting preserved and AI-powered accuracy.",
  },
  {
    id: "upload",
    headline: "Upload & Extract",
    description:
      "Drop any PDF, DOCX, or scanned image. Our OCR pipeline extracts text with 98%+ confidence, preserving document structure.",
    stat: "98%",
    statLabel: "OCR Confidence",
  },
  {
    id: "translate",
    headline: "Translate Instantly",
    description:
      "Professional-grade translation across English, German, and French. Legal terminology handled by specialised glossaries.",
    stat: "3",
    statLabel: "EU Languages",
  },
  {
    id: "search",
    headline: "Search & Discover",
    description:
      "Ask questions in natural language. RAG-powered search returns cited answers from your document corpus in real time.",
    stat: "<3s",
    statLabel: "p95 Latency",
  },
] as const;

export const LANDING_HERO = {
  headline: "Document intelligence for a borderless Europe.",
  subheadline:
    "Search, translate, and exchange cross-border documents with EU-grade compliance and formatting preserved.",
  primaryCta: "Get started free",
  primaryHref: "/register",
  secondaryCta: "See how it works",
  secondaryHref: "#how-it-works",
} as const;

export const LANDING_PROBLEM = {
  headline: "Cross-border documents shouldn't be this hard",
  points: [
    "40M+ people live and work across EU borders — yet their documents stay trapped in single-language silos.",
    "Legal complexity multiplies with every jurisdiction. Generic tools miss terminology, tables, and signatures.",
    "DeepL breaks tables. English-only incumbents ignore multilingual corpora. Neither was built for regulated EU work.",
  ],
} as const;

export const LANDING_SOLUTION_PILLARS = [
  {
    id: "search",
    title: "Search",
    description: "Query in German, find answers from French regulations.",
    icon: "Search" as const,
  },
  {
    id: "translation",
    title: "Translation",
    description: "Upload a PDF, get it back with tables and signatures intact.",
    icon: "Globe" as const,
  },
  {
    id: "exchange",
    title: "Exchange",
    description: "Share documents securely across borders.",
    icon: "Shield" as const,
  },
] as const;

export const LANDING_TRUST_ITEMS = [
  {
    id: "compliance",
    title: "GDPR-native processing",
    description: "Edge processing on EU infrastructure with consent on every request.",
    icon: "Lock" as const,
  },
  {
    id: "documents",
    title: "Formatting preserved",
    description:
      "OCR and translation pipelines keep tables, signatures, and legal structure intact.",
    icon: "FileText" as const,
  },
  {
    id: "teams",
    title: "Built for professionals",
    description: "Designed for migrants, legal teams, and HR workflows crossing EU borders.",
    icon: "Users" as const,
  },
] as const;

export const LANDING_CTA = {
  headline: "Start for free. No credit card required.",
  buttonLabel: "Create your account",
  href: "/register",
} as const;

export const CHAT_MESSAGES = [
  {
    id: "msg-1",
    role: "user" as const,
    content: "What are the requirements for extending a residence permit in Germany?",
    timestamp: "2026-07-09T10:00:00Z",
  },
  {
    id: "msg-2",
    role: "assistant" as const,
    content:
      "According to Section 8 of the German Residence Act (Aufenthaltsgesetz), a residence permit can be extended if the conditions for its issuance still apply. You must apply at least 6 weeks before expiry at your local Ausländerbehörde.",
    timestamp: "2026-07-09T10:00:05Z",
    sources: [
      { title: "AufenthG §8", url: "https://www.gesetze-im-internet.de/aufenthg_2004/__8.html" },
    ],
  },
  {
    id: "msg-3",
    role: "user" as const,
    content: "What documents do I need to bring?",
    timestamp: "2026-07-09T10:01:00Z",
  },
  {
    id: "msg-4",
    role: "assistant" as const,
    content:
      "Typically you need: (1) valid passport, (2) current residence permit, (3) proof of employment or income, (4) health insurance certificate, (5) rental contract or registration certificate (Meldebescheinigung), and (6) biometric passport photo. Requirements may vary by permit type.",
    timestamp: "2026-07-09T10:01:08Z",
    sources: [],
  },
] as const;

export interface ActivityItem {
  readonly id: string;
  readonly action: string;
  readonly document: string;
  readonly time: string;
}

export const MOCK_ACTIVITY: readonly ActivityItem[] = [
  { id: "1", action: "Uploaded", document: "residence-permit.pdf", time: "2 hours ago" },
  { id: "2", action: "Translated", document: "contract-de.docx", time: "5 hours ago" },
  { id: "3", action: "Searched", document: "Aufenthaltstitel verlängern", time: "1 day ago" },
];

export const MATRIX_HOMESERVER = "matrix.evidenceeu.org";
