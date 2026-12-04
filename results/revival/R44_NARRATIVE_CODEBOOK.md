# Codebook: does the cited provision oblige public buyers?

Each row is one law firm's survey of a climate-related public procurement tool. The firm ticked at least one item
as "Required". Those items are listed under required_items: question numbers from the Oxford Climate Policy Monitor
survey.
- 3.18.x: targets
- 3.29.x: life-cycle costing
- 3.31.x: tender-stage criteria
- 3.35.x: supplier qualifications
- 3.37.x: technical specifications
- 3.39: contract performance

The narrative column holds the firm's own explanations.

Question: based ONLY on the narrative text, does the tool impose an environmental requirement that a public buyer
MUST apply in its purchases? Examples: buyers must include a criterion, must buy a minimum share of a product, must
meet a specification, must set a contract clause.

Codes:
- **M: must.** The narrative cites a provision that obliges buyers ("shall", "must", "is required to", "mandatory")
  to apply an environmental requirement in purchases.
- **P: plan or objective only.** The obligation is to adopt a plan, strategy or objective, or to report, but not to
  apply a requirement in purchases.
- **A: allowed or recommended only.** The narrative says buyers "may", "can", "are encouraged to", or "should
  consider".
- **U: unclear.** The narrative is empty or does not show either way.

Output columns:
- item
- code (M/P/A/U)
- evidence: ≤ 25 words, quoted
- confidence: high, medium or low
