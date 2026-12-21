package main

import (
	"context"
	"fmt"
	"net/http"
	"os"
	"time"

	memoranexus "github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go"
)

const memBankID = "memories-demo-bank"

func main() {
	// Guard is outside documentation snippets: these examples may delete fixed resources.
	if os.Getenv("MEMORANEXUS_DOCS_DISPOSABLE_SERVER") != "1" {
		fmt.Fprintln(os.Stderr, "Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.")
		os.Exit(2)
	}

	apiURL := os.Getenv("MEMORANEXUS_API_URL")
	if apiURL == "" {
		apiURL = "http://localhost:8888"
	}

	cfg := memoranexus.NewConfiguration()
	cfg.Servers = memoranexus.ServerConfigurations{{URL: apiURL}}
	client := memoranexus.NewAPIClient(cfg)
	ctx := context.Background()

	// =============================================================================
	// Setup (not shown in docs)
	// =============================================================================
	client.BanksAPI.CreateOrUpdateBank(ctx, memBankID).
		CreateBankRequest(memoranexus.CreateBankRequest{
			Name: *memoranexus.NewNullableString(memoranexus.PtrString("Memories Demo")),
		}).Execute()
	for _, content := range []string{
		"The assistant visited Paris in 2023.",
		"The deploy server srv-04 runs PostgreSQL 14.",
	} {
		client.MemoryAPI.RetainMemories(ctx, memBankID).
			RetainRequest(memoranexus.RetainRequest{
				Items: []memoranexus.MemoryItem{{Content: memoranexus.TextContent(content)}},
			}).Execute()
	}
	time.Sleep(3 * time.Second)

	// =============================================================================
	// Doc Examples
	// =============================================================================

	// [docs:list-memories]
	// List active memory units. Pass state=invalidated to list the archive.
	memories, _, _ := client.MemoryAPI.ListMemories(ctx, memBankID).Execute()
	for _, unit := range memories.GetItems() {
		fmt.Printf("- [%v] %v\n", unit.GetFactType(), unit.GetText())
	}

	// Filter to only the invalidated facts (e.g. to review duplicates).
	invalidated, _, _ := client.MemoryAPI.ListMemories(ctx, memBankID).State("invalidated").Execute()
	fmt.Printf("%d invalidated fact(s)\n", len(invalidated.GetItems()))
	// [/docs:list-memories]

	// Pick a raw fact (world/experience) to curate below.
	var memoryID string
	for _, unit := range memories.GetItems() {
		if ft := unit.GetFactType(); ft == "world" || ft == "experience" {
			memoryID = unit.Id
			break
		}
	}

	if memoryID != "" {
		// [docs:get-memory]
		// Fetch a single memory unit (metadata, entities, dates, state).
		memory, _, _ := client.MemoryAPI.GetMemory(ctx, memBankID, memoryID).Execute()
		fmt.Printf("Memory: %v\n", memory)
		// [/docs:get-memory]

		// [docs:get-memories]
		// Fetch several memory units by ID in one request (up to 100), keyed by ID.
		// IDs that do not exist or that you cannot read come back in Missing.
		found, _, _ := client.MemoryAPI.GetMemories(ctx, memBankID).
			GetMemoryUnitsRequest(*memoranexus.NewGetMemoryUnitsRequest([]string{memoryID})).Execute()
		fmt.Printf("Found: %d  Missing: %v\n", len(found.Items), found.Missing)
		// [/docs:get-memories]

		// [docs:edit-memory]
		// Correct the fact's text. Re-embeds, drops derived observations/links,
		// may queue graph maintenance and enabled consolidation; check completion.
		client.MemoryAPI.UpdateMemory(ctx, memBankID, memoryID).
			UpdateMemoryRequest(memoranexus.UpdateMemoryRequest{
				Text:   *memoranexus.NewNullableString(memoranexus.PtrString("The user visited Paris in 2023.")),
				Reason: *memoranexus.NewNullableString(memoranexus.PtrString("wrong subject")),
			}).Execute()
		// [/docs:edit-memory]

		// [docs:edit-memory-fields]
		// Correct dates, fact type, and entities in one call. "" clears a field;
		// entities replaces the set ([] detaches all); omit to leave unchanged.
		// ResolveEntities false keeps the entity names you wrote from being matched
		// onto a similar entity that already exists.
		client.MemoryAPI.UpdateMemory(ctx, memBankID, memoryID).
			UpdateMemoryRequest(memoranexus.UpdateMemoryRequest{
				OccurredStart:   *memoranexus.NewNullableString(memoranexus.PtrString("2023-06-01")),
				FactType:        *memoranexus.NewNullableString(memoranexus.PtrString("experience")),
				Entities:        []string{"Alice", "Paris"},
				ResolveEntities: memoranexus.PtrBool(false),
			}).Execute()
		// [/docs:edit-memory-fields]

		// [docs:invalidate-memory]
		// Soft-retire a fact: removed from recall/consolidation/graph, links pruned,
		// dependent observations and their history may be removed; the fact is archived.
		client.MemoryAPI.UpdateMemory(ctx, memBankID, memoryID).
			UpdateMemoryRequest(memoranexus.UpdateMemoryRequest{
				State:  *memoranexus.NewNullableString(memoranexus.PtrString("invalidated")),
				Reason: *memoranexus.NewNullableString(memoranexus.PtrString("server decommissioned 2026-06-01")),
			}).Execute()
		// [/docs:invalidate-memory]

		// [docs:restore-memory]
		// Restore a previously invalidated fact.
		client.MemoryAPI.UpdateMemory(ctx, memBankID, memoryID).
			UpdateMemoryRequest(memoranexus.UpdateMemoryRequest{
				State: *memoranexus.NewNullableString(memoranexus.PtrString("valid")),
			}).Execute()
		// [/docs:restore-memory]

		// [docs:invalidate-memories]
		// Retire many facts in one call (up to 1000 ids). Each id gets a status:
		// invalidated, already_invalidated, not_found or not_curatable.
		result, _, _ := client.MemoryAPI.InvalidateMemories(ctx, memBankID).
			InvalidateMemoriesRequest(memoranexus.InvalidateMemoriesRequest{
				MemoryIds: []string{memoryID},
				Reason:    *memoranexus.NewNullableString(memoranexus.PtrString("duplicate")),
			}).Execute()
		for _, item := range result.GetResults() {
			fmt.Println(item.GetMemoryId(), item.GetStatus())
		}
		// [/docs:invalidate-memories]
	}

	// An observation (derived) exposes how it evolved as sources arrived.
	var observationID string
	for _, unit := range memories.GetItems() {
		if unit.GetFactType() == "observation" {
			observationID = unit.Id
			break
		}
	}
	if observationID != "" {
		// [docs:observation-history]
		// Get the refresh history of a derived observation.
		history, _, _ := client.MemoryAPI.GetObservationHistory(ctx, memBankID, observationID).Execute()
		fmt.Printf("Observation history: %v\n", history)
		// [/docs:observation-history]
	}

	// =============================================================================
	// Cleanup (not shown in docs)
	// =============================================================================
	req, _ := http.NewRequest("DELETE", fmt.Sprintf("%s/v1/default/banks/%s", apiURL, memBankID), nil)
	http.DefaultClient.Do(req)

	fmt.Println("memories.go: All examples passed")
}
