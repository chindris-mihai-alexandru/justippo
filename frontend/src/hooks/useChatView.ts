"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import { useAuth } from "@/context/AuthContext";
import { CHAT_AUTH_PROMPT, CHAT_EMPTY_PROMPT, CHAT_MESSAGES } from "@/data/mockData";
import { useChatSSE, type ChatModelInfo } from "@/hooks/useChatSSE";
import { trustedCitationUrl } from "@/hooks/useCitationAccess";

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
  readonly model?: ChatModelInfo;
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

const EMPTY_ANSWER =
  "I could not find a verified EUR-Lex source for that wording. This may depend on national rules. Try restating the full goal (for example, ‘Which EU rules apply to a non-EU citizen who wants to work in Germany?’), or add your job type and whether you already have an offer.";
const ANSWER_UNAVAILABLE = "Search is temporarily unavailable — please try again.";

function sourcesFromResults(
  results: ReturnType<typeof useChatSSE>["results"]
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
  const stream = useChatSSE();
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const activeAssistantIdRef = useRef<string | null>(null);
  const sequenceRef = useRef(0);

  const updateActiveAssistant = useCallback(
    (content: string, sources: readonly ChatSource[], model: ChatModelInfo | null) => {
      const activeId = activeAssistantIdRef.current;
      if (!activeId) return;

      setMessages((previous) =>
        previous.map((message) => {
          if (message.id !== activeId) return message;
          if (model) return { ...message, content, sources, model };
          const { model: _previousModel, ...messageWithoutModel } = message;
          return { ...messageWithoutModel, content, sources };
        })
      );
    },
    []
  );

  useEffect(() => {
    if (!activeAssistantIdRef.current) return;

    const sources = sourcesFromResults(stream.results);
    if (stream.status === "error") {
      updateActiveAssistant(ANSWER_UNAVAILABLE, sources, null);
      return;
    }

    if (stream.answer) {
      updateActiveAssistant(stream.answer, sources, stream.model);
      return;
    }

    if (!stream.isStreaming && stream.status === "success") {
      updateActiveAssistant(stream.results[0]?.text || EMPTY_ANSWER, sources, null);
    }
  }, [
    stream.answer,
    stream.isStreaming,
    stream.model,
    stream.results,
    stream.status,
    updateActiveAssistant,
  ]);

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
      const history = messages
        .filter((message) => message.content && message.content !== ANSWER_UNAVAILABLE)
        .slice(-6)
        .map(({ role, content }) => ({ role, content }));
      setMessages((previous) => [...previous, userMessage, assistantMessage]);
      setQuery("");
      stream.send(submittedQuery, history);
    },
    [isAuthenticated, messages, query, stream]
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
