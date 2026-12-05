// Copy into the pinned ARTEX server package. Run only against a fresh,
// disposable PostgreSQL database prepared for this test.
package server

import (
	"bytes"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
	"time"

	"github.com/Autumn-27/artex/db"
	"golang.org/x/crypto/bcrypt"
)

func TestPanelPostgresEvidenceBoundary(t *testing.T) {
	if os.Getenv("ARTEX_PHASE6_DISPOSABLE") != "1" {
		t.Skip("requires disposable PostgreSQL")
	}
	dsn, _, err := db.DSN()
	if err != nil {
		t.Fatal("no database configuration")
	}
	pg, err := db.Open(dsn)
	if err != nil {
		t.Fatal("PostgreSQL connection failed")
	}
	defer pg.Close()
	if err := pg.InitSecrets(t.TempDir()); err != nil {
		t.Fatal("test secret store setup failed")
	}
	data := t.TempDir()
	key := make([]byte, 32)
	if _, err := rand.Read(key); err != nil {
		t.Fatal("fixture randomness failed")
	}
	secret := func() string {
		b := make([]byte, 24)
		if _, err := rand.Read(b); err != nil {
			t.Fatal("fixture randomness failed")
		}
		return hex.EncodeToString(b)
	}
	shared, a, b := secret(), secret(), secret()
	users := map[string]string{"fixture-a-" + secret()[:12]: a, "fixture-b-" + secret()[:12]: b}
	hash := func(s string) string {
		h, err := bcrypt.GenerateFromPassword([]byte(s), bcrypt.MinCost)
		if err != nil {
			t.Fatal("fixture hash failed")
		}
		return string(h)
	}
	if err := pg.SetSetting(authPassKey, hash(shared)); err != nil {
		t.Fatal("fixture settings failed")
	}
	for name, pw := range users {
		if _, err := pg.CreateUser(db.NewUser{Username: name, PasswordHash: hash(pw)}); err != nil {
			t.Fatal("fixture account creation failed")
		}
	}
	newPanel := func(conn *db.DB) *Server {
		manager := &Manager{pg: conn, dir: data, tasks: map[string]*Task{}}
		return &Server{m: manager, engine: NewEngine(manager), jwtKey: key,
			loginLimit: newLoginLimiter(time.Now), pwdLimit: newLoginLimiter(time.Now)}
	}
	panel := newPanel(pg)
	call := func(s *Server, method, path, token string, body []byte) *httptest.ResponseRecorder {
		req := httptest.NewRequest(method, path, bytes.NewReader(body))
		if token != "" {
			req.Header.Set("Authorization", "Bearer "+token)
		}
		req.Header.Set("Content-Type", "application/json")
		rec := httptest.NewRecorder()
		s.Handler().ServeHTTP(rec, req)
		return rec
	}
	login := func(s *Server, user, pw string) *httptest.ResponseRecorder {
		body, _ := json.Marshal(map[string]string{"username": user, "password": pw})
		return call(s, http.MethodPost, "/api/auth/login", "", body)
	}
	t.Run("independent_accounts_rejected_and_shared_operator_accepted", func(t *testing.T) {
		for user, pw := range users {
			if got := login(panel, user, pw).Code; got != http.StatusUnauthorized {
				t.Fatalf("independent login returned %d", got)
			}
		}
	})
	rec := login(panel, "ARTEX", shared)
	var loginResult struct {
		Token string `json:"token"`
	}
	if rec.Code != http.StatusOK || json.Unmarshal(rec.Body.Bytes(), &loginResult) != nil || loginResult.Token == "" {
		t.Fatalf("shared operator login did not complete, status=%d", rec.Code)
	}

	// Create synthetic metadata through the actual manager, without starting
	// the model-backed planner that follows the panel's task-create route.
	task, err := panel.m.CreateTaskWithOptions("phase-six fixture", "retain synthetic metadata", db.TaskCreateOptions{})
	if err != nil {
		t.Fatal("task persistence fixture failed")
	}
	endpoint := "/api/tasks/" + task.ID
	if got := call(panel, http.MethodGet, endpoint, "", nil).Code; got != http.StatusUnauthorized {
		t.Fatalf("no-session task read returned %d", got)
	}
	if got := call(panel, http.MethodGet, endpoint, loginResult.Token, nil).Code; got != http.StatusOK {
		t.Fatalf("shared operator task read returned %d", got)
	}
	t.Run("task_metadata_reloads_over_new_database_connection", func(t *testing.T) {
		reopened, err := db.Open(dsn)
		if err != nil {
			t.Fatal("reopen failed")
		}
		defer reopened.Close()
		restarted := newPanel(reopened)
		restarted.loadPasswordVersion()
		restarted.m.LoadExisting()
		response := call(restarted, http.MethodGet, endpoint, loginResult.Token, nil)
		var dto struct {
			ID          string `json:"id"`
			Description string `json:"description"`
		}
		if response.Code != http.StatusOK || json.Unmarshal(response.Body.Bytes(), &dto) != nil ||
			dto.ID != task.ID || dto.Description != "phase-six fixture" {
			t.Fatalf("reopened task lookup failed, status=%d", response.Code)
		}
	})
}
