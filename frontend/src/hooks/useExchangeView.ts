"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import {
  EXCHANGE_ROOM_NAME_PLACEHOLDER,
  EXCHANGE_SAMPLE_ROOM,
  type ExchangeParticipant,
} from "@/data/mockData";

export type ExchangeViewState = "loading" | "success" | "error" | "empty";

interface ExchangeRoom {
  readonly id: string;
  readonly name: string;
  readonly status: "active";
  readonly createdAt: string;
  readonly documentName: string | null;
  readonly encryptionLabel: string;
  readonly participants: readonly ExchangeParticipant[];
}

interface UseExchangeViewOptions {
  readonly forcedState?: ExchangeViewState;
}

interface UseExchangeViewResult {
  readonly viewState: ExchangeViewState;
  readonly room: ExchangeRoom | null;
  readonly roomName: string;
  readonly roomNamePlaceholder: string;
  readonly error: string | null;
  readonly canCreateRoom: boolean;
  readonly setRoomName: (value: string) => void;
  readonly onCreateRoom: (event: FormEvent<HTMLFormElement>) => void;
  readonly onLeaveRoom: () => void;
  readonly onRetry: () => void;
}

const FORCED_ERROR_MESSAGE =
  "Unable to create the exchange room. Check your connection and try again.";

const ROOM_CREATE_DELAY_MS = 600;

function buildRoom(name: string): ExchangeRoom {
  const trimmed = name.trim();
  return {
    id: `room-${Date.now()}`,
    name: trimmed,
    status: "active",
    createdAt: new Date().toISOString(),
    documentName: null,
    encryptionLabel: "End-to-end encrypted",
    participants: [{ id: "p1", name: "Mihai C.", role: "Owner" }],
  };
}

export function useExchangeView({
  forcedState,
}: Readonly<UseExchangeViewOptions> = {}): UseExchangeViewResult {
  const [viewState, setViewState] = useState<ExchangeViewState>("empty");
  const [room, setRoom] = useState<ExchangeRoom | null>(null);
  const [roomName, setRoomName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const createTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (createTimerRef.current) {
        clearTimeout(createTimerRef.current);
      }
    };
  }, []);

  const onCreateRoom = useCallback(
    (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      if (forcedState) {
        return;
      }

      const trimmed = roomName.trim();
      if (!trimmed) {
        setError("Enter a room name to continue.");
        setViewState("error");
        return;
      }

      setError(null);
      setViewState("loading");
      createTimerRef.current = setTimeout(() => {
        setRoom(buildRoom(trimmed));
        setViewState("success");
      }, ROOM_CREATE_DELAY_MS);
    },
    [forcedState, roomName]
  );

  const onLeaveRoom = useCallback(() => {
    if (forcedState) {
      return;
    }
    setRoom(null);
    setRoomName("");
    setError(null);
    setViewState("empty");
  }, [forcedState]);

  const onRetry = useCallback(() => {
    if (forcedState) {
      return;
    }
    setError(null);
    setViewState("empty");
  }, [forcedState]);

  return useMemo(() => {
    if (forcedState) {
      return {
        viewState: forcedState,
        room: forcedState === "success" ? EXCHANGE_SAMPLE_ROOM : null,
        roomName: forcedState === "empty" ? "" : EXCHANGE_SAMPLE_ROOM.name,
        roomNamePlaceholder: EXCHANGE_ROOM_NAME_PLACEHOLDER,
        error: forcedState === "error" ? FORCED_ERROR_MESSAGE : null,
        canCreateRoom: forcedState === "empty" && roomName.trim().length > 0,
        setRoomName,
        onCreateRoom,
        onLeaveRoom,
        onRetry,
      };
    }

    return {
      viewState,
      room,
      roomName,
      roomNamePlaceholder: EXCHANGE_ROOM_NAME_PLACEHOLDER,
      error,
      canCreateRoom: viewState === "empty" && roomName.trim().length > 0,
      setRoomName,
      onCreateRoom,
      onLeaveRoom,
      onRetry,
    };
  }, [
    forcedState,
    viewState,
    room,
    roomName,
    error,
    setRoomName,
    onCreateRoom,
    onLeaveRoom,
    onRetry,
  ]);
}
