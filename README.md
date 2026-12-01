# Shopify catalogue variant comparison

Compare two synthetic Shopify-style product CSV files before a catalogue migration.

```sh
python3 check_variants.py baseline.csv candidate.csv
```

The sample detects a missing variant, an added variant, a duplicate variant row, and a SKU whose leading zeros disappeared. Results identify record positions. Exit 0 means the checked snapshots agree, 1 means they differ, and 2 means the inputs could not be parsed.

The check treats URL handle and ordered option names and values as the variant identity. It accepts current headers and common legacy Shopify headers. A variant row can reuse an option name from an earlier variant with the same handle when the value is supplied. It skips rows without a SKU or options, which can represent image rows. Use a separate check for image migration and platform-specific import behavior. The script reads local files and connects to no store. [Shopify CSV column documentation](https://help.shopify.com/en/manual/products/import-export/using-csv).

For locale and inventory checks, see the [Offline Commerce Cutover QA Kit](https://gptenv-x402-catalog.defcronyke.workers.dev/commerce-kit).

Contact [Jeremy Carter](mailto:jeremy@jeremycarter.ca).
