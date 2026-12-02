# Operations verification

12 JavaScript assertions executed against the pure journey and reporting functions during creation: eligible journey, waiting, no qualifying visit, saved-study exit, unsubscribe, no consent, bounce, no return, A/B assignment, empty denominator, aggregate totals and sample consistency. All passed. Re-run repository test file with `node --test brume/hours/email/operations/model.test.mjs`.

The new browser UI, CSV download and responsive layout have not been browser-tested. Existing email rendering proofs remain separate; no ESP or inbox checks were performed. No actual messages or customer records are present.
