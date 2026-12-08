---
sidebar_position: 3
---

# Go Client

Official Go client for the MemoraNexus API, generated from the OpenAPI 3.1 spec using [OpenAPI Generator](https://github.com/OpenAPITools/openapi-generator).

import CodeSnippet from '@site/src/components/CodeSnippet';
import quickstartGo from '!!raw-loader!@site/examples/api/quickstart.go';

## Installation

```bash
go get github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go
```

Requires Go 1.23+.

## Quick Start

Configure an LLM before Retain or Reflect, and set `MEMORANEXUS_API_KEY` if your API requires authentication. The shared example uses a randomly named bank and prints its ID. It does not delete the bank; after verifying the ID, clean it up explicitly using an authenticated client. Use a disposable bank, since repeated writes to the same document ID can replace its contents.

<CodeSnippet code={quickstartGo} section="quickstart-full" language="go" />

## API Structure

The Go client provides access to all MemoraNexus API operations through structured namespaces:

- **`client.MemoryAPI`** - Retain, recall, reflect operations
- **`client.BanksAPI`** - Bank management
- **`client.DirectivesAPI`** - Directive management
- **`client.MentalModelsAPI`** - Mental model management
- **`client.DocumentsAPI`** - Document operations
- **`client.EntitiesAPI`** - Entity operations
- **`client.OperationsAPI`** - Async operation monitoring

## Working with Nullable Fields

The Go client uses `NullableString`, `NullableTime`, and similar types for optional fields:

<CodeSnippet code={quickstartGo} section="nullable-fields" language="go" />

## Error Handling

<CodeSnippet code={quickstartGo} section="error-handling" language="go" />

## More Examples

For detailed examples of all operations, see:
- [Python SDK documentation](./python.mdx) - API concepts are the same
- [Node.js SDK documentation](./nodejs.mdx) - API concepts are the same
- [OpenAPI specification](/openapi.json) - Complete API reference
