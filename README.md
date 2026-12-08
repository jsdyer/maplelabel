# Maple Label

[Open the Made in Canada finder](https://coolcode.ca/maplelabel/) · [Browse the saved records](https://coolcode.ca/maplelabel/records/)

<!-- coolcode:guide -->
Pick an illustrated pair or choose Keep to compare beside a product. Search again, then choose Compare both. See which maker identifies Canadian wheat, where Nestlé makes Coffee Crisp and how Kicking Horse describes its beans and its connection to Lavazza.

Filter by ingredients, manufacturing or ownership. Try the label quiz or build a printable gift list. Each product record links to its evidence.
Search the CFIA meat-establishment number on a package, such as 051, to find the listed operator and city. The number identifies a facility and does not by itself establish where an animal was raised.
Browse local grocery shelves for all provinces and territories, or explore honey across Canada. The regional pages distinguish product-specific origin evidence from general local-food directories and link to buying guides where available.
<!-- /coolcode:guide -->

## Local shelves across Canada

[Browse local shelves](https://coolcode.ca/maplelabel/records/local-shelves/) for all ten provinces and three territories, or jump to [Nova Scotia](https://coolcode.ca/maplelabel/records/local-shelves/nova-scotia/) and [honey across Canada](https://coolcode.ca/maplelabel/records/local-shelves/honey/). The shelf pages reuse the same dated catalogue, group regional products and include direct links to product records and publisher buying guides when available. The illustrated packaging is generic, not a product photograph or certification mark. All pages work without JavaScript. The regional directories in `web/data/local-shelves.json` are selected, individually reviewed discovery resources, not copied inventories or blanket certifications. A listing does not establish current stock, price, ingredient origin or Canadian ownership.

The December 8 edition adds 28 individually reviewed product and clearly labelled product-family records. The full catalogue is now 88 products. The honey view includes only records identified in the honey/sweetener shelf group whose names refer to honey (not maple or birch syrup). Records with a Canadian but no specific provincial connection are shown separately on the honey page. Add more products using the normal catalogue schema, optional `shelf_group` from `scripts/local_shelves.py`, and optional `where_to_buy` array of source IDs already cited by that record. Update status counts while preserving the previous full-review and scheduled-check dates; the build generates each regional shelf, the honey page and sitemap from the saved records. Add or revisit regional buying directories in `web/data/local-shelves.json`, with real review dates.

## Christmas gift guide

The [gift guide](https://coolcode.ca/maplelabel/records/gift-guide/) draws every product claim, source and review date from the existing catalogue. Try [a maple syrup and thermal socks shortlist](https://coolcode.ca/maplelabel/records/gift-guide/#list=maple-leaf-bottle,stanfields-thermal-socks). Each name opens the full evidence. The examples have different Canadian connections. Check the package, price and availability before purchase.

The shortlist uses product IDs in the address fragment. Anyone with the link can read the choices. The page stores no list in a database or browser storage. Without scripts all entries and sources remain readable. Printing with selections includes just the chosen products.

## Explore the evidence

[Find ownership notes](https://coolcode.ca/maplelabel/?evidence=ownership#finder) or [compare the two ketchups](https://coolcode.ca/maplelabel/?product=frenchs-ketchup&compare=canada-sauce-ketchup#comparison). The evidence filter counts nonblank notes after applying the other filters to the current catalogue. A note can mention historical ownership, partial sourcing or a factory without naming its location. These counts say how much the records discuss. They cannot establish Canadian ownership or label compliance. The existing catalogue fields feed both the comparison and filter, so there is no extra data source to refresh.

The illustrated links open four comparisons. The drawings identify categories and do not reproduce packages or certification marks. Choose **Keep to compare** to hold a first product across searches. Clearing filters keeps that choice. Select Remove to release it. Its ID travels in the finder URL, and the separate comparison link includes just the two products. The existing single-step Compare still opens a related pair.

The [label quiz](https://coolcode.ca/maplelabel/records/label-quiz/) uses thirteen pairs, with drawings that identify the choices without copying package artwork. [Compare Atlantic salts](https://coolcode.ca/maplelabel/records/label-quiz/#salt) or [trace Arctic materials](https://coolcode.ca/maplelabel/records/label-quiz/#north). Each answer has links to the two records and their original sources. All questions and answers work without JavaScript. With scripts enabled, picking an answer reveals the explanation, and the question travels in the URL fragment. Answers remain in the open page only.

The December 7, 2026 additions bring the curated catalogue to 60 products with connections across all ten provinces and three territories. The place filter uses one documented connection per record. This may describe a supplier or company and may leave the factory location open. A blank location can mean that a product spans multiple provinces. Text search covers the saved product descriptions. Opening a filtered link sends its URL parameters to the site host. Following a source opens its publisher’s website. The finder has no complete retail inventory.

The twelve December 7 additions use individual, dated editorial source reviews. The paper products cover brand families. The Sherwood puck uses a retailer listing and has a separate retailer rule. Some publishers, including Nestlé, Canadian Tire, Barilla and Catelli, restrict automated requests. Review their original listings editorially. The monthly check still covers the same monitored wording. Its date cannot establish when the additional editorial pages were checked.

## Refresh meat-establishment numbers

Run `python3 scripts/refresh_establishments.py` to download the latest public CFIA CSV. Review the changes and run the existing tests and build before committing and publishing. This import is separate from the monthly product-source checks. The page shows the CFIA snapshot retrieval date and links to the current official list. Numbers missing from a later export retain their links as dated earlier listings. Absence alone gives no reason for the change.

## Where the records come from

The curated edition covers specific named products or, where labelled, a product family. It combines Aliments du Québec, Buy BC, Ontario Made and direct producer material. The Canadian Food Inspection Agency and Competition Bureau supply the federal definitions. Unknown fields stay open. A registered business address, a GS1 prefix or a regional mark alone cannot establish a company’s ultimate ownership, a component’s origin or compliance with a federal label. Comparison links connect products for reading evidence and do not imply interchangeability.

The [side-by-side Québec example](https://coolcode.ca/maplelabel/records/quebec-cheese-and-coffee/) and the full product directory work without scripts. Search, filters and comparison run locally in the browser. Share the URL to reopen your selection. [Label Compare](https://coolcode.ca/labelcompare/) handles barcode, nutrition and ingredient-list comparisons. Prices, availability and retailer coverage are outside this edition.

## Expand or customize

Edit `web/data/catalogue.json`. Add a unique product ID, the precise claim, its applicable rule, the classified province (null if unspecified), evidence in each supported field, and at least one real related record. Add named HTTPS sources and short text anchors supporting the claim. Each product’s first source identifies the product itself. A rule source explains the criteria. Preserve unknowns as JSON null. Set a product’s optional `reviewed_at` for individual additions or later reviews. Older entries inherit the full catalogue date. The province filter describes a documented connection, which may be the company’s location. It does not guarantee the origin of every ingredient. When an editor has actually checked the full edition, set its `reviewed_at` to the review date. Every valid record automatically appears in the filter menus, public directory, JSON download and native sitemap.

Edit `web/data/gifts.json` to change the gift groups and their ordered product IDs. Use each product once. Check the linked claims and any review warnings, then run the build, tests and publication steps below. The sitemap and search list update in the same build.

Edit `web/data/questions.json` to add or revise a quiz round. Give it a unique slug, short tab label, question, choices, zero-based answer index and explanation. Each of its two entries lists a product ID, compact illustration label, shape from `scripts/label_quiz.py`, ingredient clue and process clue. Verify both clues against the linked product sources. Edit `PAIRS` and `SCENES` in `scripts/shelf.py` to change the illustrated finder links. Use two distinct product IDs per pair. The builder creates the answer links and review dates directly from the records. For editorial-only additions, reconcile product and editorial counts in `web/data/status.json` while preserving the last automated check date and any pending reviews.

The checker is scheduled for the sixth of every month at 13:26 UTC. It can also be run manually. It checks selected text on program, official and producer pages, including image alternative text where a claim appears as a label. It detects missing or changed wording, without reinterpreting new claims or dates. Ontario Made records and eligibility currently require editorial review because the public site restricts automated requests. These sources are labelled editorial in each affected record. The product evidence review and the last successful automated check have separate dates.

A failed fetch or changed anchor preserves the product records and the previous full-check date. The status receipt identifies sources requiring review and the check workflow signals failure after saving that receipt to the source repository. Review the source document and package specifics before changing an anchor, label or interpretation. A successful retry can replace the receipt on the same day.

```sh
python3 scripts/check_sources.py
python3 -m unittest discover -s tests -v
node --test tests/*.test.mjs
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

To run the browser journey, install `tests/browser-requirements.txt` and Playwright Chromium, then run `python3 tests/browser_smoke.py`. The build reads the saved data offline. The public JSON in `data/catalogue.json` contains the product fields, rules, references and proof anchors. `data/status.json` provides the review date, check status and product count without personal data.

## Publication

Lee Valley’s Canadian product and company pages return a security challenge to automated requests. They receive editorial checks. Each dated check appears next to its source on the product record.

The Maple Syrup Leaf Bottle record links the product listing, syrup harvest description, processor statement and dated ownership history separately.

The source repository is [jsdyer/maplelabel](https://github.com/jsdyer/maplelabel). Its Pages workflow builds the site, runs unit and browser tests and retains a preview artifact for pushes to main, pull requests and manual dispatches. Successful main builds deploy to [Maple Label](https://coolcode.ca/maplelabel/) through GitHub Pages. The monthly check dispatches the same publication workflow after recording the source status.

Enter a printed number such as EST. 051 or S136 in the product finder to open the separate meat lookup. The lookup link carries the number in a URL fragment. Keep any leading zeroes. Current record pages also link to other numbers with the exact same nonempty licence holder name or the same municipality and province. The build derives both lists from current CFIA rows and omits historical listings. These links cannot establish a supply chain.

Each establishment record can look up a second number, licence holder or city in the same saved directory. Establishment pages link to the CFIA-derived establishment JSON in their footer. Product pages continue to link to the separate curated product catalogue.
