"use client";

import { useMemo } from "react";
import { useAuth } from "@/context/AuthContext";
import {
  CHAT_AUTH_PROMPT,
  CHAT_DOCUMENT_CONTEXT,
  CHAT_EMPTY_PROMPT,
  CHAT_MESSAGES,
} from "@/data/mockData";

export type ChatViewState = "loading" | "success" | "error" | "empty";

interface UseChatViewOptions {
  readonly forcedState?: ChatViewState;
}

interface ChatMessage {
  readonly id: string;
  readonly role: "user" | "assistant";
  readonly content: string;
  readonly sources?: readonly { readonly title: string; readonly url: string }[];
}

interface UseChatViewResult {
  readonly viewState: ChatViewState;
  readonly heading: string;
  readonly corpusLabel: string;
  readonly placeholder: string;
  readonly isAuthenticated: boolean;
  readonly isInputEnabled: boolean;
  readonly showSignInPrompt: boolean;
  readonly inputHint: string | null;
  readonly emptyText: string;
  readonly messages: readonly ChatMessage[];
  readonly documents: readonly (typeof CHAT_DOCUMENT_CONTEXT)[number][];
  readonly errorMessage: string | null;
}

export function useChatView({ forcedState }: Readonly<UseChatViewOptions> = {}): UseChatViewResult {
  const { isAuthenticated } = useAuth();
  const viewState: ChatViewState = forcedState ?? "success";

  return useMemo(() => {
    const prompt = isAuthenticated ? CHAT_AUTH_PROMPT : CHAT_EMPTY_PROMPT;
    const base = {
      heading: prompt.heading,
      corpusLabel: prompt.corpusLabel,
      placeholder: prompt.placeholder,
      isAuthenticated,
      isInputEnabled: isAuthenticated,
      showSignInPrompt: !isAuthenticated,
      inputHint: isAuthenticated ? CHAT_AUTH_PROMPT.inputHint : null,
      emptyText: isAuthenticated
        ? "Ask a question about your uploaded documents or EU legal sources."
        : "Ask a question about EU regulations, directives, or cross-border legal requirements.",
      documents: isAuthenticated ? CHAT_DOCUMENT_CONTEXT : [],
    };

    if (viewState === "loading") {
      return {
        ...base,
        viewState,
        messages: [],
        errorMessage: null,
      };
    }

    if (viewState === "error") {
      return {
        ...base,
        viewState,
        messages: [],
        errorMessage: "We could not load the conversation. Refresh the page or try again.",
      };
    }

    if (viewState === "empty") {
      return {
        ...base,
        viewState,
        messages: [],
        errorMessage: null,
      };
    }

    return {
      ...base,
      viewState,
      messages: isAuthenticated || viewState === "success" ? CHAT_MESSAGES : [],
      errorMessage: null,
    };
  }, [viewState, isAuthenticated]);
}
