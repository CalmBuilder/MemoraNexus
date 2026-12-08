package main

import (
	"context"
	"fmt"
	"net/http"
	"os"

	memoranexus "github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go"
)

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

	// [docs:main-retain]
	// Store a fact or conversation into a memory bank
	client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{Content: memoranexus.TextContent("Alice joined Google in March 2024 as a Senior ML Engineer")},
			},
		}).Execute()
	// [/docs:main-retain]

	// [docs:main-recall]
	// Search for memories using a natural language query
	resp, _, _ := client.MemoryAPI.RecallMemories(ctx, "my-bank").
		RecallRequest(memoranexus.RecallRequest{
			Query: "What does Alice do at Google?",
		}).Execute()

	for _, r := range resp.Results {
		fmt.Println(r.Text)
	}
	// [/docs:main-recall]

	// [docs:main-reflect]
	// Generate a reasoned response using memories and bank disposition
	answer, _, _ := client.MemoryAPI.Reflect(ctx, "my-bank").
		ReflectRequest(memoranexus.ReflectRequest{
			Query: "Should we adopt TypeScript for our backend?",
		}).Execute()

	fmt.Println(answer.GetText())
	// [/docs:main-reflect]

	// Cleanup (not shown in docs)
	req, _ := http.NewRequest("DELETE", fmt.Sprintf("%s/v1/default/banks/my-bank", apiURL), nil)
	http.DefaultClient.Do(req)

	fmt.Println("main-methods.go: All examples passed")
}
