# Delta AI — Product Vision

## Product identity

Delta AI is an independent, modular AI system whose first product focuses on cybersecurity knowledge, defensive security analysis, and safe local computer assistance.

The project is intended to be understandable and maintainable by its owner. Core functionality must not depend on a paid AI API, hosted vector database, or externally hosted model. The system should run locally first and grow through replaceable modules.

## Supported devices

The first user interface is a responsive Progressive Web App (PWA):
- Mobile phones and tablets through modern mobile browsers.
- Laptops and desktop computers through modern desktop browsers.
- Installable where the browser and operating system support PWA installation.

The PWA is the shared interface, not the execution environment. A local backend owns data and business logic. Later, native Android and desktop shells may reuse the same API.

## First release goals

1. A reliable application shell with Arabic and English UI support.
2. A local backend that starts without cloud credentials.
3. Local SQLite persistence and full-text knowledge search.
4. A cybersecurity knowledge workspace with transparent source references.
5. A chat workflow that clearly distinguishes retrieved knowledge, deterministic help, and future model-generated answers.
6. Safe diagnostics and an extensible tool interface.
7. A documented, testable foundation for the Delta Terminal Bridge.

## Non-goals for the first release

- Do not claim that a trained language model already exists.
- Do not download or bundle third-party pretrained model weights.
- Do not require Groq, Qdrant Cloud, PostgreSQL hosting, or a paid API.
- Do not allow unrestricted shell execution from chat.
- Do not expose a local device bridge to the public internet.
- Do not automatically scrape arbitrary websites or execute instructions found in retrieved content.

## Product principles

- Local-first: private data and application state remain on the user's device by default.
- Offline-capable core: essential UI, database, knowledge lookup, and diagnostics work without internet after installation.
- Modular boundaries: UI, API, domain services, storage, language engine, and device integrations are separate.
- Explicit capability claims: retrieval, rules, and model inference are labelled honestly.
- Security by default: least privilege, bounded operations, explicit consent for changes, and auditable activity.
- Portable: avoid assumptions about one CPU architecture, operating system, browser, or hosting provider.
- Data ownership: export and backup formats must be documented; migrations must preserve existing user data.

## Release definition

A release is not considered complete merely because it starts. It needs automated tests, documented setup, a clear limitations section, and a reproducible smoke-test procedure on at least one desktop browser and one mobile browser.
