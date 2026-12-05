// Package sandbox extension for the pinned ARTEX runner.
package sandbox

import (
	"context"
	"errors"
	"os"
	"path/filepath"
	"regexp"
	"time"
)

var apiExecutionID = regexp.MustCompile(`^api-[a-f0-9]{32}$`)

// Recover reconciles a single owned, sealed interrupted execution. Run it on
// the sole service instance for the runner workspace, or after fencing the
// prior instance. Batch scheduling and unowned artifacts belong to operations.
func (a *APIEvidenceAdapter) Recover(ctx context.Context, principal, assessment, id string) (APIEvidenceRun, error) {
	if !apiExecutionID.MatchString(id) {
		return APIEvidenceRun{}, errAPIRejected
	}
	select {
	case a.slot <- struct{}{}:
		defer func() { <-a.slot }()
	case <-ctx.Done():
		return APIEvidenceRun{}, ctx.Err()
	}
	receipt, err := a.Receipt(principal, assessment, id)
	if err != nil {
		return receipt, err
	}
	if (receipt.Status != "INTERRUPTED" && receipt.Status != "FAILED") || (!receipt.CleanupPending && !receipt.Finished.IsZero()) {
		return receipt, nil
	}
	stage := filepath.Join(a.workspace, id)
	info, statErr := os.Lstat(stage)
	if (statErr != nil && !errors.Is(statErr, os.ErrNotExist)) || (info != nil && !info.IsDir()) {
		return receipt, errAPIRejected
	}
	cleanup, cancel := context.WithTimeout(ctx, 15*time.Second)
	defer cancel()
	if _, err := a.client.Delete(cleanup, id); err != nil && !errors.Is(err, ErrNotFound) {
		return receipt, errAPIRejected
	}
	if err := os.RemoveAll(stage); err != nil {
		return receipt, errAPIRejected
	}
	now := time.Now().UTC()
	if receipt.Finished.IsZero() {
		receipt.Finished = now
	}
	receipt.RecoveredAt = &now
	receipt.CleanupPending = false
	receipt.OutputSHA = ""
	receipt.Assertions = nil
	receipt.ScenarioAssertions = nil
	receipt.ScenarioStatus = ""
	if err := a.persist(receipt); err != nil {
		return APIEvidenceRun{}, err
	}
	return receipt, nil
}
