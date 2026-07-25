# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]
- Ongoing improvements and bug fixes.

## [1.1.0] - 2026-07-25
### Added
- **Document Management**: Added a "Manage Documents" tab in the Knowledge Base modal to view and manage ingested files.
- **Document Enable/Disable Toggle**: Users can include or exclude specific documents from the RAG context without permanently deleting them.
- **Document Deletion**: Implemented secure hard deletion from ChromaDB and local disk, protected by a 3-second visual confirmation UI.
- **File Downloads**: Users can now securely download their original uploaded files. For legacy plain-text inputs, the system dynamically re-assembles vector chunks into downloadable text files.
- **Rate-Limiting Security**: Added a 5-second cooldown timer to the download button, preventing API spamming and visually counting down in the UI.
- **Fluid UI Animations**: Enhanced the IngestModal with Framer Motion, adding sleek tab transitions and elegant notification toast banners for error handling and success states.
- **Backend Storage Architecture**: Configured `UPLOAD_DIR` in `.env` to permanently store and organize uploaded documents for future retrieval.

## [1.0.0] - 2026-07-24
### Added
- **File Upload Support**: Added support for native document uploads (PDF, DOCX, XLSX, CSV, TXT, MD, LOG) natively in the backend using PyMuPDF and pandas, along with a configurable size limit (`MAX_UPLOAD_SIZE_MB`).
- **Drag-and-Drop Ingestion**: Enhanced the frontend `IngestModal` with a dual-tab layout featuring a drag-and-drop file upload zone.
- **Frontend Redesign**: Completely overhauled the frontend to feature a chat-centric interface.
- **Source Explorer Modal**: Added an interactive modal to inspect raw document chunks retrieved during RAG, including visual progress bars for Freshness, Popularity, and Decay scores.
- **RAG Telemetry Dashboard**: Added a real-time metrics dashboard to visualize the time-decay algorithm's performance on the current context window.
- **Sleek Source Citations**: Replaced ugly raw bracketed citations with interactive UI pills that feature native browser tooltips.
- **Vite & Tailwind CSS Setup**: Upgraded the frontend tooling and styling architecture.
