# Social Media Video Downloader

## Overview

This is a Flask-based web application that enables users to download videos from multiple social media platforms (YouTube, TikTok, Instagram, Facebook, Twitter/X, etc.). The application uses yt-dlp as the core download engine and provides a user-friendly interface for selecting video quality and format options. Users can download single or multiple videos simultaneously, with real-time progress tracking.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Technology Stack**: Vanilla JavaScript with Bootstrap 5 for UI components

The frontend implements a single-page application pattern with:
- Real-time progress tracking for multiple simultaneous downloads
- Dynamic UI updates without page refreshes
- Client-side validation for URL inputs
- Responsive design for mobile and desktop devices

**Design Decision**: Chose vanilla JavaScript over a frontend framework to minimize complexity and dependencies. Bootstrap provides sufficient UI components for this use case without the overhead of React or Vue.

### Backend Architecture

**Framework**: Flask (Python web framework)

**Core Components**:
1. **Download Manager**: Threading-based approach for handling multiple concurrent downloads
2. **Status Tracking**: In-memory dictionary (`download_status`) for tracking download progress
3. **Format Selection Engine**: Maps user-selected quality options to yt-dlp format strings

**Design Patterns**:
- Route handlers follow RESTful conventions
- Progress updates use callback hooks from yt-dlp
- Thread-based concurrency for non-blocking downloads

**Rationale**: Flask was chosen for its simplicity and lightweight nature. The application doesn't require the complexity of Django, and Flask's minimalism makes it ideal for this focused use case.

**Trade-offs**:
- In-memory status tracking means download progress is lost on server restart
- Threading (rather than async/await) was chosen for compatibility with yt-dlp's synchronous API
- No persistent storage for download history

### Data Storage

**File Storage**: Local filesystem using Python's `pathlib` module
- Downloads stored in a `downloads/` directory
- Files named using UUID4 for uniqueness
- No database required for this implementation

**Session Management**: Flask's built-in session handling with a secret key

**Design Decision**: Opted for simple filesystem storage rather than cloud storage or database. This keeps the architecture simple and deployment straightforward. Each download is assigned a unique UUID to prevent filename conflicts.

**Limitations**: 
- Files persist on disk and require manual cleanup
- No automatic file expiration mechanism
- Storage capacity limited to server disk space

### Authentication and Authorization

**Current State**: No authentication implemented

**Rationale**: This is a utility application designed for personal or internal use. Adding authentication would increase complexity without providing immediate value for the primary use case.

**Future Consideration**: If deployed publicly, would need to add:
- Rate limiting to prevent abuse
- User accounts for download history
- API keys or token-based authentication

## External Dependencies

### Third-Party Libraries

**yt-dlp**: Core video download engine
- Handles extraction from 1000+ websites
- Provides format selection and quality options
- Includes FFmpeg integration for audio/video processing
- Updates regularly to maintain compatibility with platform changes

**Flask**: Web framework
- Routing and request handling
- Template rendering with Jinja2
- Built-in development server

**Bootstrap 5**: Frontend CSS framework
- Responsive grid system
- Pre-built UI components
- Consistent cross-browser styling

### System Dependencies

**FFmpeg**: Required for audio extraction and format conversion
- Used by yt-dlp's post-processors
- Handles MP3 conversion when audio-only format is selected
- Enables video format conversion (MP4, WebM)

**Rationale**: FFmpeg is the industry standard for multimedia processing and provides reliable format conversion across platforms.

### API Integrations

**No direct API calls**: The application relies on yt-dlp to handle platform-specific extraction logic. yt-dlp internally manages:
- Platform API interactions
- HTML parsing and scraping
- Cookie handling
- Rate limiting and request throttling

**Design Decision**: Using yt-dlp as an abstraction layer avoids the need to implement and maintain platform-specific downloaders. This significantly reduces maintenance burden as platforms update their APIs or interfaces.

### Deployment Considerations

**Environment Variables**:
- `SESSION_SECRET`: Flask session encryption key (defaults to 'dev-secret-key' for development)

**File System Requirements**:
- Writable `downloads/` directory
- Sufficient disk space for temporary video files
- FFmpeg installed and accessible in system PATH

**Scalability Limitations**:
- In-memory status tracking doesn't scale across multiple server instances
- Filesystem storage requires shared storage in distributed deployments
- Threading model limits concurrent downloads to available CPU threads