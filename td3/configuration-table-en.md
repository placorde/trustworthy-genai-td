| configuration | correct | abstentions | errors | calls_incl_retries | input_tokens | output_tokens | api_equivalent_usd | coverage_priced_calls/total_calls | known_priced_subtotal_usd | equivalent_per_question_usd | real_spend_usd | known_openrouter_spend_subtotal_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cheapest priced single model, family L1 (gpt-oss-20b, F1+F3) | 10 | 0 | 0 | 11 | 6384 | 1255 | 0.000855 | 11/11 |  | 0.000086 | N/A |  |
| Cheapest single model by cash, family L1 (Cohere free, F1+F3) | 10 | 0 | 0 | 10 | 5574 | 762 | N/A | 0/10 | 0.000000 | N/A | 0.000000 (OpenRouter native cost) |  |
| Best single model, 20 questions (gpt-oss-120b) | 19 | 0 | 1 | 20 | 12814 | 4655 | 0.004715 | 20/20 |  | 0.000236 | N/A |  |
| 2-of-3 quorum (gpt-oss-120b, Cohere, Qwen), k=2 | 16 | 4 | 0 | 64 | 36606 | 9952 | N/A | 44/64 | 0.025954 | N/A | N/A | 0.000000 |
| 3-of-5 quorum (all five models), k=3 | 15 | 5 | 0 | 106 | 61278 | 18431 | N/A | 66/106 | 0.028423 | N/A | N/A | 0.000000 |
| Routing rule TD2, dashboard stakes (no extra check) | 19 | 1 | 0 | 33 | 19532 | 7954 | N/A | 17/33 | 0.003979 | N/A | N/A | 0.000000 |
