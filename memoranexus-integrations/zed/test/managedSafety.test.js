import { test } from "node:test";
import assert from "node:assert/strict";
import {
  mkdtempSync,
  writeFileSync,
  readFileSync,
  existsSync,
  rmSync,
  mkdirSync,
  symlinkSync,
  linkSync,
  lstatSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import {
  BEGIN_MARKER,
  END_MARKER,
  MalformedManagedBlockError,
  writeRule,
  clearRule,
} from "../src/rulesFile.js";
import { main } from "../src/cli.js";

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "mn-zed-marker-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return {
    dir,
    rule: join(dir, "AGENTS.md"),
    settings: join(dir, "settings.json"),
    config: join(dir, "config.json"),
  };
}

const badPatterns = [
  `${BEGIN_MARKER}\nprivate\n`,
  `${END_MARKER}\nprivate\n`,
  `${END_MARKER}\n${BEGIN_MARKER}\n`,
  `${BEGIN_MARKER}\n${BEGIN_MARKER}\n${END_MARKER}\n${END_MARKER}\n`,
  `${BEGIN_MARKER}\none\n${END_MARKER}\n${BEGIN_MARKER}\ntwo\n${END_MARKER}\n`,
  `inline ${BEGIN_MARKER}\nprivate\n${END_MARKER}\n`,
  `${BEGIN_MARKER}\nprivate\ninline ${END_MARKER}\n`,
  `    ${BEGIN_MARKER}\nprivate\n${END_MARKER}\n`,
  `\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\nX\u2028\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\nX\u2029\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\nX\u0085\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\rX\u2028\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `heading\r\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\n\`\`\`\u00a0\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\n\`\`\`\u2028\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\n\`\`\`\u2029\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`\n\`\`\`\u0085\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `\`\`\`python\nprint('closed')\n\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n`,
  `~~~js\nclosed\n~~~\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n`,
  `\ufeff\`\`\`\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n\`\`\`\n`,
  `<pre>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n</pre>\n`,
  `<script>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n</script>\n`,
  `<style>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n</style>\n`,
  `<textarea>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n</textarea>\n`,
  `<div>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n</div>\n`,
  `<!-- user example\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n-->\n`,
  `<![CDATA[\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n]]>\n`,
  `<pre>closed example</pre>\n${BEGIN_MARKER}\nprivate\n${END_MARKER}\n`,
  `${BEGIN_MARKER}\n<pre>\nprivate\n${END_MARKER}\n</pre>\n`,
];
for (const [i, pattern] of badPatterns.entries()) {
  for (const [opName, operation] of [
    ["write", (p) => writeRule(p, "updated")],
    ["clear", clearRule],
  ]) {
    test(`${opName} preserves every byte for malformed pattern ${i}`, (t) => {
      const { rule } = fixture(t);
      const prefix = pattern.startsWith("\ufeff") ? "" : "  user before\r\n";
      const before = Buffer.from(`${prefix}${pattern}    缩进保持\r\nlast line`);
      writeFileSync(rule, before);
      assert.throws(() => operation(rule), MalformedManagedBlockError);
      assert.deepEqual(readFileSync(rule), before);
    });
  }
}

test("valid block replacement and uninstall preserve user bytes, indentation and CRLF", (t) => {
  const { rule } = fixture(t);
  const before = Buffer.from("    first line\r\n\r\n");
  const after = Buffer.from("    缩进保持\r\nlast line");
  const block = Buffer.from(`${BEGIN_MARKER}\r\nold\r\n${END_MARKER}\r\n`);
  writeFileSync(rule, Buffer.concat([before, block, after]));
  writeRule(rule, "updated");
  const once = readFileSync(rule);
  writeRule(rule, "updated");
  assert.deepEqual(readFileSync(rule), once);
  clearRule(rule);
  assert.deepEqual(readFileSync(rule), Buffer.concat([before, after]));
});

test("invalid UTF-8 is rejected without changing the file", (t) => {
  const { rule } = fixture(t);
  const before = Buffer.from([0x61, 0xff, 0xfe]);
  writeFileSync(rule, before);
  assert.throws(() => writeRule(rule), MalformedManagedBlockError);
  assert.deepEqual(readFileSync(rule), before);
});

for (const command of ["init", "uninstall"]) {
  for (const [description, bytes] of [
    ["ambiguous", Buffer.from(`${BEGIN_MARKER}\nCANARY - KEEP THIS\n`)],
    ["invalid UTF-8", Buffer.from([0x61, 0xff, 0xfe])],
  ]) {
    test(`${command} rejects ${description} before touching any target`, (t) => {
      const { rule, settings, config } = fixture(t);
      writeFileSync(rule, bytes);
      const settingsBefore = Buffer.from('{"keep":true}\n');
      writeFileSync(settings, settingsBefore);
      let err = "";
      const original = process.stderr.write;
      process.stderr.write = (chunk) => {
        err += chunk;
        return true;
      };
      try {
        const args = [
          command,
          "--settings-path",
          settings,
          "--rules-path",
          rule,
          "--config-path",
          config,
        ];
        if (command === "init")
          args.push("--api-url", "http://localhost:8888", "--bank-id", "test-bank");
        assert.equal(main(args), 1);
      } finally {
        process.stderr.write = original;
      }
      assert.ok(err.includes("Error:") && err.includes("repair the file") && err.includes(rule));
      assert.deepEqual(readFileSync(rule), bytes);
      assert.deepEqual(readFileSync(settings), settingsBefore);
      assert.equal(existsSync(config), false);
    });
  }
}

test("help describes the actual local built-in default", () => {
  let output = "";
  const original = console.log;
  console.log = (text) => {
    output += `${text}\n`;
  };
  try {
    assert.equal(main(["init", "--help"]), 0);
  } finally {
    console.log = original;
  }
  assert.match(output, /http:\/\/localhost:8888/);
  assert.doesNotMatch(output, /for Cloud/);
});

test("direct buildInstall preflights the rule before modifying settings", async (t) => {
  const { buildInstall } = await import("../src/cli.js");
  const { rule, settings } = fixture(t);
  const bytes = Buffer.from(`${BEGIN_MARKER}\nCANARY\n`);
  const settingsBytes = Buffer.from('{"keep":true}\n');
  writeFileSync(rule, bytes);
  writeFileSync(settings, settingsBytes);
  assert.throws(
    () =>
      buildInstall(
        { memoranexusApiUrl: "http://localhost:8888", memoranexusApiToken: null, bankId: "test" },
        settings,
        rule
      ),
    MalformedManagedBlockError
  );
  assert.deepEqual(readFileSync(rule), bytes);
  assert.deepEqual(readFileSync(settings), settingsBytes);
});

test("UTF-8 BOM belongs to user text and survives rule update and uninstall", (t) => {
  const { rule } = fixture(t);
  const original = Buffer.from([0xef, 0xbb, 0xbf, ...Buffer.from("    keep\r\n")]);
  writeFileSync(rule, original);
  writeRule(rule, "updated");
  assert.ok(
    readFileSync(rule)
      .subarray(0, 3 + Buffer.byteLength(BEGIN_MARKER))
      .equals(Buffer.concat([original.subarray(0, 3), Buffer.from(BEGIN_MARKER)]))
  );
  writeRule(rule, "updated");
  assert.ok(
    readFileSync(rule)
      .subarray(0, 3 + Buffer.byteLength(BEGIN_MARKER))
      .equals(Buffer.concat([original.subarray(0, 3), Buffer.from(BEGIN_MARKER)]))
  );
  clearRule(rule);
  assert.deepEqual(readFileSync(rule), original);
});

test("UTF-8 BOM at the start of an existing block survives update and uninstall", (t) => {
  const { rule } = fixture(t);
  const bom = Buffer.from([0xef, 0xbb, 0xbf]);
  const after = Buffer.from("    keep\r\n");
  writeFileSync(
    rule,
    Buffer.concat([bom, Buffer.from(`${BEGIN_MARKER}\r\nold\r\n${END_MARKER}\r\n`), after])
  );
  writeRule(rule, "updated");
  assert.ok(
    readFileSync(rule)
      .subarray(0, 3 + Buffer.byteLength(BEGIN_MARKER))
      .equals(Buffer.concat([bom, Buffer.from(BEGIN_MARKER)]))
  );
  clearRule(rule);
  assert.deepEqual(readFileSync(rule), Buffer.concat([bom, after]));
});

test("HTML after the managed block is preserved on update and uninstall", (t) => {
  const { rule } = fixture(t);
  for (const content of [
    "<pre>\nUSER CONTENT\n</pre>\r\n",
    "\`\`\`python\nprint('keep')\n\`\`\`\n",
    "~~~\nkeep\n~~~\n",
  ]) {
    const original = Buffer.from(content);
    writeFileSync(rule, original);
    writeRule(rule, "updated");
    clearRule(rule);
    assert.deepEqual(readFileSync(rule), original);
  }
});

for (const kind of ["directory", "symlink", "broken_symlink", "hardlink"]) {
  for (const command of ["init", "uninstall"]) {
    test(`${command} refuses ${kind} rules path before touching settings`, (t) => {
      const { dir, rule, settings, config } = fixture(t);
      const target = join(dir, "target");
      if (kind === "directory") {
        mkdirSync(rule);
        writeFileSync(join(rule, "canary"), "keep");
      } else {
        if (kind !== "broken_symlink") writeFileSync(target, "keep");
        try {
          if (kind === "hardlink") linkSync(target, rule);
          else symlinkSync(target, rule);
        } catch (err) {
          if (["EPERM", "EACCES", "ENOSYS", "ENOTSUP"].includes(err.code))
            return t.skip("Link type not supported here");
          throw err;
        }
      }
      const settingsBefore = Buffer.from('{"keep":true}\n');
      writeFileSync(settings, settingsBefore);
      let err = "";
      const previous = process.stderr.write;
      process.stderr.write = (chunk) => {
        err += chunk;
        return true;
      };
      try {
        const args = [
          command,
          "--settings-path",
          settings,
          "--rules-path",
          rule,
          "--config-path",
          config,
        ];
        if (command === "init")
          args.push("--api-url", "http://localhost:8888", "--bank-id", "test-bank");
        assert.equal(main(args), 1);
      } finally {
        process.stderr.write = previous;
      }
      assert.ok(err.includes("repair the file") && err.includes(rule));
      assert.deepEqual(readFileSync(settings), settingsBefore);
      assert.equal(existsSync(config), false);
      if (kind === "directory") assert.equal(readFileSync(join(rule, "canary"), "utf8"), "keep");
      else if (kind === "broken_symlink") assert.ok(lstatSync(rule).isSymbolicLink());
      else assert.equal(readFileSync(target, "utf8"), "keep");
    });
  }
}

test("unsafe generated rule is rejected before writing or creating a file", (t) => {
  const { dir, rule } = fixture(t);
  const original = Buffer.from("USER KEEP\r\n");
  writeFileSync(rule, original);
  for (const body of ["Remember `<team>`", `nested ${BEGIN_MARKER}`]) {
    assert.throws(() => writeRule(rule, body), MalformedManagedBlockError);
    assert.deepEqual(readFileSync(rule), original);
  }
  const missing = join(dir, "missing.md");
  assert.throws(() => writeRule(missing, "Remember `<team>`"), MalformedManagedBlockError);
  assert.equal(existsSync(missing), false);
});
