// SPDX-License-Identifier: MIT
// DRY: Single source of truth lives in @justippo/shared.
// Re-export here so existing @/lib/diff imports keep working.
export { type DiffBlock, splitIntoBlocks, computeDiff } from "@justippo/shared";
