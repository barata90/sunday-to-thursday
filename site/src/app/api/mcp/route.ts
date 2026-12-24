import { createMcpHandler } from 'mcp-handler';
import { call, type ToolName, tools } from '@/lib/tools';

// A read-only Model Context Protocol server. Claude, Copilot and other assistants can connect to /api/mcp without a login,
// because everything behind it is already published.
const handler = createMcpHandler(
  (server) => {
    for (const [name, tool] of Object.entries(tools)) {
      server.registerTool(
        name,
        { title: tool.title, description: tool.description, inputSchema: tool.input, annotations: { readOnlyHint: true, openWorldHint: false } },
        async (args: unknown) => {
          const result = call(name as ToolName, args);
          return result.ok
            ? { content: [{ type: 'text' as const, text: JSON.stringify(result.data) }], structuredContent: result.data as Record<string, unknown> }
            : { content: [{ type: 'text' as const, text: result.message }], isError: true };
        },
      );
    }
  },
  {
    serverInfo: { name: 'sunday-to-thursday', version: '1.0.0' },
    instructions:
      'The published numbers of a data analysis portfolio on real data: customers of a British wholesaler, an American email test, property sales and driving licences in Qatar. Quote numbers only from these tools, say what they mean, and run check_text on a draft before you show it. Prices are an analysis of public sales and no valuation or advice.',
  },
);

export { handler as DELETE, handler as GET, handler as POST };
