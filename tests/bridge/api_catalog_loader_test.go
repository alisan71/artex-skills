// Copy this test into sandbox at the recorded ARTEX pin.
package sandbox

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/Autumn-27/norma/skill"
)

func TestAPICatalogSkillDiscovery(t *testing.T) {
	root := os.Getenv("ARTEX_CATALOG_BUNDLE")
	if root == "" {
		t.Skip("requires staged local Skill bundle")
	}
	registry, err := skill.LoadDir(filepath.Join(root, "skills"))
	if err != nil {
		t.Fatal(err)
	}
	expected := []string{"api-authorization-auditor", "api-coverage-analyzer",
		"api-regression-completion-auditor", "api-test-case-generator", "stateful-api-workflow-tester"}
	if len(registry.List()) != len(expected) {
		t.Fatal("unexpected Skill count")
	}
	for _, name := range expected {
		entry, ok := registry.Get(name)
		if !ok || entry.Name != name || entry.Description == "" || entry.Compatibility == "" ||
			len(entry.MCPs) != 0 || !strings.Contains(entry.Instructions, "api_testing.py "+name) {
			t.Fatalf("unexpected Skill metadata for %s", name)
		}
	}
}
