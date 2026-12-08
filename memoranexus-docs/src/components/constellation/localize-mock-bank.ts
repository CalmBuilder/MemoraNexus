import type {GraphData} from './graph-data';

/** Localize display text only; the source bank, IDs, other metadata and links remain intact. */
export function localizeMockBank(bank: GraphData, translations: Record<string, string>): GraphData {
  return {
    ...bank,
    nodes: bank.nodes.map((node) => {
      const originalText = node.metadata?.text;
      const translated = typeof originalText === 'string' ? translations[originalText] : undefined;
      if (!translated) return node;
      return {
        ...node,
        label: translated.length > 30 ? `${translated.slice(0, 30)}...` : translated,
        metadata: {...node.metadata, text: translated},
      };
    }),
  };
}
