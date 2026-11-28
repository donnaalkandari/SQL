# Coffee Sales SQL

A small SQLite exercise for comparing listed prices and checking extended totals. The six example rows are part of a practice dataset, not business results.

```sh
sqlite3 -header -column :memory: < coffee_sales.sql
```

The first query sorts products by price. The second checks three summary values: **4.09** average listed price, **18** units and **72.99** extended total. Each listing counts once in the price average; the extended total multiplies price by units. The earlier exercise remains unchanged in the root.
