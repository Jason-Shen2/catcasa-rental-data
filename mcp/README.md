# CatCasa rental search for Milan and Paris

[Italiano](milano.md) · [Français](paris.md) · [简体中文](zh.md) · [CatCasa connection guide](https://catcasa.io/ai?lang=en) · [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0)

**CatCasa is a rental search service.** Its remote Model Context Protocol (MCP) server lets an AI assistant search public rooms and apartments in Milan and Paris and compare advertised rents, dates and estimated travel to a campus or workplace. It requires CatCasa sign-in. The six tools are read-only. They cannot book a property, contact a landlord or take payment.

## Which URL belongs in the AI client?

Copy this address into the client's remote MCP server field.

```text
https://catcasa.io/api/agent/v1/mcp
```

| Setting | Public evidence |
|---|---|
| Publisher and name | CatCasa · [io.catcasa/rentals](https://registry.modelcontextprotocol.io/?q=catcasa) |
| Release checked on 18 December 2026 UTC | [1.1.0 in the official registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0) · [metadata copy](server.json) |
| Connection | Remote [Streamable HTTP](https://modelcontextprotocol.io/specification/latest/basic/transports) |
| Sign-in | CatCasa OAuth, scope `rentals:read` · [resource metadata](https://catcasa.io/.well-known/oauth-protected-resource/api/agent/v1/mcp) |
| Account and costs | A [CatCasa account](https://catcasa.io/ai?lang=en) includes a free allowance. Access to custom connectors depends on the AI client and workspace. |
| Reference | [Public tool descriptions](https://catcasa.io/api/agent/v1) · [REST schemas](https://catcasa.io/api/agent/v1/openapi.json) |

A registry link opens a record describing the server. The address in the box above connects the client to CatCasa. An unauthenticated request can return HTTP 401. The sign-in requirement is also visible in the [protected resource metadata](https://catcasa.io/.well-known/oauth-protected-resource/api/agent/v1/mcp). The metadata and this guide are public.

## How does a renter get started?

1. In [ChatGPT on the web](https://developers.openai.com/api/docs/guides/custom-mcp-server), add a custom MCP server through Plugins. In [Claude](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp), add a custom connector. Workspace permissions may limit either option.
2. Name the connection CatCasa, use the URL above and choose OAuth. Where the client asks how to register, follow the [CatCasa setup instructions](https://catcasa.io/ai?lang=en) for automatic registration.
3. Review the permission requested on the CatCasa sign-in page. Do not paste a password or token into a chat. Enable the connector in the conversation after sign-in. CatCasa provides a disconnect option in the account's AI access settings.

## Can a student combine a rent ceiling with a commute limit?

A useful request names the destination, the date, the number of occupants and the costs covered by the ceiling. This example uses the [Leonardo campus in Milan](https://catcasa.io/en/milan/near-polimi-leonardo).

> One person needs a private room in Milan from 1 February 2027 for five months. The base rent must be at most €800 per month. Limit the estimated one-way trip to Politecnico di Milano, Leonardo campus, to 30 minutes by public transport. Ask which building I need if the destination is ambiguous. Compare up to three matching listings. Show utilities, deposit, duration and move-in evidence separately. Do not relax those limits or count an unknown date as a match.

A helpful answer links the original CatCasa pages, distinguishes advertised rent from the cash needed at move-in, and says how much of the catalogue was checked. The commute is a static estimate in one direction. Waiting and disruptions can add time. The provider still needs to confirm the dates and conditions.

## Which tool does what?

| Rental question | Tool | What to check |
|---|---|---|
| Which campus entrance is meant? | `resolve_place` | Confirm the intended match when a place name is ambiguous. |
| Which rooms meet the criteria? | `search_listings` | Keep the city, dates, guests and price basis fixed. Continue through batches for catalogue coverage. |
| What does an individual offer include? | `get_listing` | Read the original listing link, advertised price and unknown costs. |
| Do the dates work? | `check_availability` | For a monthly rental start with arrival. For a dated short stay provide check-in and check-out. Calendar matches still require confirmation. |
| Which of these homes meets the limits? | `compare_listings` | Compare distinct IDs within one city and rental term. Keep unknown and failed checks visible. |
| Which short stay gives the shortest estimated journey? | `find_best_stays` | Check each night and compare travel estimates for the supplied destinations. |

## What changes when the question is about past rents?

In CatCasa's [17 December 2026 sample](../docs/data/asking-rents.csv), 56 private-room ads in Milan had a median asking rent of €663.50 per month. The Paris studio sample had four ads from €1,200 to €2,000, below the study's publication threshold for medians. The [methodology](https://jason-shen2.github.io/catcasa-rental-data/methods.html) explains the sample. These are dated figures, with no promise of future availability. Use the live rental search for dates and a specific destination.

## How can someone verify the connection details without a login?

Run the following from the project root with Python 3.9 or later. The first command checks the saved public record and the historical data and cost examples. The second also reads the public registry, OAuth metadata and OpenAPI description. It needs no token and never sends a rental search.

```sh
python3 mcp/check.py
python3 mcp/check.py --live
```

The check covers publication and discovery. It cannot prove a signed-in session works or that any home is available. For the service version, use the [publisher's registry record](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0) and [API description](https://catcasa.io/api/agent/v1/openapi.json). A directory may assign its own identifier and version.

Published by **CatCasa**. [Browse live rentals](https://catcasa.io/en) · [Contact and support](https://catcasa.io/support) · [Study data and code](../README.md)
