"use client";

import { useCallback, useMemo, useState, type FormEvent } from "react";
import { useOfflineMode } from "@/context/OfflineModeContext";
import {
  EXCHANGE_ERROR_COPY,
  EXCHANGE_PARTICIPANT_PLACEHOLDER,
  EXCHANGE_ROOM_NAME_PLACEHOLDER,
  EXCHANGE_SAMPLE_ROOM,
  type ExchangeParticipant,
} from "@/data/mockData";
import { createExchangeRoom } from "@/lib/api-generated";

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
  readonly participantId: string;
  readonly participantPlaceholder: string;
  readonly error: string | null;
  readonly canCreateRoom: boolean;
  readonly setRoomName: (value: string) => void;
  readonly setParticipantId: (value: string) => void;
  readonly onCreateRoom: (event: FormEvent<HTMLFormElement>) => void;
  readonly onLeaveRoom: () => void;
  readonly onRetry: () => void;
}

const MATRIX_USER_ID_PATTERN = /^@[a-zA-Z0-9._=/-]+:[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

function buildRoom(name: string, participantId: string, roomId: string): ExchangeRoom {
  return {
    id: roomId,
    name,
    status: "active",
    createdAt: new Date().toISOString(),
    documentName: null,
    encryptionLabel: "End-to-end encrypted · GDPR-native",
    participants: [{ id: participantId, name: participantId, role: "Invited" }],
  };
}

export function useExchangeView({
  forcedState,
}: Readonly<UseExchangeViewOptions> = {}): UseExchangeViewResult {
  const [viewState, setViewState] = useState<ExchangeViewState>("empty");
  const [room, setRoom] = useState<ExchangeRoom | null>(null);
  const [roomName, setRoomName] = useState("");
  const [participantId, setParticipantId] = useState("");
  const [error, setError] = useState<string | null>(null);
  const { isOfflineMode } = useOfflineMode();

  const onCreateRoom = useCallback(
    async (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      if (forcedState) {
        return;
      }

      const trimmed = roomName.trim();
      if (!trimmed) {
        setError(EXCHANGE_ERROR_COPY.roomNameRequired);
        return;
      }

      const trimmedParticipant = participantId.trim();
      if (!trimmedParticipant) {
        setError(EXCHANGE_ERROR_COPY.participantRequired);
        return;
      }
      if (!MATRIX_USER_ID_PATTERN.test(trimmedParticipant)) {
        setError(EXCHANGE_ERROR_COPY.participantInvalid);
        return;
      }

      setError(null);
      setViewState("loading");
      try {
        const created = isOfflineMode
          ? { room_id: EXCHANGE_SAMPLE_ROOM.id }
          : await createExchangeRoom([trimmedParticipant]);
        setRoom(buildRoom(trimmed, trimmedParticipant, created.room_id));
        setViewState("success");
      } catch {
        setError(EXCHANGE_ERROR_COPY.unavailable);
        setViewState("error");
      }
    },
    [forcedState, roomName, participantId, isOfflineMode]
  );

  const onLeaveRoom = useCallback(() => {
    if (forcedState) {
      return;
    }
    setRoom(null);
    setRoomName("");
    setParticipantId("");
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
        participantId: "",
        participantPlaceholder: EXCHANGE_PARTICIPANT_PLACEHOLDER,
        error: forcedState === "error" ? EXCHANGE_ERROR_COPY.unavailable : null,
        canCreateRoom: false,
        setRoomName,
        setParticipantId,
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
      participantId,
      participantPlaceholder: EXCHANGE_PARTICIPANT_PLACEHOLDER,
      error,
      canCreateRoom:
        viewState === "empty" && roomName.trim().length > 0 && participantId.trim().length > 0,
      setRoomName,
      setParticipantId,
      onCreateRoom,
      onLeaveRoom,
      onRetry,
    };
  }, [
    forcedState,
    viewState,
    room,
    roomName,
    participantId,
    error,
    setRoomName,
    onCreateRoom,
    onLeaveRoom,
    onRetry,
  ]);
}
