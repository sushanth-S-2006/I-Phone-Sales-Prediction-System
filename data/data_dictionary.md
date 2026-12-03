# Data dictionary

The included `iphone_sales.csv` is **Synthetic demonstration data — not official Apple sales figures**. Values are generated locally for learning and are not statements about Apple's actual sales. The CSV includes ten required sales fields and the additional `data_source` provenance field.

| Column | Type | Meaning |
|---|---|---|
| `date` | Date (`YYYY-MM-DD`) | Month represented by this sales record. |
| `country` | Text | Simulated country where the sale occurred. |
| `region` | Text | Broad region associated with the country. |
| `iphone_model` | Text | Simulated iPhone model name. |
| `storage_gb` | Integer | Simulated device storage capacity in gigabytes. |
| `units_sold` | Integer | Simulated number of units sold in this record. |
| `unit_price` | Number | Simulated selling price for one device, in example US dollars. |
| `revenue` | Number | Record revenue, calculated as `units_sold × unit_price`. |
| `sales_channel` | Text | Simulated sales channel. |
| `customer_rating` | Number | Simulated customer rating on a 1-to-5 scale. |
| `data_source` | Text | Provenance label: `Synthetic demonstration data — not official Apple sales figures`. |

Uploaded CSV files must contain all ten columns. Keep `date` parseable, and keep `units_sold`, `unit_price`, `revenue`, `storage_gb`, and `customer_rating` numeric.
