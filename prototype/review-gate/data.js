// PROTOTYPE, throwaway. Fake data for one review Gate: revision 2 of Task "implement",
// after one send-back. Nothing here is a real API shape.

function hunk(oldStart, newStart, text) {
  let o = oldStart;
  let n = newStart;
  const lines = text.replace(/^\n/, "").replace(/\n$/, "").split("\n").map((raw) => {
    const t = raw[0];
    const body = raw.slice(1);
    if (t === "+") return { type: "add", old: null, new: n++, text: body };
    if (t === "-") return { type: "del", old: o++, new: null, text: body };
    return { type: "ctx", old: o++, new: n++, text: body };
  });
  return { oldStart, newStart, lines };
}

const LIMITER_GO = `
+package ratelimit
+
+import (
+	"context"
+	"sync"
+	"time"
+)
+
+// Limiter is a token bucket shared by all requests of one client.
+type Limiter struct {
+	mu     sync.Mutex
+	tokens float64
+	burst  float64
+	rate   float64
+	last   time.Time
+}
+
+func New(rate float64, burst int) *Limiter {
+	return &Limiter{rate: rate, burst: float64(burst), tokens: float64(burst), last: time.Now()}
+}
+
+func (l *Limiter) Wait(ctx context.Context) error {
+	for {
+		l.mu.Lock()
+		now := time.Now()
+		l.tokens = min(l.burst, l.tokens+now.Sub(l.last).Seconds()*l.rate)
+		l.last = now
+		if l.tokens >= 1 {
+			l.tokens--
+			l.mu.Unlock()
+			return nil
+		}
+		wait := time.Duration((1 - l.tokens) / l.rate * float64(time.Second))
+		l.mu.Unlock()
+		select {
+		case <-ctx.Done():
+			return ctx.Err()
+		case <-time.After(wait):
+		}
+	}
+}`;

const CLIENT_GO = `
 func (c *Client) Do(req *http.Request) (*http.Response, error) {
-	var resp *http.Response
-	var err error
-	for i := 0; i < 3; i++ {
-		resp, err = c.http.Do(req)
-		if err == nil && resp.StatusCode < 500 {
-			return resp, nil
-		}
-		time.Sleep(time.Duration(i+1) * time.Second)
-	}
-	return resp, err
+	return c.retry(req, 3)
+}
+
+func (c *Client) retry(req *http.Request, attempts int) (*http.Response, error) {
+	var resp *http.Response
+	var err error
+	for i := 0; i < attempts; i++ {
+		if err := c.limiter.Wait(req.Context()); err != nil {
+			return nil, err
+		}
+		resp, err = c.http.Do(req)
+		if err == nil && resp.StatusCode < 500 {
+			return resp, nil
+		}
+		time.Sleep(time.Duration(i+1) * time.Second)
+	}
+	return resp, err
 }`;

const DOCS_MD_TEXT = `# Rate limits

The API client waits on a shared **token bucket** before each request.

| Setting | Default |
|---|---|
| \`rate\` | 10 requests/s |
| \`burst\` | 20 |

Retries on 5xx happen *after* the limiter, so a retry also spends a token.

See \`backend/ratelimit\` for the implementation.`;

const DOCS_MD = "\n" + DOCS_MD_TEXT.split("\n").map((l) => "+" + l).join("\n");

const TEST_GO = `
 func TestDoRetries5xx(t *testing.T) {
-	c := New(srv.URL)
+	c := New(srv.URL, WithLimiter(ratelimit.New(1000, 10)))
 	resp, err := c.Do(mustReq(t, srv.URL))
 	if err != nil {
 		t.Fatal(err)
 	}
 }`;

const GATE = {
  run: { name: "add-rate-limit", number: 14, workflow: "feature", source: "tnek213/demo-api (git)" },
  task: { name: "implement", agent: "Claude Code", model: "claude-sonnet-5-5", plan: "Claude Max (yours)" },
  revision: 2,
  revisions: [
    { n: 1, at: "13:02", note: null },
    { n: 2, at: "13:41", note: "Keep the retries for 5xx, and the limiter values must not be hardcoded." },
  ],
  base: "main @ 4f53d26",
  change: {
    message: "Add a token bucket rate limiter to the API client",
  },
  files: [
    { path: "backend/client/client.go", status: "modified", add: 17, del: 10, hunks: [hunk(40, 40, CLIENT_GO)] },
    { path: "backend/client/client_test.go", status: "modified", add: 1, del: 1, hunks: [hunk(12, 12, TEST_GO)] },
    { path: "backend/ratelimit/limiter.go", status: "added", add: 41, del: 0, hunks: [hunk(0, 1, LIMITER_GO)] },
    { path: "docs/rate-limits.md", status: "added", add: 12, del: 0, markdown: DOCS_MD_TEXT, hunks: [hunk(0, 1, DOCS_MD)] },
  ],
  // Revision 1 to revision 2 only, for the "changes since last revision" toggle.
  interdiff: [
    {
      path: "backend/client/client.go", status: "modified", add: 12, del: 4, hunks: [hunk(40, 40, `
 func (c *Client) Do(req *http.Request) (*http.Response, error) {
-	if err := c.limiter.Wait(req.Context()); err != nil {
-		return nil, err
-	}
-	return c.http.Do(req)
+	return c.retry(req, 3)
+}
+
+func (c *Client) retry(req *http.Request, attempts int) (*http.Response, error) {
+	var resp *http.Response
+	var err error
+	for i := 0; i < attempts; i++ {
+		if err := c.limiter.Wait(req.Context()); err != nil {
+			return nil, err
+		}
+		resp, err = c.http.Do(req)`)],
    },
    {
      path: "backend/ratelimit/limiter.go", status: "modified", add: 2, del: 2, hunks: [hunk(18, 18, `
-func New() *Limiter {
-	return &Limiter{rate: 10, burst: 10, tokens: 10, last: time.Now()}
+func New(rate float64, burst int) *Limiter {
+	return &Limiter{rate: rate, burst: float64(burst), tokens: float64(burst), last: time.Now()}
 }`)],
    },
    {
      path: "docs/rate-limits.md", status: "modified", add: 2, del: 0, hunks: [hunk(9, 9, `

+Retries on 5xx happen *after* the limiter, so a retry also spends a token.
+`)],
    },
  ],
  verification: {
    commands: ["go test -race ./...", "golangci-lint run"],
    attempts: [
      {
        n: 1, revision: 1, ok: true, at: "12:58", log: "$ go test -race ./...\nok  demo-api/backend/client 0.412s\nok  demo-api/backend/ratelimit 0.031s\n$ golangci-lint run\n0 issues.",
      },
      {
        n: 1, revision: 2, ok: false, at: "13:37",
        log: "$ go test -race ./...\nok  demo-api/backend/client 0.508s\nok  demo-api/backend/ratelimit 0.029s\n$ golangci-lint run\nbackend/client/client.go:53:3: ineffectual assignment to err (ineffassign)\n1 issue.\nexit status 1",
      },
      {
        n: 2, revision: 2, ok: true, at: "13:40",
        log: "$ go test -race ./...\nok  demo-api/backend/client 0.497s\nok  demo-api/backend/ratelimit 0.030s\n$ golangci-lint run\n0 issues.",
      },
    ],
  },
  finalMessage: `Restored the retries as \`Client.retry\`, which now waits on the limiter before every attempt, so a retry spends a token too.

\`ratelimit.New\` takes \`rate\` and \`burst\`, and the client gets them through \`WithLimiter\`. The defaults (10/s, burst 20) live in \`client.New\`.

I replied to both of your Threads. I did not touch the docs Thread yet.`,
  outputs: [
    { name: "api-notes", path: "handover:api-notes.md", size: "1.2 kB", preview: "Limiter defaults: 10 rps, burst 20.\nRetry spends a token.\nOpen question: per-endpoint limits?" },
  ],
};

let threadSeq = 100;
const INITIAL_THREADS = [
  {
    id: 1, kind: "review",
    anchor: { type: "lines", path: "backend/client/client.go", side: "old", start: 43, end: 49 },
    snippet: "for i := 0; i < 3; i++ {\n\tresp, err = c.http.Do(req)\n\t...",
    outdated: false, resolved: false, agentSkipped: false,
    messages: [
      { who: "user", rev: 1, text: "Why did the retries go away? We need them for 5xx from the gateway." },
      { who: "agent", rev: 2, text: "I misread the Brief. Restored as `retry`, which waits on the limiter before each attempt." },
    ],
  },
  {
    id: 2, kind: "review",
    anchor: { type: "lines", path: "backend/ratelimit/limiter.go", side: "new", start: 18, end: 19 },
    snippet: "func New() *Limiter {\n\treturn &Limiter{rate: 10, burst: 10, tokens: 10, last: time.Now()}",
    outdated: true, resolved: false, agentSkipped: false,
    messages: [
      { who: "user", rev: 1, text: "Hardcoded 10 rps. Make it configurable." },
      { who: "agent", rev: 2, text: "Now `New(rate, burst)`, set by the client." },
    ],
  },
  {
    id: 3, kind: "review",
    anchor: { type: "file", path: "docs/rate-limits.md" },
    snippet: null, outdated: false, resolved: false, agentSkipped: true,
    messages: [{ who: "user", rev: 1, text: "Say what happens when the context is cancelled while waiting." }],
  },
  {
    id: 4, kind: "explanation",
    anchor: { type: "lines", path: "backend/ratelimit/limiter.go", side: "new", start: 10, end: 16 },
    snippet: "type Limiter struct {", outdated: false, resolved: false, agentSkipped: false, newThisRevision: false,
    messages: [{ who: "agent", rev: 1, text: "A small token bucket instead of golang.org/x/time/rate, because the Brief says no new dependencies." }],
  },
  {
    id: 5, kind: "explanation",
    anchor: { type: "dir", path: "backend/ratelimit/" },
    snippet: null, outdated: false, resolved: false, agentSkipped: false, newThisRevision: false,
    messages: [{ who: "agent", rev: 1, text: "Its own package so depguard can stop `client` reaching into limiter internals." }],
  },
  {
    id: 6, kind: "explanation",
    anchor: { type: "lines", path: "backend/client/client.go", side: "new", start: 55, end: 55 },
    snippet: "time.Sleep(time.Duration(i+1) * time.Second)", outdated: false, resolved: false, agentSkipped: false, newThisRevision: true,
    messages: [{ who: "agent", rev: 2, text: "Kept the linear backoff from the old loop rather than switching to exponential, to keep behaviour unchanged." }],
  },
];
