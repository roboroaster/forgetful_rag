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
export const ingestFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('/api/v1/ingest/file', {
    method: 'POST',
    body: formData,
  });
  
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to ingest file');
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

export const getDocuments = async () => {
  const response = await fetch('/api/v1/documents');
  if (!response.ok) {
    throw new Error('Failed to fetch documents');
  }
  return response.json();
};

export const toggleDocument = async (docId, is_enabled) => {
  const response = await fetch(`/api/v1/documents/${docId}/toggle`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ is_enabled }),
  });
  if (!response.ok) {
    throw new Error('Failed to toggle document');
  }
  return response.json();
};

export const deleteDocument = async (docId) => {
  const response = await fetch(`/api/v1/documents/${docId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to delete document');
  }
  return response.json();
};

export const downloadDocument = async (docId, fileName) => {
  const response = await fetch(`/api/v1/documents/${docId}/download`, {
    method: 'GET',
  });
  
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to download document');
  }
  
  // Create a blob from the response and trigger download
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.style.display = 'none';
  a.href = url;
  // Use the filename provided, or fallback to something generic
  a.download = fileName || 'document';
  document.body.appendChild(a);
  a.click();
  
  // Cleanup
  window.URL.revokeObjectURL(url);
  document.body.removeChild(a);
};
