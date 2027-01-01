# Data provenance and units

Artur Trindade (2015). [ElectricityLoadDiagrams20112014](https://doi.org/10.24432/C58C86). UCI Machine Learning Repository. [Dataset page](https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams20112014) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The data tables here are modified derivatives credited to the source above and distributed under CC BY 4.0. The changes comprise time selection, conversion, clipping, aggregation, and computation of a counterfactual benchmark. No endorsement by the original creator is implied. No client identifiers or individual load histories are distributed in this folder.

## Source check

Download the [official ZIP](https://archive.ics.uci.edu/static/public/321/electricityloaddiagrams20112014.zip) and keep it outside the Git repository. From the project folder run the following command with the actual path to that archive.

```sh
python3 -B src/extract.py /path/to/electricityloaddiagrams20112014.zip
```

The script verifies the ZIP SHA-256 `f6c4d0e0df12ecdb9ea008dd6eef3518adb52c559d04a9bac2e1b81dcfc8d4e1` and checks both included tables byte for byte. Add `--write` only to regenerate them. Source member `LD2011_2014.txt` contains 370 metering points. UCI describes reported values in kW per quarter-hour. No assumption about household type is made.

## Transformations

1. Read all 370 columns. Retain 2014 local clock labels strictly after 17:00 through 21:00 inclusive. The 16 labels per day give 5,840 observations. Calendar segmentation uses the order of these selected labels, including transitions between days.
2. Multiply kW by 250 to obtain Wh. Round half up to the nearest Wh for each account and quarter-hour. Preserve zeros. Cap at 1,000, 5,000, 10,000 or 25,000 Wh separately. These four analysis choices illustrate sensitivity to contract design.
3. The columns in `periods.csv` after the timestamp are the sums of clipped Wh across accounts under each ceiling. Clipping precedes summation. Uncapped system load alone is insufficient to build the input.
4. Charge EUR 0.10 per kWh of clipped energy at the selected times, and offset the gross debit equally across accounts before protection. Let T be the sum of clipped Wh over all accounts and periods. Let y be one account's total clipped Wh. The linked-panel payout numerator in `benchmark.csv` is the sum of max(370y − T, 0). A tick is 1/3,700,000 of a euro. In ticks the common account offset is T, the period debit is 370 times the reported period Wh, and the account cap is 370 times the ceiling in Wh.
5. All comparisons and segmentation choices use integers. Only displayed euros are rounded. The full manifest contains no individual-level data. The four scenarios vary caps and period totals. They are separate examples, outside the fixed-input menu in Proposition 4.

The UCI observations predate the hypothetical contract. The exercise holds consumption fixed and makes no assertion about actual billing practice, the prevalence of compensation claims or responses to tariff reform.
