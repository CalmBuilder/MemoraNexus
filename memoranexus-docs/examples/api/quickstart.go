package main

import (
	"context"
	"crypto/rand"
	"fmt"
	"log"
	"os"
	"time"

	memoranexus "github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go"
)

func main() {
	// [docs:quickstart-full]
	apiURL := os.Getenv("MEMORANEXUS_API_URL")
	if apiURL == "" {
		apiURL = "http://localhost:8888"
	}

	var randomID [16]byte
	if _, err := rand.Read(randomID[:]); err != nil {
		log.Fatalf("Create example bank ID: %v", err)
	}
	bankID := fmt.Sprintf("go-sdk-example-%x", randomID)
	fmt.Println("Example bank:", bankID)
	cfg := memoranexus.NewConfiguration()
	cfg.Servers = memoranexus.ServerConfigurations{
		{URL: apiURL},
	}
	if key := os.Getenv("MEMORANEXUS_API_KEY"); key != "" {
		cfg.AddDefaultHeader("Authorization", "Bearer "+key)
	}
	client := memoranexus.NewAPIClient(cfg)
	ctx := context.Background()

	// Retain a memory
	retainReq := memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{Content: memoranexus.TextContent("Alice works at Google")},
		},
	}
	_, _, err := client.MemoryAPI.RetainMemories(ctx, bankID).RetainRequest(retainReq).Execute()
	if err != nil {
		log.Fatalf("Retain failed: %v", err)
	}

	// Recall memories
	recallReq := memoranexus.RecallRequest{
		Query: "What does Alice do?",
	}
	resp, _, err := client.MemoryAPI.RecallMemories(ctx, bankID).RecallRequest(recallReq).Execute()
	if err != nil {
		log.Fatalf("Recall failed: %v", err)
	}
	for _, r := range resp.Results {
		fmt.Println(r.Text)
	}

	// Reflect - generate response
	reflectReq := memoranexus.ReflectRequest{
		Query: "Tell me about Alice",
	}
	answer, _, err := client.MemoryAPI.Reflect(ctx, bankID).ReflectRequest(reflectReq).Execute()
	if err != nil {
		log.Fatalf("Reflect failed: %v", err)
	}
	fmt.Println(answer.GetText())
	// [/docs:quickstart-full]

	// [docs:nullable-fields]
	// Creating nullable values
	timestamp := time.Date(2024, 1, 15, 10, 0, 0, 0, time.UTC)
	retainReq2 := memoranexus.RetainRequest{
		Items: []memoranexus.MemoryItem{
			{
				Content:   memoranexus.TextContent("Alice got promoted"),
				Context:   *memoranexus.NewNullableString(memoranexus.PtrString("career update")),
				Timestamp: *memoranexus.NewNullableTimestamp(&memoranexus.Timestamp{TimeTime: memoranexus.PtrTime(timestamp)}),
				Tags:      []string{"career"},
			},
		},
	}
	retainResp, _, err := client.MemoryAPI.RetainMemories(ctx, bankID).RetainRequest(retainReq2).Execute()
	if err != nil {
		log.Fatalf("Retain failed: %v", err)
	}

	// Checking if a value is set
	if retainResp.HasOperationId() {
		fmt.Println("OperationId:", retainResp.GetOperationId())
	}
	// [/docs:nullable-fields]

	// [docs:error-handling]
	_, httpResp2, err := client.MemoryAPI.RecallMemories(ctx, bankID).
		RecallRequest(recallReq).
		Execute()

	if err != nil {
		log.Fatalf("Recall failed: %v", err)
	}
	defer httpResp2.Body.Close()
	// [/docs:error-handling]

	fmt.Println("quickstart.go: All examples passed")
}
