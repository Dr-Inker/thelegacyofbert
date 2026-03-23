#!/usr/bin/env python3
"""Generate a presentation PDF for the Bert Sticker Album concept."""

import sys
sys.path.insert(0, "/opt/BertBot/venv/lib/python3.12/site-packages")

from fpdf import FPDF


class BertPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)

    def slide_bg(self, r=15, g=15, b=25):
        self.set_fill_color(r, g, b)
        self.rect(0, 0, 297, 210, "F")

    def accent_bar(self, y=195, color=(255, 165, 0)):
        self.set_fill_color(*color)
        self.rect(0, y, 297, 4, "F")

    def title_slide(self, title, subtitle):
        self.add_page()
        self.slide_bg()
        self.accent_bar(y=0, color=(255, 165, 0))
        self.accent_bar(y=206)
        # Title
        self.set_font("Helvetica", "B", 44)
        self.set_text_color(255, 165, 0)
        self.set_y(55)
        self.cell(297, 20, title, align="C", new_x="LMARGIN", new_y="NEXT")
        # Subtitle
        self.set_font("Helvetica", "", 20)
        self.set_text_color(200, 200, 210)
        self.set_y(85)
        self.multi_cell(277, 10, subtitle, align="C", new_x="LMARGIN", new_y="NEXT")
        # Footer
        self.set_font("Helvetica", "I", 12)
        self.set_text_color(120, 120, 140)
        self.set_y(170)
        self.cell(297, 8, "Dr_InkerLABS  |  bert_coin Collection  |  2026", align="C")

    def section_slide(self, title, color=(255, 165, 0)):
        self.add_page()
        self.slide_bg(r=20, g=18, b=30)
        self.set_fill_color(*color)
        self.rect(20, 88, 60, 4, "F")
        self.set_font("Helvetica", "B", 36)
        self.set_text_color(*color)
        self.set_y(55)
        self.cell(297, 20, title, align="C")
        self.accent_bar(y=206, color=color)

    def content_slide(self, title, bullets, note=None):
        self.add_page()
        self.slide_bg()
        self.accent_bar()
        # Title
        self.set_font("Helvetica", "B", 28)
        self.set_text_color(255, 165, 0)
        self.set_xy(20, 15)
        self.cell(257, 14, title, new_x="LMARGIN", new_y="NEXT")
        # Divider
        self.set_fill_color(255, 165, 0)
        self.rect(20, 33, 40, 2, "F")
        # Bullets
        self.set_font("Helvetica", "", 15)
        self.set_text_color(220, 220, 230)
        y = 42
        for bullet in bullets:
            self.set_xy(25, y)
            self.set_font("Helvetica", "B", 15)
            self.set_text_color(255, 165, 0)
            self.cell(8, 9, ">", new_x="END")
            self.set_font("Helvetica", "", 15)
            self.set_text_color(220, 220, 230)
            self.multi_cell(240, 9, bullet, new_x="LMARGIN", new_y="NEXT")
            y = self.get_y() + 4
        # Note
        if note:
            self.set_font("Helvetica", "I", 11)
            self.set_text_color(150, 150, 170)
            self.set_xy(25, max(y + 5, 165))
            self.multi_cell(250, 7, note)

    def table_slide(self, title, headers, rows, col_widths=None):
        self.add_page()
        self.slide_bg()
        self.accent_bar()
        # Title
        self.set_font("Helvetica", "B", 28)
        self.set_text_color(255, 165, 0)
        self.set_xy(20, 15)
        self.cell(257, 14, title, new_x="LMARGIN", new_y="NEXT")
        self.set_fill_color(255, 165, 0)
        self.rect(20, 33, 40, 2, "F")

        if not col_widths:
            col_widths = [257 // len(headers)] * len(headers)

        # Header
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 15, 25)
        self.set_fill_color(255, 165, 0)
        x = 20
        y = 42
        for i, h in enumerate(headers):
            self.set_xy(x, y)
            self.cell(col_widths[i], 12, h, fill=True, align="C")
            x += col_widths[i]

        # Rows
        self.set_font("Helvetica", "", 13)
        y += 14
        for ri, row in enumerate(rows):
            if ri % 2 == 0:
                self.set_fill_color(25, 25, 40)
            else:
                self.set_fill_color(35, 33, 50)
            x = 20
            for i, cell in enumerate(row):
                self.set_xy(x, y)
                self.set_text_color(220, 220, 230)
                self.cell(col_widths[i], 11, str(cell), fill=True, align="C")
                x += col_widths[i]
            y += 11


def main():
    pdf = BertPDF()

    # Slide 1: Title
    pdf.title_slide(
        "Bert Sticker Album",
        "A digital sticker collection experience\nfor the bert_coin NFT community on Solana"
    )

    # Slide 2: The Concept
    pdf.content_slide("The Concept", [
        "Remember collecting Panini sticker albums as a kid?",
        "Now imagine that for the Bert NFT collection  --  3,333 unique NFTs",
        "Buy packs with $BERT tokens, open them to reveal stickers",
        "Fill themed album pages, chase rare pulls, complete your collection",
        "Every sticker is a real compressed NFT (cNFT) in your Solana wallet",
    ])

    # Slide 3: How It Works
    pdf.content_slide("How It Works", [
        "Open the app in your Phantom or Solflare wallet browser",
        "Connect your wallet  --  that's your identity, no signup needed",
        "Buy a pack for $BERT tokens  --  each pack contains 12 stickers",
        "Stickers are minted as cNFTs directly to your wallet",
        "Browse your album, track progress, chase the rarest stickers",
        "Complete themed pages to earn trophy NFTs",
    ])

    # Slide 4: Rarity Tiers
    pdf.table_slide(
        "Rarity Tiers",
        ["Tier", "Type", "Count", "Drop Rate"],
        [
            ["Mythic", "1-of-1 Art Pieces", "33", "0.1%"],
            ["Legendary", "Lazer Eyes + Beams", "19", "0.4%"],
            ["Rare", "Robot / Skeleton / Zombie", "121", "4.5%"],
            ["Uncommon", "Female / Gold", "170", "15%"],
            ["Common", "Male", "2,990", "80%"],
        ],
        col_widths=[50, 80, 50, 77]
    )

    # Slide 5: The Album
    pdf.content_slide("The Album", [
        "Themed pages curated from the collection's traits:",
        "   Base Pages  --  Mech Berts, Bone Zone, Undead Berts, Golden Berts...",
        "   Theme Pages  --  Warriors, Space Cadets, Dark Side, Royalty...",
        "   Chase Pages  --  Legendary (19 stickers) and Mythic (33 one-of-ones)",
        "Stickers can appear on multiple pages  --  one pull, multiple progress",
        "Full grid view of all 3,333 stickers with filters",
        "Collected stickers show full art, uncollected are silhouettes",
    ])

    # Slide 6: Completion Rewards
    pdf.content_slide("Completion Rewards", [
        "Complete a themed page  -->  earn a unique Page Trophy cNFT",
        "Each trophy has custom art matching the page theme",
        "Complete ALL pages  -->  earn the ultimate Album Complete trophy",
        "Trophies are real cNFTs  --  flex them in your wallet",
        "Leaderboards track who's closest to completion (Phase 2)",
    ])

    # Slide 7: Duplicate Economy
    pdf.content_slide("Duplicates & Economy", [
        "Duplicates happen naturally  --  just like real sticker albums",
        "Burn 10 duplicate stickers to earn a free pack",
        "Peer-to-peer trading coming in Phase 2  --  swap dupes with friends",
        "Every sticker is a cNFT  --  tradeable on any Solana marketplace",
        "$BERT tokens power the whole economy  --  buy packs, drive demand",
    ])

    # Slide 8: Collection Stats
    pdf.table_slide(
        "The bert_coin Collection",
        ["Stat", "Value"],
        [
            ["Total NFTs", "3,333"],
            ["Trait Categories", "8 (Base, Background, Clothing, Eyes, Mouth, Headwear, Hands, Pet)"],
            ["Base Types", "6 (Male, Female, Gold, Robot, Skeleton, Zombie)"],
            ["One-of-One Art", "33 unique hand-drawn pieces"],
            ["Special Traits", "Lazer Eyes (15), Beams (4)"],
            ["Album Pages", "~20 curated themed pages"],
            ["Stickers Per Pack", "12"],
        ],
        col_widths=[80, 177]
    )

    # Slide 9: Tech
    pdf.content_slide("Technology", [
        "Web app  --  works inside Phantom & Solflare wallet browsers",
        "Compressed NFTs (cNFTs)  --  real on-chain assets at ~$0.0005 each",
        "Backend handles rarity rolls, payment verification, and minting",
        "Helius API for cNFT minting  --  no custom Solana program needed",
        "$BERT SPL token payments verified on-chain",
        "PostgreSQL for album state  --  fast, reliable, battle-tested",
    ], note="Cost per sticker mint: ~$0.0005  |  Merkle tree creation: ~5 SOL one-time")

    # Slide 10: Roadmap
    pdf.content_slide("Roadmap", [
        "Phase 1 (MVP):  Pack buying, opening, album pages, trophies, dupe burning",
        "Phase 2:  Peer-to-peer trading, leaderboards, social sharing, pack gifting",
        "Phase 3:  Seasonal pages, achievements, Telegram bot integration",
    ], note="Start with the core loop. Get it right. Then expand.")

    # Slide 11: Closing
    pdf.title_slide(
        "Collect. Complete. Flex.",
        "Bert Sticker Album  --  coming soon to Solana\n\nDr_InkerLABS"
    )

    output = "/opt/BertBot/docs/superpowers/specs/Bert-Sticker-Album-Pitch.pdf"
    pdf.output(output)
    print(f"PDF saved to {output}")


if __name__ == "__main__":
    main()
