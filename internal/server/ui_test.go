package server_test

import (
	"io"
	"net/http"
	"net/http/httptest"
	"testing"
	"testing/fstest"

	"github.com/tnek213/aim/internal/server"
)

var dist = fstest.MapFS{
	"index.html":       {Data: []byte("<!doctype html><title>aim</title>")},
	"assets/index.js":  {Data: []byte("console.log('aim')")},
	"assets/index.css": {Data: []byte("body{}")},
	"favicon.svg":      {Data: []byte("<svg/>")},
}

func get(t *testing.T, h http.Handler, path string) (int, string) {
	t.Helper()
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, path, nil))
	body, err := io.ReadAll(rec.Result().Body)
	if err != nil {
		t.Fatal(err)
	}
	return rec.Code, string(body)
}

func TestUIServesIndexAtRoot(t *testing.T) {
	code, body := get(t, server.UI(dist), "/")
	if code != http.StatusOK || body != "<!doctype html><title>aim</title>" {
		t.Fatalf("got %d %q", code, body)
	}
}

func TestUIServesAnAssetAsIs(t *testing.T) {
	code, body := get(t, server.UI(dist), "/assets/index.js")
	if code != http.StatusOK || body != "console.log('aim')" {
		t.Fatalf("got %d %q", code, body)
	}
}

func TestUIServesIndexForAnAppRoute(t *testing.T) {
	code, body := get(t, server.UI(dist), "/runs/42")
	if code != http.StatusOK || body != "<!doctype html><title>aim</title>" {
		t.Fatalf("got %d %q", code, body)
	}
}

func TestUIAnswersNotFoundForAMissingFile(t *testing.T) {
	code, _ := get(t, server.UI(dist), "/assets/gone.js")
	if code != http.StatusNotFound {
		t.Fatalf("got %d, want 404", code)
	}
}
