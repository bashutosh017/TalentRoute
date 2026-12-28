package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestRedirect(t *testing.T) {
	cases := []struct {
		query, want string
		status      int
	}{
		{"platform=linkedin&q=Data+Analyst&location=Pune", "linkedin.com/jobs/search/?keywords=Data+Analyst&location=Pune", 302},
		{"platform=naukri&q=C%2B%2B+Developer", "naukri.com/c-plus-plus-developer-jobs?k=C%2B%2B+Developer", 302},
		{"platform=indeed&q=Java", "in.indeed.com/jobs?q=Java", 302},
		{"platform=evil&q=Java", "", 400},
		{"platform=google&q=+", "", 400},
	}
	for _, c := range cases {
		w := httptest.NewRecorder()
		redirect(w, httptest.NewRequest(http.MethodGet, "/api/redirect?"+c.query, nil))
		if w.Code != c.status || !strings.Contains(w.Header().Get("Location"), c.want) {
			t.Errorf("%s: got %d %q", c.query, w.Code, w.Header().Get("Location"))
		}
	}
}
