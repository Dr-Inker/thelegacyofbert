# Bert Sticker Album — Design Spec

## Goal

A web-based sticker album experience for the Bert NFT collection (3,333 NFTs on Solana). Users buy packs with $BERT tokens, receive compressed NFT stickers, and fill curated themed album pages. Completing pages mints trophy cNFTs. Accessed through Phantom/Solflare wallet browsers.

## Architecture

Hybrid backend + on-chain minting. A Python/FastAPI backend handles pack logic, rarity rolls, and album tracking. Stickers are minted as cNFTs via Helius Mint API to the user's wallet. Pack payments are $BERT SPL token transfers verified on-chain.

```
Frontend (Next.js)              Backend (FastAPI)           Solana
─────────────────               ────────────────            ──────
Wallet connect ──────────────── Auth (wallet sig)
Buy pack ── $BERT transfer ──── Verify txn ─────────────── On-chain
                                Roll stickers (rarity)
Pack reveal animation ◄──────── Return sticker list
                                Mint cNFTs ─────────────── Helius/Bubblegum
Album pages ◄────────────────── Album state
Page complete ◄──────────────── Mint trophy cNFT ───────── Helius/Bubblegum
```

### Why Hybrid (Not Fully On-chain)

- Simpler to build and iterate — no Rust/Anchor Solana programs
- Full control over rarity curves, drop rates, pity mechanics
- cNFTs are still real on-chain assets (tradeable, verifiable)
- Fits existing Python stack and Helius API access
- Acceptable trust tradeoff for a community project

## Collection Data

All 3,333 NFT metadata already fetched via Helius DAS API and stored in `nft_refs/full_collection.json`. NFTs fall into two categories: 3,300 standard NFTs with 8 trait categories + a Unique trait, and 33 special "1 of 1" NFTs with unique hand-drawn art and a single `"1 of 1"` attribute (e.g. "La Catrina", "Pika", "Paddington Bert", "Xeno Bert").

### Rarity Tiers

Each of the 3,333 NFTs belongs to exactly one tier. Tier is assigned by priority: 1-of-1 check first, then Unique trait, then Base trait.

| Tier | Source | Count | % of Collection |
|------|--------|-------|-----------------|
| Mythic | 1-of-1 art pieces (no Base trait) | 33 | 0.99% |
| Legendary | Male + Unique trait (Lazer Eyes: 15, Beams: 4) | 19 | 0.57% |
| Rare | Robot (42) + Skeleton (41) + Zombie (38) | 121 | 3.63% |
| Uncommon | Female (85) + Gold (85) | 170 | 5.10% |
| Common | Male without Unique trait | 2,990 | 89.71% |
| **Total** | | **3,333** | **100%** |

Note: The 19 Legendary NFTs have Base=Male but are promoted to Legendary by their Unique trait. The remaining 2,990 Males (3,009 - 19) are Common.

## Pack Mechanics

### Pack Contents

- **12 stickers per pack**
- Price: configurable in $BERT tokens (`PACK_PRICE_BERT`)
- Payment: SPL token transfer to a treasury wallet

### Drop Rates Per Slot

| Tier | Drop Rate | Expected Per Pack |
|------|-----------|-------------------|
| Mythic | 0.1% | ~0.012 (1 in ~83 packs) |
| Legendary | 0.4% | ~0.048 (1 in ~21 packs) |
| Rare | 4.5% | ~0.54 |
| Uncommon | 15% | ~1.8 |
| Common | 80% | ~9.6 |

### Roll Algorithm

1. For each of 12 slots, roll a random float [0, 1) to determine rarity tier
2. Within the selected tier, pick a uniformly random sticker from all stickers in that tier
3. Duplicates are possible — a user can pull the same sticker multiple times
4. All 12 rolls are independent

### Pity Mechanic

If a user opens N consecutive packs without pulling a Rare or higher (Rare/Legendary/Mythic) sticker, the next pack guarantees at least one Rare slot. Configurable via `PITY_THRESHOLD` (suggested: 5 packs).

### Duplicate Handling

- Users accumulate duplicates (quantity tracked per sticker)
- **Burn:** trade in X duplicate stickers for a free pack (suggested: 10 dupes = 1 pack)
- **Trade:** deferred to Phase 2 (peer-to-peer swaps)

## Album Structure

### Album Views

1. **Themed Pages** — curated pages with progress bars, swipeable. Primary engagement surface.
2. **Full Grid** — all 3,333 stickers in a scrollable/filterable grid. Collected show full art, uncollected are silhouettes.

### Curated Themed Pages

A sticker can appear on multiple pages. Pulling one sticker can progress multiple pages simultaneously.

**Base Type Pages (6):**

| Page | Stickers | Description |
|------|----------|-------------|
| The Berts | ~3,009 | The core Male collection |
| Bert Ladies | 85 | Female base |
| Golden Berts | 85 | Gold base |
| Mech Berts | 42 | Robot base |
| Bone Zone | 41 | Skeleton base |
| Undead Berts | 38 | Zombie base |

**Themed Pages (~10-15, curated from trait combinations):**

| Page | Trait Criteria (category: value) |
|------|----------------------------------|
| Warriors | clothing: Samurai/Ninja/Killbill/Ryu, headwear: Samurai Helmet/Knight Crown, hands: Sword |
| Space Cadets | clothing: Spaceman, headwear: Goggles/Antenna/Helmet/Mecha |
| Street Style | headwear: Backwards Cap/Biker Helmet/Sports, clothing: Biker/Graff/Bomber |
| Party Animals | headwear: Jester/Sombrero, mouth: Bubblegum/Sausage, clothing: Bee Jumper |
| The Law | clothing: Police, headwear: Police Hat, eyes: Eye Mask, mouth: Cigar |
| Dark Side | clothing: Vamp/Mummy, headwear: Devil/Mummy Wrap, eyes: Evil Eyes/Red Eyes/Dead Eyes |
| Royalty | clothing: King, headwear: Crown/Knight Crown, base: Gold |
| Pet Lovers | pet: Birdie/Dragon/Bee/Bert (any sticker with pet != None) |
| Sharp Dressed | clothing: Black Suit/Collar/Shirt Red/Shirt Yellow, headwear: Bow/Jewel/Top Hat |
| The Kitchen | mouth: Cheese/Sausage, hands: Burger/Chocolate/Can |

Trait matching is cross-category: a sticker matches a page if ANY of its traits match any of that page's criteria. The exact sticker-to-page mapping is computed from `full_collection.json` at build time and stored in `page_stickers`.

**Legendary Page (1):**
- All 19 Lazer Eyes + Beams stickers

**Mythic Page (1):**
- All 33 one-of-one art pieces — the ultimate chase page (La Catrina, Pika, Paddington Bert, etc.)

Exact page assignments will be computed from the full collection metadata at build time. The mapping is stored in the `page_stickers` table.

### Page Completion Rewards

- Completing a themed page mints a "Page Complete" trophy cNFT to the user's wallet
- Trophy art is unique per page (e.g. Mech Berts trophy shows a Robot Bert)
- Completing ALL pages mints an "Album Complete" ultimate trophy (1/1 per user)

## Authentication

Wallet-based authentication using Sign-In With Solana (SIWS) pattern:

1. Frontend requests a nonce from the backend (`GET /auth/nonce?wallet=<address>`)
2. Backend generates a random nonce, stores it with a short TTL (5 min)
3. Frontend asks the wallet to sign a message: `"Sign in to Bert Sticker Album\nNonce: <nonce>"`
4. Frontend sends the signature + wallet address to backend (`POST /auth/verify`)
5. Backend verifies the signature against the wallet's public key and the stored nonce
6. Backend issues a JWT (24h expiry) — all subsequent API calls include this as a Bearer token
7. JWT contains only the wallet address — no sensitive data

No passwords, no accounts. The wallet IS the identity.

## Failure Handling & Reconciliation

The payment-to-mint pipeline is the highest-risk flow. Failures are handled with an idempotent state machine:

### Pack Purchase States

```
PAYMENT_PENDING → PAYMENT_VERIFIED → STICKERS_ROLLED → MINTING → MINTED → COMPLETE
                                                         ↓
                                                    MINT_PARTIAL (some failed)
                                                         ↓
                                                    RETRY_QUEUE
```

**Each pack_purchase row tracks its state.** A background reconciliation worker retries failed states:

- **Payment verified but stickers not rolled:** Re-roll (deterministic from txn signature as seed? No — use stored rolls). Actually: rolls are stored in `stickers_rolled` column immediately after rolling, before minting begins.
- **Minting partially failed:** The `cnft_mint_addresses` array in `user_stickers` tracks which mints succeeded. The retry worker picks up packs in `MINT_PARTIAL` state and retries only the failed mints.
- **Helius API down:** Packs queue in `MINTING` state. User sees "Pack opened! Your stickers are being minted to your wallet..." — they can view their stickers in the album immediately (DB state is authoritative). cNFTs arrive in wallet once minting completes.

**Key principle:** The database is the source of truth for album state, not the blockchain. cNFTs are a receipt/proof layer. Users can browse their album even if minting is delayed.

### Replay Protection

- `bert_txn_signature` has a UNIQUE constraint — resubmitting the same transaction signature returns the existing pack result, not a new one (idempotent).
- Backend verifies the transaction is: (a) confirmed on-chain, (b) transfers the correct $BERT amount, (c) to the treasury wallet, (d) from the authenticated user's wallet.

## Merkle Tree Configuration

cNFTs are stored in a Bubblegum Merkle tree on Solana.

**Capacity estimation:**
- 3,333 unique stickers × average ~50 copies each (across all users over time) = ~166,650 cNFTs
- Plus trophy NFTs (~22 page trophies × number of completers)
- Conservative estimate: 500,000 total cNFTs needed

**Tree config:**
- `maxDepth`: 20 (supports 2^20 = 1,048,576 leaves)
- `maxBufferSize`: 64 (concurrent writes)
- `canopyDepth`: 14 (reduces proof size for transfers, cost ~2 SOL)
- Creation cost: ~5-6 SOL one-time

If the tree fills, a second tree can be created. The backend tracks which tree to mint to.

## Helius Rate Limits & Minting Queue

**Helius standard plan:** ~50 RPS. Each pack = 12 mints.

**Approach:** Backend uses an async minting queue (Redis or in-process asyncio queue):
1. Pack is opened → 12 mint jobs queued
2. Queue processes mints at a controlled rate (e.g. 30/sec, leaving headroom)
3. If multiple packs are opened simultaneously, jobs queue up and process in order
4. User sees stickers immediately (from DB), cNFTs arrive in wallet within seconds to minutes

This keeps Helius within rate limits even under burst load.

## Dupe Burn: MVP Descope Candidate

On-chain cNFT burning requires the asset's proof path from the Merkle tree, which adds complexity. **MVP approach:** burn is tracked in the database only (quantity decremented, cNFT transferred to a burn wallet address). If Helius's API doesn't support direct cNFT burns, the simpler transfer-to-burn-address approach works and is indistinguishable to the user. If this still proves complex, dupe burning can be deferred to Phase 2 without breaking the core pack-opening loop.

## Tech Stack

### Backend
- **Python + FastAPI** — API server
- **PostgreSQL** — album state, user data, pack history
- **Helius API** — cNFT minting (`mintCompressedNft`), transaction verification
- **solana-py / solders** — SPL token transfer verification
- Hosted on the existing VPS alongside BertBot

### Frontend
- **Next.js (React)** — web app
- **@solana/wallet-adapter** — Phantom/Solflare connection
- **Tailwind CSS** — styling
- Served as static build or from the VPS

### On-chain
- **Bubblegum Merkle tree** — one tree for all sticker cNFTs + trophies
- **Helius Mint API** — no custom Solana program required
- **$BERT SPL token** — pack payments
- Cost per sticker mint: ~$0.0005

## Data Model

### users
| Column | Type | Notes |
|--------|------|-------|
| wallet_address | TEXT PK | Solana public key |
| created_at | TIMESTAMP | |
| packs_opened | INT | Running count |
| completion_pct | FLOAT | Cached X/3333 |

### stickers
Pre-populated from `full_collection.json` (3,333 rows).

| Column | Type | Notes |
|--------|------|-------|
| id | INT PK | NFT number (1-3333) |
| name | TEXT | "Bert #1433" |
| image_url | TEXT | IPFS URL |
| base | TEXT | Male/Female/Robot/etc |
| rarity_tier | TEXT | Common/Uncommon/Rare/Legendary/Mythic |
| traits | JSONB | All 8 trait categories |

### user_stickers
| Column | Type | Notes |
|--------|------|-------|
| user_wallet | TEXT FK | |
| sticker_id | INT FK | |
| quantity | INT | >= 1, tracks dupes |
| acquired_at | TIMESTAMP | First acquisition |
| cnft_mint_addresses | TEXT[] | Array of mint addresses per copy |
| PK | | (user_wallet, sticker_id) |

### album_pages
Pre-populated with curated themes (~22 rows).

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| name | TEXT | "Mech Berts" |
| theme | TEXT | Category grouping key |
| reward_metadata | JSONB | Trophy NFT metadata template |

### page_stickers
Pre-populated mapping of which stickers belong to which pages.

| Column | Type | Notes |
|--------|------|-------|
| page_id | INT FK | |
| sticker_id | INT FK | |
| PK | | (page_id, sticker_id) |

### pack_purchases
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| user_wallet | TEXT FK | |
| bert_txn_signature | TEXT | On-chain proof, UNIQUE constraint |
| state | TEXT | PAYMENT_PENDING/PAYMENT_VERIFIED/STICKERS_ROLLED/MINTING/MINT_PARTIAL/MINTED/COMPLETE |
| stickers_rolled | INT[] | Array of sticker IDs (populated after roll) |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | Last state transition |

## User Flows

### 1. First Visit
1. User opens app URL in Phantom/Solflare browser
2. Taps "Connect Wallet"
3. Backend creates user record from wallet address
4. Empty album shown — silhouetted sticker slots, 0% complete
5. Prompted to buy first pack

### 2. Buy & Open Pack
1. User taps "Buy Pack"
2. Frontend builds $BERT SPL token transfer to treasury wallet
3. User approves transaction in wallet
4. Frontend sends transaction signature to backend
5. Backend verifies transaction on-chain (confirms $BERT received)
6. Rarity engine rolls 12 stickers
7. Backend stores pack purchase + sticker assignments
8. Backend mints cNFTs to user's wallet via Helius (async, non-blocking)
9. Frontend shows pack opening animation (stickers revealed one by one)
10. New stickers highlighted green, duplicates marked

### 3. Browse Album
- **Pages view:** swipe between themed pages, progress bars show X/Y
- **Page detail:** tap a page to see stickers — collected = full art, uncollected = dark silhouette
- **Grid view:** full 3,333 collection, filter by rarity/base/trait
- **Sticker detail:** tap any sticker to see full art, traits, which pages it contributes to

### 4. Burn Duplicates
1. User goes to "My Dupes" section
2. Selects dupes to burn (minimum 10)
3. Confirms burn — backend removes sticker quantity, credits a free pack
4. cNFTs burned on-chain (Helius burn API or transfer to burn address)
5. Free pack auto-opens

### 5. Page Completion
1. When a user collects the final sticker for a page
2. Celebration animation plays
3. Backend mints page trophy cNFT to user's wallet
4. Trophy appears in profile "Trophies" section

### 6. Profile
- Wallet address (truncated)
- Overall completion: X/3,333 (Y%)
- Pages completed: X/~22
- Packs opened: N
- Rarest sticker owned
- Trophy showcase (page completion NFTs)

## Scope

### MVP (Phase 1)
- Wallet connect + user registration
- Pack purchase with $BERT token (verify on-chain)
- Rarity engine + 12-sticker pack opening
- cNFT minting via Helius
- Album view — themed pages + full grid
- Page completion tracking + trophy cNFT minting
- Duplicate tracking + burn 10 dupes for 1 free pack
- Profile with stats
- Pre-populated sticker DB from full_collection.json
- Curated page assignments

### Phase 2 (deferred)
- Peer-to-peer sticker trading (list dupes, browse, propose swaps)
- Leaderboards (most complete, fastest page, rarest collection)
- Social sharing (album/page screenshots)
- Pack gifting (buy a pack for another wallet)

### Phase 3 (deferred)
- Seasonal/limited edition pages
- Achievement system beyond page completion
- Telegram bot integration (notify on rare pulls)
- Album complete 1/1 trophy with commissioned art

### Not Building
- Custom Solana program (Helius mint API instead)
- On-chain randomness / VRF (backend handles rolls)
- Mobile native app (wallet browser is sufficient)
- Fiat payments ($BERT only)

## Configuration

| Setting | Suggested Value | Notes |
|---------|----------------|-------|
| PACK_SIZE | 12 | Stickers per pack |
| PACK_PRICE_BERT | TBD | $BERT tokens per pack |
| PITY_THRESHOLD | 5 | Packs without Rare+ before guarantee |
| BURN_FOR_PACK | 10 | Dupes burned per free pack |
| MYTHIC_DROP_RATE | 0.001 | 0.1% per slot |
| LEGENDARY_DROP_RATE | 0.004 | 0.4% per slot |
| RARE_DROP_RATE | 0.045 | 4.5% per slot |
| UNCOMMON_DROP_RATE | 0.15 | 15% per slot |
| COMMON_DROP_RATE | 0.80 | 80% per slot |
| TREASURY_WALLET | TBD | $BERT payment destination |
| HELIUS_API_KEY | (from env) | For cNFT minting |
| BUBBLEGUM_TREE | TBD | Merkle tree address (created on first deploy) |

## Key Dependencies

- **$BERT token mint address** — needed to verify SPL transfers
- **Treasury wallet** — destination for pack payments
- **Helius API key** — already available at `/opt/solana-wallet-tracker/.env`
- **Full collection metadata** — already fetched at `nft_refs/full_collection.json`
- **IPFS image CID** — `bafybeibas2bpfgih2j5dko5w7fiufwgmpqvoznzji3nif2xjix736kybpy`
- **PostgreSQL** — already running on the VPS

## Open Questions

- What is the $BERT token mint address?
- What price per pack in $BERT?
- Who designs the trophy NFT art for page completions?
- Where should the frontend be hosted? (same VPS, Vercel, or other)
