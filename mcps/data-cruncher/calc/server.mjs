// Calc: an MCP server (streamable HTTP) with statistics tools. Node's standard library only.
import { createServer } from "node:http";

const NAME = "calc";
const VERSION = "0.1.0";
const SUPPORTED = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const PORT = Number(process.argv[process.argv.indexOf("--port") + 1]) || 8732; // the family's args pass --port

const numbers = { type: "array", items: { type: "number" }, minItems: 1, description: "The values." };
const tool = (name, description, properties, required) => ({
  name,
  description,
  inputSchema: { type: "object", properties, required },
});

const TOOLS = [
  tool("describe", "Count, minimum, maximum, mean, median and standard deviation of a list of numbers.", { numbers }, ["numbers"]),
  tool("percent_change", "The change from an old value to a new one, in percent.", { old: { type: "number" }, new: { type: "number" } }, ["old", "new"]),
  tool("correlation", "Pearson correlation of two lists of the same length, from -1 to 1.", { xs: numbers, ys: numbers }, ["xs", "ys"]),
  tool("percentile", "The p-th percentile (0 to 100) of a list of numbers, by linear interpolation.", { numbers, p: { type: "number" } }, ["numbers", "p"]),
];

function list(value, label) {
  if (!Array.isArray(value) || value.length === 0 || !value.every(Number.isFinite)) {
    throw new Error(`${label} must be a non-empty list of numbers`);
  }
  return value;
}
const sum = (xs) => xs.reduce((a, b) => a + b, 0);
const mean = (xs) => sum(xs) / xs.length;
const sorted = (xs) => [...xs].sort((a, b) => a - b);
const stdev = (xs) => (xs.length < 2 ? 0 : Math.sqrt(sum(xs.map((x) => (x - mean(xs)) ** 2)) / (xs.length - 1)));
const round = (x) => Number(x.toPrecision(6));

function percentile(xs, p) {
  if (!(p >= 0 && p <= 100)) throw new Error("p must be between 0 and 100");
  const s = sorted(xs);
  const at = (p / 100) * (s.length - 1);
  const low = Math.floor(at);
  return s[low] + (s[Math.ceil(at)] - s[low]) * (at - low);
}

const FUNCTIONS = {
  describe: ({ numbers: xs }) => {
    const v = list(xs, "numbers");
    const s = sorted(v);
    return `count ${v.length}, min ${s[0]}, max ${s.at(-1)}, mean ${round(mean(v))}, median ${round(percentile(v, 50))}, stdev ${round(stdev(v))}`;
  },
  percent_change: ({ old, new: next }) => {
    if (!Number.isFinite(old) || !Number.isFinite(next)) throw new Error("old and new must be numbers");
    if (old === 0) throw new Error("the old value is 0, so a percentage change is undefined");
    return `${round(((next - old) / Math.abs(old)) * 100)}%`;
  },
  correlation: ({ xs, ys }) => {
    const a = list(xs, "xs");
    const b = list(ys, "ys");
    if (a.length !== b.length || a.length < 2) throw new Error("xs and ys need the same length, at least 2");
    const [ma, mb] = [mean(a), mean(b)];
    const cov = sum(a.map((x, i) => (x - ma) * (b[i] - mb)));
    const denom = Math.sqrt(sum(a.map((x) => (x - ma) ** 2)) * sum(b.map((y) => (y - mb) ** 2)));
    if (denom === 0) throw new Error("one of the lists does not vary, so there is no correlation");
    return String(round(cov / denom));
  },
  percentile: ({ numbers: xs, p }) => String(round(percentile(list(xs, "numbers"), p))),
};

function respond(message) {
  const { id, method, params = {} } = message;
  if (id === undefined || id === null) return null; // a notification: no reply
  const fail = (code, text) => ({ jsonrpc: "2.0", id, error: { code, message: text } });
  let result;
  if (method === "initialize") {
    const asked = params.protocolVersion;
    result = {
      protocolVersion: SUPPORTED.includes(asked) ? asked : SUPPORTED[0],
      capabilities: { tools: {} },
      serverInfo: { name: NAME, version: VERSION },
    };
  } else if (method === "ping") {
    result = {};
  } else if (method === "tools/list") {
    result = { tools: TOOLS };
  } else if (method === "tools/call") {
    const run = FUNCTIONS[params.name];
    if (!run) return fail(-32602, `Unknown tool: ${params.name}`);
    try {
      result = { content: [{ type: "text", text: run(params.arguments ?? {}) }], isError: false };
    } catch (e) {
      result = { content: [{ type: "text", text: `${e.name}: ${e.message}` }], isError: true };
    }
  } else {
    return fail(-32601, `Method not found: ${method}`);
  }
  return { jsonrpc: "2.0", id, result };
}

function send(res, status, body) {
  const data = body === undefined ? "" : JSON.stringify(body);
  res.writeHead(status, { "Content-Length": Buffer.byteLength(data), ...(body === undefined ? {} : { "Content-Type": "application/json" }) });
  res.end(data);
}

createServer((req, res) => {
  if (req.method !== "POST") {
    res.writeHead(405, { Allow: "POST", "Content-Length": 0 }); // no stream of its own, no sessions
    return res.end();
  }
  if (req.url.split("?")[0] !== "/mcp") return send(res, 404);
  const origin = req.headers.origin;
  if (origin && !/^http:\/\/(127\.0\.0\.1|localhost)/.test(origin)) return send(res, 403); // another site must not drive a local server
  const chunks = [];
  req.on("data", (chunk) => chunks.push(chunk));
  req.on("end", () => {
    let body;
    try {
      body = JSON.parse(Buffer.concat(chunks).toString() || "null");
    } catch {
      return send(res, 400, { jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } });
    }
    if (Array.isArray(body) && body.length) { // a batch, which older clients may send
      const replies = body.map((m) => (m && typeof m === "object" ? respond(m) : null)).filter(Boolean);
      return replies.length ? send(res, 200, replies) : send(res, 202);
    }
    if (!body || typeof body !== "object" || Array.isArray(body)) {
      return send(res, 400, { jsonrpc: "2.0", id: null, error: { code: -32600, message: "Invalid Request" } });
    }
    const reply = respond(body);
    return reply ? send(res, 200, reply) : send(res, 202);
  });
}).listen(PORT, "127.0.0.1", () => console.error(`${NAME} MCP server on http://127.0.0.1:${PORT}/mcp`));
