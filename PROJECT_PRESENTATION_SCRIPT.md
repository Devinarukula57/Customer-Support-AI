# SupportAI Project Presentation Script

## 60-second introduction

Hello, this is SupportAI, a Customer Support AI Employee built for a fictional SaaS company called CloudDesk.

The business problem is that support teams receive many repetitive questions about billing, technical issues, and account access. SupportAI helps answer those questions quickly, but it is designed not to guess. When the system is uncertain or the question is outside the support knowledge base, it escalates the request instead of generating a potentially misleading answer.

The project includes a React frontend, a FastAPI backend, a retrieval-augmented generation pipeline, an LLM provider abstraction, confidence-based escalation, and SQLite conversation storage.

## What I built

I built a complete working MVP with these capabilities:

1. A responsive customer-support chat interface.
2. Ticket classification into billing, technical, account access, and out of scope.
3. A CloudDesk knowledge base stored as Markdown files.
4. LangChain document loading and chunking.
5. FAISS vector retrieval with Sentence Transformers configuration.
6. An LLM service abstraction that can use OpenAI without hardcoding credentials.
7. A deterministic local fallback so the application can run without an API key.
8. A confidence threshold controlled by an environment variable.
9. SQLite storage for every conversation and escalation.
10. Statistics and recent-conversation API endpoints.
11. Automated tests for the required assessment scenarios.

## Architecture explanation

The customer starts in the React chat interface. The frontend sends the question to the FastAPI `POST /api/chat` endpoint.

The backend classifies the question. It then searches the CloudDesk knowledge base through the RAG service. The RAG service loads Markdown documents, splits them into chunks, creates embeddings, and stores them in a reusable FAISS index.

The retrieved context is passed to the LLM service. The LLM is instructed to answer only from the supplied knowledge base. The provider can be changed through configuration, so the rest of the application does not depend directly on one LLM vendor.

Finally, the system checks the category, confidence, and retrieved context. If all conditions are acceptable, it returns a grounded answer. If the confidence is too low or no relevant context exists, it returns no answer and creates an escalated ticket with a clear reason.

Every result is saved to SQLite. The frontend can then display conversation totals, resolved tickets, escalated tickets, category, confidence, status, and the knowledge source.

## Live demonstration script

### Step 1: Show the application

This is the SupportAI dashboard. The header identifies the product and shows that the support service is online. The main area is the customer conversation, and the right panel shows support statistics.

The suggested questions make the application easy to demonstrate and represent common CloudDesk support requests.

### Step 2: Demonstrate account access

I will ask: `I forgot my password. How do I reset it?`

The system classifies this as `account_access`. It retrieves the account-access documentation and returns a grounded answer explaining the password reset process. The response includes the confidence percentage, resolved status, and the source file `account_access.md`.

The important point is that the answer comes from the support knowledge base. The system is not claiming that it reset the password or performed an account action.

### Step 3: Demonstrate billing

Next I will ask: `Why was I charged twice this month?`

This is classified as a billing question. The system retrieves the duplicate-charge guidance from `billing.md`. It explains what information the customer should provide to support and avoids promising that a refund or correction has already happened.

### Step 4: Demonstrate technical support

Now I will ask: `The application is showing a blank screen.`

The system classifies this as technical. It retrieves the troubleshooting guidance from `technical.md` and suggests refreshing the page, clearing the cache, checking extensions, and trying a supported browser.

### Step 5: Demonstrate escalation

Finally I will ask: `Can you negotiate my enterprise contract price?`

This request is outside the documented Tier-1 support scope. The system classifies it as `out_of_scope`, gives it low confidence, does not invent an answer, and marks it as escalated.

The interface displays `Human support required` and explains that the knowledge base does not contain enough information to answer reliably.

I can also demonstrate this with: `Tell me about quantum computing.` The result is again out of scope and escalated.

### Step 6: Explain persistence

After the requests are sent, the statistics panel updates from the backend. The conversation and ticket information are stored in SQLite, including the original message, category, confidence, answer, status, source, escalation reason, and timestamp.

The backend also exposes `/api/conversations` so recent tickets can be inspected and `/api/stats` so the dashboard can show totals.

## API explanation

The main endpoint is `POST /api/chat`. It accepts a customer message and returns the answer, category, confidence, status, source, escalation flag, and escalation reason.

`GET /api/health` confirms that the service is running.

`GET /api/stats` returns total, resolved, escalated, and category counts.

`GET /api/conversations` returns stored conversation records, newest first.

## Why the design is safe

The most important safety behavior is that the system does not treat every question as answerable. Resolution requires both sufficient confidence and relevant knowledge-base context.

For an uncertain request, the answer is set to null and the ticket is escalated. This is safer than producing a confident-sounding answer that is not supported by CloudDesk documentation.

The system also avoids storing API keys in the database and reads secrets from environment variables. The `.env` file is excluded from Git, and `.env.example` documents the required configuration.

## Testing explanation

The automated test suite covers:

- Health endpoint behavior.
- Password reset classification and resolution.
- Duplicate billing classification and resolution.
- Blank-screen technical classification and resolution.
- Enterprise contract escalation.
- Quantum-computing escalation.
- Conversation persistence.
- Statistics calculation.
- Invalid empty input.

The frontend was also checked with linting and a production build.

## Limitations to mention honestly

This is an assessment MVP using synthetic CloudDesk support data. It does not send emails, assign a ticket to a named human agent, access real customer accounts, or process real payments.

The application can run in local mode without an API key. When OpenAI configuration is supplied, the provider abstraction can use OpenAI for structured classification and grounded answer generation. The RAG service also includes a local fallback for environments where the embedding model cannot be downloaded.

For a production deployment, I would add authentication, tenant isolation, a production database such as PostgreSQL, agent assignment, observability, rate limiting, evaluation metrics, and a real notification workflow.

## Closing statement

SupportAI demonstrates a practical customer-support AI workflow: classify the request, retrieve trusted context, generate a grounded response, measure confidence, escalate when necessary, and store the result for support operations.

The central design principle is simple: when the system does not know, it should say so and route the request for human review rather than hallucinate.
