export const ingestDocument = async (content, source = 'unknown') => {
  const response = await fetch('/api/v1/ingest', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ content, source }),
  });
  if (!response.ok) {
    throw new Error('Failed to ingest document');
  }
  return response.json();
};

export const queryKnowledgeBase = async (question, k_final = 5) => {
  const response = await fetch('/api/v1/query', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question, k_final }),
  });
  if (!response.ok) {
    throw new Error('Failed to query knowledge base');
  }
  return response.json();
};
