"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const crypto = require("node:crypto");
const { makeHookTrigger } = require("../triggers/_hookFactory");

class ZapierError extends Error {
  constructor(message, code, status) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
const z = { errors: { Error: ZapierError } };
const trigger = makeHookTrigger({
  key: "test",
  noun: "Memory",
  label: "Memory",
  description: "test",
  eventType: "retain.completed",
  sample: { id: "sample" },
});
const { perform, performSubscribe, performList } = trigger.operation;
const raw = '{"event":"retain.completed","id":"evt-1"}';
const event = JSON.parse(raw);
const sign = (secret, body = raw) =>
  "sha256=" + crypto.createHmac("sha256", secret).update(body).digest("hex");
const bundle = (subscribeData, signature, content = raw) => ({
  subscribeData,
  rawRequest: { content, headers: { "x-memoranexus-signature": signature } },
  cleanedRequest: event,
});
const rejected = (fn) =>
  assert.throws(
    fn,
    (error) =>
      error instanceof ZapierError && error.code === "SignatureError" && error.status === 401
  );

test("subscription secret signs a delivery and the exact payload is returned", async () => {
  let request;
  const mockZ = {
    request: async (value) => {
      request = value;
      return { data: { id: "webhook-1" } };
    },
  };
  const subscription = await performSubscribe(mockZ, {
    authData: { apiUrl: "https://example.invalid" },
    inputData: { bank_id: "test-bank" },
    targetUrl: "https://example.invalid/hook",
  });
  assert.equal(subscription.secret, request.body.secret);
  assert.equal(subscription.secret.length, 64);
  assert.deepEqual(perform(z, bundle(subscription, sign(subscription.secret))), [event]);
});

test("missing or empty subscription secrets reject all deliveries", () => {
  for (const subscribeData of [undefined, {}, { secret: "" }, { secret: null }]) {
    rejected(() => perform(z, bundle(subscribeData, sign("attacker-secret"))));
  }
});

test("missing, malformed, incorrect and tampered signatures are rejected", () => {
  const subscription = { secret: "test-secret" };
  for (const signature of [undefined, "", "sha256=deadbeef", sign("wrong-secret")]) {
    rejected(() => perform(z, bundle(subscription, signature)));
  }
  rejected(() => perform(z, bundle(subscription, sign(subscription.secret), raw + " ")));
  rejected(() => perform(z, { subscribeData: subscription, cleanedRequest: event }));
});

test("the returned event comes from the signed body, not an independent parsed field", () => {
  const subscription = { secret: "test-secret" };
  const request = bundle(subscription, sign(subscription.secret));
  request.cleanedRequest = { event: "different", id: "unverified" };
  assert.deepEqual(perform(z, request), [event]);
  request.rawRequest.content = Buffer.from(raw);
  assert.deepEqual(perform(z, request), [event]);
});

test("signed invalid JSON and non-object payloads are rejected", () => {
  const subscription = { secret: "test-secret" };
  for (const body of ["not json", "null", "[]", '"text"']) {
    assert.throws(
      () => perform(z, bundle(subscription, sign(subscription.secret, body), body)),
      (error) =>
        error instanceof ZapierError && error.code === "InvalidPayload" && error.status === 400
    );
  }
});

test("sample listing does not require a subscription secret", () => {
  assert.deepEqual(performList(), [{ id: "sample" }]);
});
