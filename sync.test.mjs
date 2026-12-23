import test from "node:test";
import assert from "node:assert/strict";
import { sync } from "./sync.mjs";
test("creation, interrupted acknowledgment and later updates use one locked issue", async () => {
  const saved = [];
  const github = {
    paginate: async () => structuredClone(saved),
    rest: {
      issues: {
        create: async ({ title, body }) => {
          const data = {
            title,
            body,
            number: saved.length + 1,
            user: { login: "github-actions[bot]" },
            state: "open",
          };
          saved.push(data);
          return { data };
        },
        lock: async () => {
          saved[0].locked = true;
        },
        update: async ({ body }) => {
          saved[0].body = body;
          return { data: saved[0] };
        },
      },
    },
  };
  const row = { key: "a".repeat(32), body: "Received" };
  let fail = true;
  const api = async (payload) => {
    if (payload.action === "queue") return { items: [row] };
    if (fail) throw Error();
    row.number = payload.number;
  };
  await assert.rejects(sync(github, {}, api));
  fail = false;
  await sync(github, {}, api);
  row.body = "Receipt recorded";
  await sync(github, {}, api);
  assert.equal(row.number, 1);
  assert.equal(saved.length, 1);
  assert(saved[0].locked);
  assert.equal(saved[0].body, row.body);
});
