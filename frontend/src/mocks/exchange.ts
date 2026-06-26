// SPDX-License-Identifier: MIT
/**
 * Mock data for Matrix rooms and pending document exchanges.
 *
 * Replace with real Matrix SDK state in Sprint 3.
 * All consumers import from here — swap for live room data without
 * touching any component.
 */

export interface MatrixRoom {
  id: string;
  name: string;
  members: number;
}

export interface PendingExchange {
  id: string;
  filename: string;
  recipient: string;
  status: "awaiting" | "delivered";
  statusLabel: string;
}

export const MATRIX_ROOMS: MatrixRoom[] = [
  { id: "room-1", name: "#eu-hr-docs:matrix.example.de", members: 3 },
  { id: "room-2", name: "#legal-review:matrix.example.fr", members: 5 },
];

export const PENDING_EXCHANGES: PendingExchange[] = [
  {
    id: "ex-1",
    filename: "ehic_guide_de.pdf",
    recipient: "@user:matrix.fr",
    status: "awaiting",
    statusLabel: "Awaiting recipient confirmation",
  },
  {
    id: "ex-2",
    filename: "regulation_883_2004_de.pdf",
    recipient: "@hr:matrix.de",
    status: "delivered",
    statusLabel: "Delivered & Acknowledged",
  },
];
