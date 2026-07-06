# AgentMesh Dashboard

Administration and chat interface for AgentMesh, built with Next.js.

## Running the Dashboard in Development

1. First, make sure the AgentMesh server is running.
2. Install the dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```

The dashboard will be accessible at [http://localhost:3000](http://localhost:3000).

## Environment Variable

The dashboard expects to communicate with the AgentMesh server.
- `NEXT_PUBLIC_AGENTMESH_SERVER_URL`: URL of the AgentMesh API server. Defaults to `http://localhost:8000` if not specified.

## More Information

To learn more about the overall AgentMesh architecture and agent management, please refer to the [main README in the project root](../README.md).
