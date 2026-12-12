import { test } from "node:test";
import assert from "node:assert/strict";
import { TaskRunner } from "../src/core/task-runner.js";
import { AgentError } from "../src/utils/errors.js";

// Trusted test-only router. Not an exposed policy or general-purpose executor.
const router = { resolve(task) {
  if (task.type !== "fixture.sum") throw new AgentError("Unknown fixture", "UNKNOWN");
  return { capabilityName: "fixture", capability: { async execute(t) {
    if (!Array.isArray(t.values) || !t.values.every(Number.isSafeInteger))
      throw new AgentError("Invalid fixture", "INVALID");
    return t.values.reduce((a,b) => a+b,0);
  }}};
}};
test("dispatches one registered deterministic task", async () => {
  const result = await new TaskRunner({ router }).execute({type:"fixture.sum",values:[1,2,3]});
  assert.equal(result.ok,true);
  assert.equal(result.result,6);
  assert.equal(result.capability,"fixture");
});
test("standardizes capability failure", async () => {
  const result = await new TaskRunner({ router }).execute({type:"fixture.sum",values:["bad"]});
  assert.equal(result.ok,false);
  assert.equal(result.error.code,"INVALID");
});
test("rejects unknown routes before executing", async () => {
  await assert.rejects(new TaskRunner({ router }).execute({type:"shell.execute"}),{code:"UNKNOWN"});
});
