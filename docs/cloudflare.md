# Edge protection (plan until you apply and test it)
Needs a domain you own on Cloudflare's free plan. Route it to the API with a Cloudflare Tunnel.
1. Security > Bots: turn on Bot Fight Mode.
2. Rate limiting rule: path starts with `/api/`, a low per-IP threshold over 10 seconds, action Block.
3. Custom rule: block `/metrics`.
4. Test with scrape_test.py pointed at your domain and screenshot Security > Events.

**Can stop:** noisy bots, bursts, known bad patterns. **Cannot stop:** slow scraping, rotating IPs, a real browser agent with a valid account, or broken authorization. Bot Fight Mode may challenge legitimate API clients. Challenges do not replace server-side checks.
