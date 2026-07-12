"use client";

import styles from "./ChatView.module.css";
import { useChatView, type ChatViewState } from "@/hooks/useChatView";
import { Badge, Button } from "@/components/atoms";
import { SkeletonText } from "@/components/atoms";

interface ChatViewProps {
  readonly className?: string;
  readonly forcedState?: ChatViewState;
}

export function ChatView({ className = "", forcedState }: Readonly<ChatViewProps>) {
  const chat = useChatView({ forcedState });

  if (chat.viewState === "loading") {
    return (
      <div
        className={`${styles.container} ${className}`}
        aria-busy="true"
        aria-label="Loading chat"
      >
        <SkeletonText lines={2} />
        <SkeletonText lines={4} />
      </div>
    );
  }

  if (chat.viewState === "error") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.header}>
          <h1 className={styles.heading}>{chat.heading}</h1>
          <Badge variant="info" data-testid="chat-corpus-badge">
            {chat.corpusLabel}
          </Badge>
        </div>
        <div className={styles.errorState} role="alert">
          <p className={styles.errorText}>{chat.errorMessage}</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`}>
      <div className={styles.header}>
        <h1 className={styles.heading}>{chat.heading}</h1>
        <Badge variant="info" data-testid="chat-corpus-badge">
          {chat.corpusLabel}
        </Badge>
      </div>
    );
  }

      {chat.viewState === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>{chat.emptyText}</p>
        </div>
      )}

      {chat.viewState === "success" && chat.messages.length > 0 && (
        <div className={styles.messages} aria-label="Conversation">
          {chat.messages.map((msg) => (
            <div key={msg.id} className={`${styles.message} ${styles[msg.role]}`}>
              <div className={styles.bubble}>
                <p className={styles.content}>{msg.content}</p>
                {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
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
      )}

      {chat.viewState === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>{chat.emptyText}</p>
        </div>
      )}

      {chat.viewState === "success" && chat.messages.length > 0 && (
        <div className={styles.messages} aria-label="Conversation">
          {chat.messages.map((msg) => (
            <div key={msg.id} className={`${styles.message} ${styles[msg.role]}`}>
              <div className={styles.bubble}>
                <p className={styles.content}>{msg.content}</p>
                {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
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
      )}

      {chat.viewState === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>{chat.emptyText}</p>
        </div>
      )}

      {chat.viewState === "success" && chat.messages.length > 0 && (
        <div className={styles.messages} aria-label="Conversation">
          {chat.messages.map((msg) => (
            <div key={msg.id} className={`${styles.message} ${styles[msg.role]}`}>
              <div className={styles.bubble}>
                <p className={styles.content}>{msg.content}</p>
                {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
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
      )}

      {chat.viewState === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>{chat.emptyText}</p>
        </div>
      )}

      {chat.viewState === "success" && chat.messages.length > 0 && (
        <div className={styles.messages} aria-label="Conversation">
          {chat.messages.map((msg) => (
            <div key={msg.id} className={`${styles.message} ${styles[msg.role]}`}>
              <div className={styles.bubble}>
                <p className={styles.content}>{msg.content}</p>
                {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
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
      )}

      <div className={styles.inputArea}>
        <label className={styles.inputLabel} htmlFor="chat-query">
          {chat.placeholder}
        </label>
        <input
          id="chat-query"
          type="text"
          className={styles.chatInput}
          placeholder={chat.placeholder}
          disabled={!chat.isInputEnabled}
          aria-describedby={chat.showSignInPrompt ? "chat-sign-in-hint" : "chat-input-hint"}
        />
        {chat.showSignInPrompt ? (
          <p id="chat-sign-in-hint" className={styles.loginPrompt}>
            <a href="/login" className={styles.loginLink}>
              Sign in
            </a>{" "}
            to ask questions about your uploaded documents.
          </p>
        ) : (
          <p id="chat-input-hint" className={styles.inputHint}>
            {chat.inputHint}
          </p>
        )}
        {chat.isInputEnabled && (
          <div className={styles.sendButton}>
            <Button type="button" variant="primary" disabled>
              Send
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
