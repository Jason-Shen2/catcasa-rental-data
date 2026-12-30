# From a rent estimate to a current listing example

A student comparing two cities can now take the chosen number of months to an example on CatCasa. This is a separate action from opening a map. The map still searches by area, housing type and any applicable rent ceiling. It does not apply a lease duration filter.

| Research tool | What the example uses |
| --- | --- |
| [Monthly budget](https://jason-shen2.github.io/catcasa-rental-data/rent-fit/) | The resulting monthly rent ceiling after costs, both area and housing type, and the number of billed months |
| [Semester cost in 30 currencies](https://jason-shen2.github.io/catcasa-rental-data/term-budget/) | Each side's area, housing type and payment count as an illustration of that many months |
| [Exchange study budget](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/) | The selected area, housing type and number of assumed monthly payments |
| [Room or studio](https://jason-shen2.github.io/catcasa-rental-data/studio-or-room/) | A room or studio in the selected area, over the same number of months |

The link applies to a positive integer from 1 through 12 months in covered euro areas. A payment count may differ from the actual length of a stay. Always check the dates, rent period, bills and any minimum or maximum with the provider. Listings are examples. Prior catalogue refreshes have been incomplete. The historical distributions are still dated 26 December 2026.

No bill, fee, individual offer or grant amount enters an example URL. The monthly budget tool can pass the **resulting ceiling** only when it is positive and does not exceed €50,000. Individual scenarios are computed in the page. An out-of-range duration leaves the existing calculator available, with no duration link. Tokyo retains its existing search because the euro housing categories do not match that market.

### Reproduce

From the repository root, run `python3 -B render.py` to build the HTML and `node lease_bridge/verify.cjs` with jsdom 26 available to exercise the original scripts in a local DOM. The verifier checks the static anchors first, then changes fields, checks the URL and language after each change, and exercises the shared helper across every included group in the semester and exchange calculators. It verifies that the three embedded functions agree byte for byte. The short function is included with each existing script so no additional network dependency is needed. Anonymous HTTP checks are separate from these offline tests.
