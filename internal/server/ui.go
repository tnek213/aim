// Package server holds aim's HTTP handlers.
package server

import (
	"errors"
	"io/fs"
	"net/http"
	"path"
	"strings"
)

// UI serves the built single-page app in dist. A missing path without a file
// extension is one of the app's own routes, so it gets index.html and the app
// routes it. A missing file such as a stale asset gets 404.
func UI(dist fs.FS) http.Handler {
	files := http.FileServerFS(dist)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		name := strings.Trim(r.URL.Path, "/")
		if name == "" {
			name = "."
		}
		// The file server cleans or rejects a path that is not valid in dist.
		if !fs.ValidPath(name) {
			files.ServeHTTP(w, r)
			return
		}
		if _, err := fs.Stat(dist, name); errors.Is(err, fs.ErrNotExist) && path.Ext(name) == "" {
			http.ServeFileFS(w, r, dist, "index.html")
			return
		}
		files.ServeHTTP(w, r)
	})
}
