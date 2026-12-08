# Privacy Policy

The MemoraNexus Dify plugin sends data to the MemoraNexus API instance configured by the workflow author. No managed MemoraNexus cloud is currently configured.

## Data sent

- **Retain**: the content you pass to the tool, plus any tags, are sent to MemoraNexus to be stored as memories. MemoraNexus extracts facts from the content using an LLM.
- **Recall** / **Reflect**: the query string is sent to MemoraNexus; relevant memories from the configured bank are returned.

## What is stored

- All retained content, extracted facts, and metadata are stored in the MemoraNexus instance you configure.
- The plugin itself does not retain any data — it is a thin adapter to MemoraNexus's API.

## Where data goes

- **MemoraNexus server**: data is processed and stored on the configured server.
- **Model and other providers**: configured external LLM, embedding, and reranking services may receive data as part of processing. Review their terms and your server configuration.

## Credentials

The API key you configure is stored as a Dify secret credential and is sent to MemoraNexus on each tool invocation in the `Authorization: Bearer` header.
