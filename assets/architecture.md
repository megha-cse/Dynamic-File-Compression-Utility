
# Dynamic File Compression Utility – Architecture

```mermaid
flowchart TD
    A[User Input / File or Folder] --> B[CLI Interface]

    B --> C[File Type Detection]
    C --> D[Compression Strategy Selection]

    D --> E{Select Codec}
    E -->|Text| F[Zstandard / Gzip]
    E -->|Binary| G[LZMA / BZ2]
    E -->|Already Compressed| H[Store]

    F --> I[Compression Engine]
    G --> I
    H --> I

    I --> J[Compressed Output]

    J --> K[SHA-256 Manifest]
    K --> L[Integrity Verification]

    B --> M[Dictionary Training]
    B --> N[Folder Archiving]

    N --> O[ TAR + Zstandard Archive]
```
