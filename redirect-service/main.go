// Command redirect-service sends a job query to an external job platform.
package main

import (
	"log"
	"net/http"
	"net/url"
	"os"
	"regexp"
	"strings"
)

var nonSlug = regexp.MustCompile(`[^a-z0-9]+`)

func slugify(s string) string {
	s = strings.NewReplacer("c++", "c plus plus", "c#", "c sharp", ".net", " dot net").
		Replace(strings.ToLower(s))
	return strings.Trim(nonSlug.ReplaceAllString(s, "-"), "-")
}

func withParams(base string, pairs ...string) string {
	v := url.Values{}
	for i := 0; i+1 < len(pairs); i += 2 {
		if pairs[i+1] != "" {
			v.Set(pairs[i], pairs[i+1])
		}
	}
	return base + "?" + v.Encode()
}

// Only these hosts can be redirected to, so this is not an open redirect.
var platforms = map[string]func(q, loc string) string{
	"linkedin": func(q, loc string) string {
		return withParams("https://www.linkedin.com/jobs/search/", "keywords", q, "location", loc)
	},
	"indeed": func(q, loc string) string {
		return withParams("https://in.indeed.com/jobs", "q", q, "l", loc)
	},
	"naukri": func(q, loc string) string {
		path := slugify(q)
		if path == "" {
			path = "it"
		}
		path += "-jobs"
		if s := slugify(loc); s != "" {
			path += "-in-" + s
		}
		return withParams("https://www.naukri.com/"+path, "k", q, "l", loc)
	},
	"google": func(q, loc string) string {
		search := q + " jobs"
		if loc != "" {
			search += " in " + loc
		}
		return withParams("https://www.google.com/search", "q", search)
	},
}

func redirect(w http.ResponseWriter, r *http.Request) {
	params := r.URL.Query()
	build, ok := platforms[strings.ToLower(params.Get("platform"))]
	q := strings.TrimSpace(params.Get("q"))
	if !ok || q == "" || len(q) > 200 {
		http.Error(w, "a valid platform and q (max 200 bytes) are required", http.StatusBadRequest)
		return
	}
	http.Redirect(w, r, build(q, strings.TrimSpace(params.Get("location"))), http.StatusFound)
}

func main() {
	port := os.Getenv("REDIRECT_PORT")
	if port == "" {
		port = "3002"
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /api/redirect", redirect)
	log.Fatal(http.ListenAndServe("127.0.0.1:"+port, mux))
}
