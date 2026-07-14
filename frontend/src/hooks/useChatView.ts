"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import { useAuth } from "@/context/AuthContext";
import { CHAT_AUTH_PROMPT, CHAT_EMPTY_PROMPT, CHAT_MESSAGES } from "@/data/mockData";
import { trustedCitationUrl } from "@/hooks/useCitationAccess";
import { useSearchSSE } from "@/hooks/useSearchSSE";

export type ChatViewState = "loading" | "success" | "error" | "empty";

interface ChatSource {
  readonly title: string;
  readonly url: string;
}

interface ChatMessage {
  readonly id: string;
  readonly role: "user" | "assistant";
  readonly content: string;
  readonly sources?: readonly ChatSource[];
}

interface UseChatViewOptions {
  readonly forcedState?: ChatViewState;
}

interface UseChatViewResult {
  readonly viewState: ChatViewState;
  readonly heading: string;
  readonly corpusLabel: string;
  readonly placeholder: string;
  readonly isAuthenticated: boolean;
  readonly isInputEnabled: boolean;
  readonly isSubmitDisabled: boolean;
  readonly isSubmitting: boolean;
  readonly showSignInPrompt: boolean;
  readonly inputHint: string | null;
  readonly emptyText: string;
  readonly messages: readonly ChatMessage[];
  readonly errorMessage: string | null;
  readonly query: string;
  readonly setQuery: (value: string) => void;
  readonly handleSubmit: (event: FormEvent<HTMLFormElement>) => void;
  readonly retry: () => void;
}

const EMPTY_ANSWER = "No relevant EUR-Lex sources were found for this question.";
const ANSWER_UNAVAILABLE = "Search is temporarily unavailable — please try again.";

function sourcesFromResults(
  results: ReturnType<typeof useSearchSSE>["results"]
): readonly ChatSource[] {
  const seen = new Set<string>();
  const sources: ChatSource[] = [];

  for (const result of results) {
    const url = trustedCitationUrl(result.source_url);
    if (!url || seen.has(url)) continue;
    seen.add(url);
    sources.push({
      title: result.source_title || result.document_id || "Official EU source",
      url,
    });
  }

  return sources;
}

export function useChatView({ forcedState }: Readonly<UseChatViewOptions> = {}): UseChatViewResult {
  const { isAuthenticated } = useAuth();
  const stream = useSearchSSE();
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const activeAssistantIdRef = useRef<string | null>(null);
  const sequenceRef = useRef(0);

  const updateActiveAssistant = useCallback((content: string, sources: readonly ChatSource[]) => {
    const activeId = activeAssistantIdRef.current;
    if (!activeId) return;

    setMessages((previous) =>
      previous.map((message) =>
        message.id === activeId ? { ...message, content, sources } : message
      )
    );
  }, []);

  useEffect(() => {
    if (!activeAssistantIdRef.current) return;

    const sources = sourcesFromResults(stream.results);
    if (stream.status === "error") {
      updateActiveAssistant(ANSWER_UNAVAILABLE, sources);
      return;
    }

    if (stream.answer) {
      updateActiveAssistant(stream.answer, sources);
      return;
    }

    if (!stream.isStreaming && stream.status === "success") {
      updateActiveAssistant(stream.results[0]?.text || EMPTY_ANSWER, sources);
    }
  }, [stream.answer, stream.isStreaming, stream.results, stream.status, updateActiveAssistant]);

  const handleSubmit = useCallback(
    (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      const submittedQuery = query.trim();
      if (!isAuthenticated || !submittedQuery || stream.isStreaming) return;

      sequenceRef.current += 1;
      const sequence = sequenceRef.current;
      const userMessage: ChatMessage = {
        id: `chat-user-${sequence}`,
        role: "user",
        content: submittedQuery,
      };
      const assistantMessage: ChatMessage = {
        id: `chat-assistant-${sequence}`,
        role: "assistant",
        content: "",
      };

      activeAssistantIdRef.current = assistantMessage.id;
      setMessages((previous) => [...previous, userMessage, assistantMessage]);
      setQuery("");
      stream.search(submittedQuery);
    },
    [isAuthenticated, query, stream]
  );

  const prompt = isAuthenticated ? CHAT_AUTH_PROMPT : CHAT_EMPTY_PROMPT;
  const liveViewState: ChatViewState = messages.length > 0 ? "success" : "empty";
  const viewState = forcedState ?? liveViewState;
  const visibleMessages = forcedState === "success" ? CHAT_MESSAGES : messages;
  const isInputEnabled = isAuthenticated;
  const isSubmitDisabled = !isInputEnabled || !query.trim() || stream.isStreaming;

  return useMemo(
    () => ({
      viewState,
      heading: prompt.heading,
      corpusLabel: prompt.corpusLabel,
      placeholder: prompt.placeholder,
      isAuthenticated,
      isInputEnabled,
      isSubmitDisabled,
      isSubmitting: stream.isStreaming,
      showSignInPrompt: !isAuthenticated,
      inputHint: isAuthenticated ? CHAT_AUTH_PROMPT.inputHint : null,
      emptyText: "Ask a question about EU regulations or cross-border legal requirements.",
      messages: visibleMessages,
      errorMessage:
        forcedState === "error"
          ? "We could not load the conversation. Refresh the page or try again."
          : stream.error,
      query,
      setQuery,
      handleSubmit,
      retry: stream.retry,
    }),
    [
      forcedState,
      handleSubmit,
      isAuthenticated,
      isInputEnabled,
      isSubmitDisabled,
      prompt,
      query,
      stream.error,
      stream.isStreaming,
      stream.retry,
      viewState,
      visibleMessages,
    ]
  );
}
