package server_test

import (
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"testing"

	"github.com/tnek213/aim/internal/server"
)

func TestDevProxyForwardsPathAndQueryToTheDevServer(t *testing.T) {
	vite := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_, _ = io.WriteString(w, "vite "+r.URL.RequestURI())
	}))
	defer vite.Close()
	target, err := url.Parse(vite.URL)
	if err != nil {
		t.Fatal(err)
	}

	code, body := get(t, server.DevProxy(target), "/src/main.tsx?t=1")
	if code != http.StatusOK || body != "vite /src/main.tsx?t=1" {
		t.Fatalf("got %d %q", code, body)
	}
}
