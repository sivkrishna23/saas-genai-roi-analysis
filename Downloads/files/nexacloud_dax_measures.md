# NexaCloud Inc. — Power BI DAX Measures

> Paste these into Power BI Desktop → Modeling → New Measure

---

## 1. Total ARR
```dax
Total ARR = 
SUM(nexacloud_enriched[annual_revenue])
```

## 2. YoY Revenue Growth %
```dax
YoY Revenue Growth % = 
VAR CurrentYearARR = [Total ARR]
VAR PriorYearARR =
    CALCULATE(
        [Total ARR],
        SAMEPERIODLASTYEAR(nexacloud_enriched[close_date])
    )
RETURN
    DIVIDE(CurrentYearARR - PriorYearARR, PriorYearARR, 0)
```

## 3. Rolling 3-Month Average ARR
```dax
Rolling 3M Avg ARR = 
AVERAGEX(
    DATESINPERIOD(
        nexacloud_enriched[close_date],
        LASTDATE(nexacloud_enriched[close_date]),
        -3,
        MONTH
    ),
    [Total ARR]
)
```

## 4. Cumulative ARR (Running Total)
```dax
Cumulative ARR = 
CALCULATE(
    [Total ARR],
    FILTER(
        ALL(nexacloud_enriched[close_date]),
        nexacloud_enriched[close_date] <= MAX(nexacloud_enriched[close_date])
    )
)
```

## 5. Gross Profit Margin %
```dax
Gross Profit Margin % = 
DIVIDE(
    SUM(nexacloud_enriched[gross_profit]),
    SUM(nexacloud_enriched[annual_revenue]),
    0
) * 100
```

## 6. Churn Rate %
```dax
Churn Rate % = 
DIVIDE(
    COUNTROWS(FILTER(nexacloud_enriched, nexacloud_enriched[churned] = 1)),
    COUNTROWS(nexacloud_enriched),
    0
) * 100
```

## 7. Net Revenue Retention (NRR)
```dax
NRR % = 
VAR RetainedARR =
    CALCULATE([Total ARR], nexacloud_enriched[churned] = 0) * 1.05
VAR TotalARR = [Total ARR]
RETURN
    DIVIDE(RetainedARR, TotalARR, 0) * 100
```

## 8. LTV:CAC Ratio
```dax
LTV:CAC Ratio = 
DIVIDE(
    AVERAGEX(nexacloud_enriched, nexacloud_enriched[ltv]),
    AVERAGEX(nexacloud_enriched, nexacloud_enriched[cac]),
    0
)
```

## 9. Average ARR per Customer
```dax
Avg ARR per Customer = 
DIVIDE([Total ARR], COUNTROWS(nexacloud_enriched), 0)
```

## 10. Health Score (Avg)
```dax
Avg Health Score = 
AVERAGE(nexacloud_enriched[health_score])
```

---

## Power BI Setup Instructions

1. Open Power BI Desktop → Get Data → Text/CSV → load `nexacloud_enriched.csv`
2. In Power Query Editor: ensure `close_date` is Date type, `annual_revenue`/`mrr`/`cac`/`ltv` are Decimal Number
3. Create a Date Table:
```dax
DateTable = CALENDAR(DATE(2022,1,1), DATE(2024,12,31))
```
4. Mark it as a Date Table → relate to `nexacloud_enriched[close_date]`
5. Paste each measure above into Modeling → New Measure
6. Build visuals:
   - KPI Cards: Total ARR, Churn Rate %, Gross Profit Margin %, NRR %, LTV:CAC Ratio
   - Line chart: Cumulative ARR + Rolling 3M Avg over DateTable[Date]
   - Donut: Total ARR by Segment
   - Bar: Total ARR by Region
   - Table: Top reps by Total ARR (add rank column)
   - Slicers: Year, Segment, Region, Product
