# Reference review: `Hariprasath1x/vinaval.AI`

Reviewed the linked repository's `backend/app/core/vector_store.py`, `backend/app/rag/chain.py`, `backend/app/core/config.py`, and `docker-compose.yml` as of this work. The reference is a broad study platform: FastAPI route/service/repository layers, a Chroma/Pinecone adapter, multilingual Hugging Face embeddings, Gemini/Groq model providers, Firebase-backed auth options, and separate deployment/start scripts. This seed project mirrors the relevant exam/subject/language collection contract, source metadata, RAG boundary, and user/admin workflows without copying the full platform's unrelated quiz/flashcard/learning-space feature set.

## Important design lessons applied here

- Use the reference's canonical lowercase collection names such as `neet_physics_en` and `neet_physics_ta`; never derive a different name in the seed and query paths.
- Keep the app's local deterministic retriever usable without remote services, but make semantic vector retrieval and grounded LLM synthesis explicit configurable integrations.
- Preserve chunk IDs, topics, language, and source content through seeding and API responses so answers can be inspected.
- Protect administrative seed writes; do not let public registration claim a configured admin email.
- Separate local development from deployment, keep secrets in environment configuration, and use health-checked internal service networking.

## Risk to verify when adopting the reference RAG behavior

The linked `backend/app/rag/chain.py` contains a `FALLBACK_SYSTEM_PROMPT` that tells the model to use general knowledge when the textbook knowledge base cannot answer. That is an intentional fallback mode in that repository, but it conflicts with the stricter requirement for this NCERT seed app that every answer be tied to retrieved content. This project therefore returns an explicit no-match response before calling any model; the optional grounded generation path only receives retrieved chunks.

The reference's `docker-compose.yml` is configured for local development (backend port published, source bind mount, and Uvicorn reload). It should not be copied as a production deployment as-is. This project instead uses a frontend reverse proxy, an internal API service, health checks, persistent app state, and a separate operations runbook.

## Scope boundary

This repo is still a companion seed/MVP, not a replacement for the complete linked Vinaval AI product. It has no Firebase, student document spaces, quizzes, flashcards, or full NCERT corpus. The current seed is representative and needs subject-expert/edition verification before broad student use.
