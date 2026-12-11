import { describe, it, expect } from "vitest";
import { buildClientParams as buildGenParams } from "./gen/core/params.gen";
import { buildClientParams as buildSchemaParams } from "./schema/core/params.gen";

// GHSA-hhx9-57xq-r5rw: a "$<slot>___proto__" key must not replace a slot's prototype.
describe.each([
  ["gen", buildGenParams],
  ["schema", buildSchemaParams],
])("%s buildClientParams", (_name, buildClientParams) => {
  it("keeps __proto__ keys as plain data", () => {
    const payload = { polluted: true };
    const params = buildClientParams([{ $query___proto__: payload }], [{ args: [] }]) as unknown as Record<
      string,
      Record<string, unknown>
    >;

    expect(Object.getPrototypeOf(params.query)).toBeNull();
    expect(Object.hasOwn(params.query, "__proto__")).toBe(true);
    expect((params.query as { polluted?: unknown }).polluted).toBeUndefined();
  });
});
