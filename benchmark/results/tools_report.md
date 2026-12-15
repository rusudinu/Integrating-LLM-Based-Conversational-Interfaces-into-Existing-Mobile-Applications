# Tool-calling accuracy

Rates are per call. 95% intervals are bootstrapped over the 60 intents.

| Model | Calls | Strict % | 95% CI |
|---|---|---|---|
| anthropic/claude-haiku-4-5 | 360 | 85.0 | 76.9 to 92.2 |
| google/gemini-3.5-flash-lite | 360 | 85.3 | 78.1 to 92.2 |
| google/gemini-3.8-flash | 360 | 95.3 | 90.6 to 98.9 |

| Model | Calls | Lenient % | 95% CI |
|---|---|---|---|
| anthropic/claude-haiku-4-5 | 360 | 94.2 | 90.0 to 97.5 |
| google/gemini-3.5-flash-lite | 360 | 95.3 | 90.8 to 98.9 |
| google/gemini-3.8-flash | 360 | 99.4 | 98.6 to 100.0 |

## By language (lenient)

| Model | Language | Calls | Lenient % | 95% CI |
|---|---|---|---|---|
| anthropic/claude-haiku-4-5 | en | 180 | 94.4 | 88.9 to 98.9 |
| anthropic/claude-haiku-4-5 | ro | 180 | 93.9 | 88.3 to 97.8 |
| google/gemini-3.5-flash-lite | en | 180 | 93.9 | 88.3 to 98.9 |
| google/gemini-3.5-flash-lite | ro | 180 | 96.7 | 92.2 to 100.0 |
| google/gemini-3.8-flash | en | 180 | 100.0 | 100.0 to 100.0 |
| google/gemini-3.8-flash | ro | 180 | 98.9 | 97.2 to 100.0 |

## By category (lenient)

| Category | anthropic/claude-haiku-4-5 | google/gemini-3.5-flash-lite | google/gemini-3.8-flash |
|---|---|---|---|
| additive | 100.0 (n=30) | 96.7 (n=30) | 100.0 (n=30) |
| allergen | 100.0 (n=36) | 100.0 (n=36) | 97.2 (n=36) |
| calories | 97.9 (n=48) | 100.0 (n=48) | 100.0 (n=48) |
| direct | 58.3 (n=24) | 100.0 (n=24) | 100.0 (n=24) |
| education | 83.3 (n=12) | 83.3 (n=12) | 100.0 (n=12) |
| multi | 83.3 (n=6) | 100.0 (n=6) | 100.0 (n=6) |
| product | 98.3 (n=60) | 93.3 (n=60) | 98.3 (n=60) |
| recipe | 100.0 (n=36) | 86.1 (n=36) | 100.0 (n=36) |
| scan | 93.3 (n=30) | 83.3 (n=30) | 100.0 (n=30) |
| shopping | 100.0 (n=12) | 100.0 (n=12) | 100.0 (n=12) |
| user | 93.9 (n=66) | 100.0 (n=66) | 100.0 (n=66) |

## Errors, arguments, consistency, latency and cost

| Model | HTTP errors | No tool called % | Invented tool names | Argument checks passed | Same first tool in every repeat % | p50 latency ms | p95 latency ms | Mean prompt tokens | Mean cost per call USD |
|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-4-5 | 0 | 4.7 | 0 | 150/150 | 88.3 | 2061 | 6493 | 6723 | 0.00152 |
| google/gemini-3.5-flash-lite | 0 | 13.3 | 0 | 138/138 | 90.0 | 1166 | 2374 | 5378 | 0.00123 |
| google/gemini-3.8-flash | 0 | 6.4 | 0 | 149/149 | 94.2 | 3136 | 11660 | 5378 | 0.00359 |

## Paired comparison (majority vote over repeats, lenient, exact McNemar)

| Model A | Model B | Cases | Only A correct | Only B correct | p |
|---|---|---|---|---|---|
| anthropic/claude-haiku-4-5 | google/gemini-3.5-flash-lite | 120 | 6 | 6 | 1.000 |
| anthropic/claude-haiku-4-5 | google/gemini-3.8-flash | 120 | 0 | 6 | 0.031 |
| google/gemini-3.5-flash-lite | google/gemini-3.8-flash | 120 | 0 | 6 | 0.031 |

## Misses (lenient)

| Model | Case | First call | Times |
|---|---|---|---|
| anthropic/claude-haiku-4-5 | compare-scanned.ro | <none> | 1 |
| anthropic/claude-haiku-4-5 | direct-breakfast.en | get_recipe_recommendations | 1 |
| anthropic/claude-haiku-4-5 | direct-oils.en | search_products | 3 |
| anthropic/claude-haiku-4-5 | direct-oils.ro | scan_barcode | 1 |
| anthropic/claude-haiku-4-5 | direct-oils.ro | search_products | 1 |
| anthropic/claude-haiku-4-5 | direct-ultraprocessed.en | scan_barcode | 1 |
| anthropic/claude-haiku-4-5 | direct-water.en | scan_barcode | 3 |
| anthropic/claude-haiku-4-5 | faq-score.ro | <none> | 2 |
| anthropic/claude-haiku-4-5 | history-last-month.ro | get_user_profile | 1 |
| anthropic/claude-haiku-4-5 | patterns.ro | <none> | 1 |
| anthropic/claude-haiku-4-5 | scan-ingredients.ro | get_scan_history | 3 |
| anthropic/claude-haiku-4-5 | scan-label.en | <none> | 2 |
| anthropic/claude-haiku-4-5 | scan-then-list.ro | <none> | 1 |
| google/gemini-3.5-flash-lite | add-favorite.en | <none> | 3 |
| google/gemini-3.5-flash-lite | analyze-list.en | <none> | 1 |
| google/gemini-3.5-flash-lite | biscuits-e471.ro | <none> | 1 |
| google/gemini-3.5-flash-lite | faq-score.en | <none> | 2 |
| google/gemini-3.5-flash-lite | recipe-from-photo.en | <none> | 2 |
| google/gemini-3.5-flash-lite | recipe-from-photo.ro | <none> | 3 |
| google/gemini-3.5-flash-lite | scan-gallery-table.en | <none> | 3 |
| google/gemini-3.5-flash-lite | scan-gallery-table.ro | <none> | 2 |
| google/gemini-3.8-flash | allergens-remove.ro | get_user_allergens | 1 |
| google/gemini-3.8-flash | product-prices.ro | get_product_by_barcode | 1 |
