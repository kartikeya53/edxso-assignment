# Security test methodology
Scope: own local stack, synthetic users only. No destructive tests.
|Test|How|Expected|Actual|
|---|---|---|---|
|Object access|Bob reads Alice's job|404| |
|Authentication|wrong or no key|401| |
|Rate limit|scrape_test.py|429 after limit| |
|Bad-key flood|scrape_test.py|likely all 401 (gap)| |
|Frontend exposure|view source, network tab|no secrets| |
|Secrets / dependencies / image|CI|pass or triaged| |
