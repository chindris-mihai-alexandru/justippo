"use client";
// SPDX-License-Identifier: MIT

/**
 * ExchangePanelMobile — Collapsed state with room code input (Sprint 3)
 *
 * Mobile-first panel for Matrix Secure Exchange.
 * Collapsed by default to save screen real estate.
 *
 * WCAG 2.1 AA:
 * - All inputs have associated labels
 * - Error messages use role="alert" + aria-live="assertive"
 * - Focus management on expand/collapse
 */

import { useState, type FormEvent } from "react";

interface ExchangePanelMobileProps {
  onCreateRoom?: (roomName: string) => void;
  onJoinRoom?: (roomCode: string) => void;
  isCreating?: boolean;
  isJoining?: boolean;
  error?: string | null;
}

export function ExchangePanelMobile({
  onCreateRoom,
  onJoinRoom,
  isCreating = false,
  isJoining = false,
  error = null,
}: ExchangePanelMobileProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [roomName, setRoomName] = useState("");
  const [roomCode, setRoomCode] = useState("");

  const handleCreate = (e: FormEvent) => {
    e.preventDefault();
    const name = roomName.trim();
    if (!name || isCreating) return;
    onCreateRoom?.(name);
  };

  const handleJoin = (e: FormEvent) => {
    e.preventDefault();
    const code = roomCode.trim();
    if (!code || isJoining) return;
    onJoinRoom?.(code);
  };

  return (
    <section
      className="rounded-[0.5rem] border border-gray-200 bg-white shadow-sm"
      aria-label="Document exchange"
    >
      {/* Header — always visible */}
      <button
        type="button"
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex w-full items-center justify-between px-4 py-3 text-left"
        aria-expanded={isExpanded}
        aria-controls="exchange-panel-content"
      >
        <div className="flex items-center gap-2">
          <span className="text-base" aria-hidden="true">
            🔒
          </span>
          <span className="text-sm font-semibold text-[#0f172a]">
            Secure Exchange
          </span>
        </div>
        <svg
          className={`h-4 w-4 text-gray-500 transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}`}
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={2}
          aria-hidden="true"
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {/* Expandable content */}
      {isExpanded && (
        <div
          id="exchange-panel-content"
          className="border-t border-gray-100 px-4 pb-4"
        >
          {/* Error banner */}
          {error && (
            <div
              role="alert"
              aria-live="assertive"
              className="mt-3 rounded-[0.25rem] border border-[#D4351C]/30 bg-[#D4351C]/5 px-3 py-2"
            >
              <p className="text-xs font-medium text-[#D4351C]">{error}</p>
            </div>
          )}

          {/* Create Room */}
          <form onSubmit={handleCreate} className="mt-4">
            <label
              htmlFor="exchange-room-name"
              className="mb-1 block text-xs font-medium text-gray-600"
            >
              Room name
            </label>
            <div className="flex gap-2">
              <input
                id="exchange-room-name"
                type="text"
                value={roomName}
                onChange={(e) => setRoomName(e.target.value)}
                placeholder="e.g. contract-review-2026"
                className="min-w-0 flex-1 rounded-[0.25rem] border border-gray-300 px-3 py-2 text-sm text-[#0f172a] placeholder:text-gray-400 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
                disabled={isCreating}
                autoComplete="off"
              />
              <button
                type="submit"
                disabled={!roomName.trim() || isCreating}
                className="shrink-0 rounded-[0.25rem] bg-[#1D70B8] px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-[#155d99] disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isCreating ? (
                  <span className="flex items-center gap-1.5">
                    <span className="inline-block h-3.5 w-3.5 animate-spin rounded-full border-2 border-white/40 border-t-white" />
                    Creating
                  </span>
                ) : (
                  "Create"
                )}
              </button>
            </div>
          </form>

          {/* Divider */}
          <div className="my-4 flex items-center gap-3">
            <div className="h-px flex-1 bg-gray-200" />
            <span className="text-xs text-gray-400">or</span>
            <div className="h-px flex-1 bg-gray-200" />
          </div>

          {/* Join Room */}
          <form onSubmit={handleJoin}>
            <label
              htmlFor="exchange-room-code"
              className="mb-1 block text-xs font-medium text-gray-600"
            >
              Room code
            </label>
            <div className="flex gap-2">
              <input
                id="exchange-room-code"
                type="text"
                value={roomCode}
                onChange={(e) => setRoomCode(e.target.value)}
                placeholder="Paste room code"
                className="min-w-0 flex-1 rounded-[0.25rem] border border-gray-300 px-3 py-2 text-sm font-mono text-[#0f172a] placeholder:text-gray-400 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
                disabled={isJoining}
                autoComplete="off"
              />
              <button
                type="submit"
                disabled={!roomCode.trim() || isJoining}
                className="shrink-0 rounded-[0.25rem] border border-[#1D70B8] bg-white px-4 py-2 text-sm font-semibold text-[#1D70B8] transition-colors hover:bg-[#1D70B8]/5 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isJoining ? (
                  <span className="flex items-center gap-1.5">
                    <span className="inline-block h-3.5 w-3.5 animate-spin rounded-full border-2 border-[#1D70B8]/40 border-t-[#1D70B8]" />
                    Joining
                  </span>
                ) : (
                  "Join"
                )}
              </button>
            </div>
          </form>

          {/* Encryption note */}
          <p className="mt-4 text-center text-xs text-gray-400">
            🔐 All transfers end-to-end encrypted
          </p>
        </div>
      )}
    </section>
  );
}
