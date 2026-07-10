"use client";

import styles from "./ChatView.module.css";
import { CHAT_MESSAGES } from "@/data/mockData";
import { Badge } from "@/components/atoms";

interface ChatViewProps {
  readonly className?: string;
}

export function ChatView({ className = "" }: Readonly<ChatViewProps>) {
  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Ask a legal question</h1>
      <p className={styles.subtitle}>
        Powered by EUR-Lex — answers are generated from public EU legal documents.
      </p>

      <div className={styles.messages} aria-label="Conversation">
        {CHAT_MESSAGES.map((msg) => (
          <div key={msg.id} className={`${styles.message} ${styles[msg.role]}`}>
            <div className={styles.bubble}>
              <p className={styles.content}>{msg.content}</p>
              {msg.role === "assistant" && "sources" in msg && msg.sources.length > 0 && (
                <div className={styles.sources}>
                  {msg.sources.map((src) => (
                    <a
                      key={src.title}
                      href={src.url}
                      className={styles.sourceLink}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <Badge variant="info">{src.title}</Badge>
                    </a>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className={styles.inputArea}>
        <p className={styles.loginPrompt}>
          <a href="/" className={styles.loginLink}>
            Sign in
          </a>{" "}
          to ask your own questions about uploaded documents.
        </p>
      </div>
    </div>
  );
}
