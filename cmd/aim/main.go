// Command aim serves aim's web UI.
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"log"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/tnek213/aim/internal/server"
	"github.com/tnek213/aim/web"
)

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	err := run(ctx, os.Args[1:], func(addr string) {
		log.Printf("aim serves http://%s", addr)
	})
	if err != nil {
		log.Fatal(err)
	}
}

// run serves aim with the command line args until ctx ends. It calls ready
// with the address it listens on once it accepts connections.
func run(ctx context.Context, args []string, ready func(addr string)) error {
	flags := flag.NewFlagSet("aim", flag.ContinueOnError)
	addr := flags.String("addr", "127.0.0.1:8080", "address to listen on")
	devServer := flags.String("dev-server", "", "URL of a Vite dev server (npm run dev in web) to proxy the web UI to, instead of serving the embedded build")
	if err := flags.Parse(args); err != nil {
		return err
	}

	ui := server.UI(web.Dist())
	if *devServer != "" {
		target, err := url.Parse(*devServer)
		if err != nil {
			return fmt.Errorf("-dev-server: %w", err)
		}
		if (target.Scheme != "http" && target.Scheme != "https") || target.Host == "" {
			return fmt.Errorf("-dev-server: %q is not an http or https URL, such as http://localhost:5173", *devServer)
		}
		ui = server.DevProxy(target)
	}
	mux := http.NewServeMux()
	mux.Handle("GET /", ui)

	listener, err := net.Listen("tcp", *addr)
	if err != nil {
		return err
	}
	srv := &http.Server{Handler: mux, ReadHeaderTimeout: 10 * time.Second}
	served := make(chan error, 1)
	go func() { served <- srv.Serve(listener) }()
	ready(listener.Addr().String())

	select {
	case err := <-served:
		return err
	case <-ctx.Done():
	}
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		return fmt.Errorf("shut down: %w", err)
	}
	if err := <-served; !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}
