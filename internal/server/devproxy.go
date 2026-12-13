package server

import (
	"net/http"
	"net/http/httputil"
	"net/url"
)

// DevProxy forwards every request to the Vite dev server at target, so the UI
// reloads on save during development. Vite's hot reload websocket goes
// through too, as the reverse proxy passes protocol upgrades on.
func DevProxy(target *url.URL) http.Handler {
	return &httputil.ReverseProxy{
		Rewrite: func(r *httputil.ProxyRequest) {
			r.SetURL(target)
		},
	}
}
