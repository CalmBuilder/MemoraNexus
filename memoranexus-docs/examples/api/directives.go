package main

import (
	"context"
	"fmt"
	"net/http"
	"os"

	memoranexus "github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go"
)

const bankID = "directives-example-bank"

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
	client.BanksAPI.CreateOrUpdateBank(ctx, bankID).
		CreateBankRequest(memoranexus.CreateBankRequest{
			Name: *memoranexus.NewNullableString(memoranexus.PtrString("Test Bank")),
		}).Execute()

	// =============================================================================
	// Doc Examples
	// =============================================================================

	// [docs:create-directive]
	// Create a directive (hard rule for reflect)
	directive, _, _ := client.DirectivesAPI.CreateDirective(ctx, bankID).
		CreateDirectiveRequest(memoranexus.CreateDirectiveRequest{
			Name:    "Formal Language",
			Content: "Always respond in formal English, avoiding slang and colloquialisms.",
		}).Execute()

	fmt.Printf("Created directive: %s\n", directive.GetId())
	// [/docs:create-directive]

	directiveID := directive.GetId()

	// [docs:list-directives]
	// List all directives in a bank
	directives, _, _ := client.DirectivesAPI.ListDirectives(ctx, bankID).Execute()

	for _, d := range directives.GetItems() {
		content := d.GetContent()
		if len(content) > 50 {
			content = content[:50]
		}
		fmt.Printf("- %s: %s...\n", d.GetName(), content)
	}
	// [/docs:list-directives]

	// [docs:update-directive]
	// Update a directive (e.g., disable without deleting)
	isActiveFalse := false
	updated, _, _ := client.DirectivesAPI.UpdateDirective(ctx, bankID, directiveID).
		UpdateDirectiveRequest(memoranexus.UpdateDirectiveRequest{
			IsActive: *memoranexus.NewNullableBool(&isActiveFalse),
		}).Execute()

	fmt.Printf("Directive active: %v\n", updated.GetIsActive())
	// [/docs:update-directive]

	// [docs:delete-directive]
	// Delete a directive
	client.DirectivesAPI.DeleteDirective(ctx, bankID, directiveID).Execute()
	// [/docs:delete-directive]

	// =============================================================================
	// Cleanup (not shown in docs)
	// =============================================================================
	req, _ := http.NewRequest("DELETE", fmt.Sprintf("%s/v1/default/banks/%s", apiURL, bankID), nil)
	http.DefaultClient.Do(req)

	fmt.Println("directives.go: All examples passed")
}
