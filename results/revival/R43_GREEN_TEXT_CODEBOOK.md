# Codebook: what makes an EU procurement "green"? (one code per item)

You see one contract award per row. Its EU eForms "green procurement" flag is set. You get:
- the contract subject (BT-24);
- the buyer's description of the green aspect (BT-777, often empty);
- the award criteria text (BT-540).

Text is in any EU language; translate as needed. Code ONLY the environmental content. Ignore social content.

Codes:
- **B: binding environmental requirement.** At least one specific, checkable environmental obligation on what is
  bought or how it is delivered. Examples:
  - a technical specification with a measurable environmental attribute (energy class, emission limit, recycled
    content %, Euro VI, kWh, CO2 g/km, organic %);
  - a required ecolabel or environmental standard;
  - an award criterion that scores a named environmental attribute;
  - a contract performance clause with a concrete environmental obligation (waste sorting under a named catalogue,
    take-back, specific low-emission vehicles).
- **P: procedural or generic.** The only environmental content is one of:
  - the procedure itself (electronic submission, paperless, fewer printouts);
  - compliance with existing law ("supplier must comply with environmental legislation");
  - a generic intention or statement with no checkable obligation ("environmental aspects were considered where
    possible", "minimise negative impacts").
- **S: social only.** The text covers only social or labour aspects; nothing environmental.
- **N: no usable text.** Empty, "see procurement documents", or text with no environmental or social content.

If an item contains both B and P content, code B.

Output columns:
- item
- code (B/P/S/N)
- evidence: ≤ 25 words, quoted or translated
- confidence: high, medium or low
