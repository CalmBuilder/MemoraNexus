package main

import (
	"context"
	"fmt"
	"log"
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

	// =============================================================================
	// Doc Examples
	// =============================================================================

	// [docs:retain-basic]
	_, _, basicErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{Content: memoranexus.TextContent("Alice works at Google as a software engineer")},
			},
		}).Execute()
	if basicErr != nil {
		log.Fatalf("Retain request failed: %v", basicErr)
	}
	// [/docs:retain-basic]

	// [docs:retain-conversation]
	// Retain an entire conversation as a single document.
	conversation := "Alice (2024-03-15T09:00:00Z): Hi Bob! Did you end up going to the doctor last week?\n" +
		"Bob (2024-03-15T09:01:00Z): Yes, finally. Turns out I have a mild peanut allergy.\n" +
		"Alice (2024-03-15T09:02:00Z): Oh no! Are you okay?\n" +
		"Bob (2024-03-15T09:03:00Z): Yeah, nothing serious. Just need to carry an antihistamine.\n" +
		"Alice (2024-03-15T09:04:00Z): Good to know. We'll avoid peanuts at the team lunch."

	docID := "chat-2024-03-15-alice-bob"
	context_ := "team chat"
	ts := "2024-03-15T09:04:00Z"
	_, _, conversationErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{
					Content:    memoranexus.TextContent(conversation),
					Context:    *memoranexus.NewNullableString(&context_),
					DocumentId: *memoranexus.NewNullableString(&docID),
					Timestamp: *memoranexus.NewNullableTimestamp(&memoranexus.Timestamp{
						String: &ts,
					}),
				},
			},
		}).Execute()
	if conversationErr != nil {
		log.Fatalf("Retain request failed: %v", conversationErr)
	}
	// [/docs:retain-conversation]

	// [docs:retain-with-context]
	ctxLabel := "career update"
	ts2 := "2024-03-15T10:00:00Z"
	_, _, contextErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{
					Content: memoranexus.TextContent("Alice got promoted to senior engineer"),
					Context: *memoranexus.NewNullableString(&ctxLabel),
					Timestamp: *memoranexus.NewNullableTimestamp(&memoranexus.Timestamp{
						String: &ts2,
					}),
				},
			},
		}).Execute()
	if contextErr != nil {
		log.Fatalf("Retain request failed: %v", contextErr)
	}
	// [/docs:retain-with-context]

	// [docs:retain-batch]
	doc1 := "conversation_001_msg_1"
	doc2 := "conversation_001_msg_2"
	doc3 := "conversation_001_msg_3"
	ctx1 := "career"
	ctx2 := "relationship"
	_, _, batchErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{Content: memoranexus.TextContent("Alice works at Google"), Context: *memoranexus.NewNullableString(&ctx1), DocumentId: *memoranexus.NewNullableString(&doc1)},
				{Content: memoranexus.TextContent("Bob is a data scientist at Meta"), Context: *memoranexus.NewNullableString(&ctx1), DocumentId: *memoranexus.NewNullableString(&doc2)},
				{Content: memoranexus.TextContent("Alice and Bob are friends"), Context: *memoranexus.NewNullableString(&ctx2), DocumentId: *memoranexus.NewNullableString(&doc3)},
			},
		}).Execute()
	if batchErr != nil {
		log.Fatalf("Retain request failed: %v", batchErr)
	}
	// [/docs:retain-batch]

	// [docs:retain-async]
	// Start async ingestion (returns immediately)
	asyncTrue := true
	largeDoc1 := "large-doc-1"
	largeDoc2 := "large-doc-2"
	retainResp, _, asyncErr := client.MemoryAPI.RetainMemories(ctx, "my-bank").
		RetainRequest(memoranexus.RetainRequest{
			Items: []memoranexus.MemoryItem{
				{Content: memoranexus.TextContent("Large batch item 1"), DocumentId: *memoranexus.NewNullableString(&largeDoc1)},
				{Content: memoranexus.TextContent("Large batch item 2"), DocumentId: *memoranexus.NewNullableString(&largeDoc2)},
			},
			Async: &asyncTrue,
		}).Execute()

	if asyncErr != nil {
		log.Fatalf("Async retain request failed: %v", asyncErr)
	}
	if retainResp == nil {
		log.Fatal("Async retain returned no response")
	}
	// The request may still be processing; check its operation status.
	fmt.Println("Async:", retainResp.GetAsync())
	// [/docs:retain-async]

	// [docs:retain-files]
	// Open a file and upload it — MemoraNexus converts it to text and extracts memories.
	// Supports: PDF, DOCX, PPTX, XLSX, images (OCR), audio (transcription), and text formats.
	f, err := os.Open("../../memoranexus-docs/examples/api/sample.pdf")
	if err != nil {
		log.Fatalf("Failed to open file: %v", err)
	}
	defer f.Close()

	fileResp, _, uploadErr := client.FilesAPI.FileRetain(ctx, "my-bank").
		Files([]*os.File{f}).
		Request(`{"files_metadata": [{"context": "quarterly report"}]}`).
		Execute()
	if uploadErr != nil {
		log.Fatalf("File retain request failed: %v", uploadErr)
	}
	if fileResp == nil {
		log.Fatal("File retain returned no response")
	}
	fmt.Println("Operation IDs:", fileResp.GetOperationIds()) // Check conversion and subsequent retain operations.
	// [/docs:retain-files]

	// =============================================================================
	// Cleanup (manual; not shown in docs)
	// =============================================================================
	// Leave the test bank in place; inspect it and remove it manually only when appropriate.

	fmt.Println("retain.go: Requests finished; check responses and asynchronous operation status.")
}
