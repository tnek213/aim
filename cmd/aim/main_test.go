package main

import (
	"context"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

// start runs aim with args on a free port and returns its base URL. aim stops
// when the test ends.
func start(t *testing.T, args ...string) string {
	t.Helper()
	ctx, cancel := context.WithCancel(context.Background())
	addrs := make(chan string, 1)
	done := make(chan error, 1)
	go func() {
		done <- run(ctx, append([]string{"-addr", "127.0.0.1:0"}, args...), func(addr string) { addrs <- addr })
	}()
	select {
	case addr := <-addrs:
		t.Cleanup(func() {
			cancel()
			if err := <-done; err != nil {
				t.Errorf("run: %v", err)
			}
		})
		return "http://" + addr
	case err := <-done:
		cancel()
		t.Fatalf("run ended before serving: %v", err)
		return ""
	}
}

func fetch(t *testing.T, url string) string {
	t.Helper()
	res, err := http.Get(url)
	if err != nil {
		t.Fatal(err)
	}
	defer res.Body.Close()
	body, err := io.ReadAll(res.Body)
	if err != nil {
		t.Fatal(err)
	}
	if res.StatusCode != http.StatusOK {
		t.Fatalf("GET %s: %d %q", url, res.StatusCode, body)
	}
	return string(body)
}

func TestAimServesTheEmbeddedWebUI(t *testing.T) {
	body := fetch(t, start(t)+"/")
	if !strings.Contains(body, `<div id="root"></div>`) {
		t.Fatalf("not the web UI page: %q", body)
	}
}

func TestAimDevServerFlagProxiesToTheViteDevServer(t *testing.T) {
	vite := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_, _ = io.WriteString(w, "vite "+r.URL.Path)
	}))
	defer vite.Close()

	body := fetch(t, start(t, "-dev-server", vite.URL)+"/src/main.tsx")
	if body != "vite /src/main.tsx" {
		t.Fatalf("not proxied to the dev server: %q", body)
	}
}

func TestAimRejectsADevServerThatIsNotAnHTTPURL(t *testing.T) {
	for _, devServer := range []string{"localhost:5173", "ftp://localhost:5173", "http://", "::"} {
		t.Run(devServer, func(t *testing.T) {
			// A canceled context ends run at once if it serves after all.
			ctx, cancel := context.WithCancel(context.Background())
			cancel()
			err := run(ctx, []string{"-addr", "127.0.0.1:0", "-dev-server", devServer}, func(string) {
				t.Error("aim served with a bad -dev-server")
			})
			if err == nil || !strings.Contains(err.Error(), "-dev-server") {
				t.Fatalf("got error %v, want one about -dev-server", err)
			}
		})
	}
}
