# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- **File Upload Support**: Added support for native document uploads (PDF, DOCX, XLSX, CSV, TXT, MD, LOG) natively in the backend using PyMuPDF and pandas, along with a configurable size limit (`MAX_UPLOAD_SIZE_MB`).
- **Drag-and-Drop Ingestion**: Enhanced the frontend `IngestModal` with a dual-tab layout featuring a drag-and-drop file upload zone.
- **Frontend Redesign**: Completely overhauled the frontend to feature a chat-centric interface.
- **Source Explorer Modal**: Added an interactive modal to inspect raw document chunks retrieved during RAG, including visual progress bars for Freshness, Popularity, and Decay scores.
- **RAG Telemetry Dashboard**: Added a real-time metrics dashboard to visualize the time-decay algorithm's performance on the current context window.
- **Sleek Source Citations**: Replaced ugly raw bracketed citations with interactive UI pills that feature native browser tooltips.
- **Vite & Tailwind CSS Setup**: Upgraded the frontend tooling and styling architecture.
