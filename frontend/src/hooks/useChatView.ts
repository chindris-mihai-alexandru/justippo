"use client";

import { useMemo } from "react";
import { CHAT_EMPTY_PROMPT, CHAT_MESSAGES } from "@/data/mockData";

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
  readonly signInPrompt: string;
  readonly messages: readonly ChatMessage[];
  readonly errorMessage: string | null;
}

export function useChatView({
  forcedState,
}: Readonly<UseChatViewOptions> = {}): UseChatViewResult {
  const viewState: ChatViewState = forcedState ?? "success";

  return useMemo(() => {
    const base = {
      heading: CHAT_EMPTY_PROMPT.heading,
      corpusLabel: CHAT_EMPTY_PROMPT.corpusLabel,
      placeholder: CHAT_EMPTY_PROMPT.placeholder,
      signInPrompt: CHAT_EMPTY_PROMPT.signInPrompt,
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
      messages: CHAT_MESSAGES,
      errorMessage: null,
    };
  }, [viewState]);
}
