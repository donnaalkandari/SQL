-- Portfolio review draft; original GitHub file is unchanged.
-- SQLite. Illustrative data from the existing public coffee sample; no customer records.
-- Measures: average listed price (each row counts once); units × price for total.
CREATE TABLE coffees (id INTEGER PRIMARY KEY, name TEXT, Quantity INTEGER, location TEXT, store TEXT, price NUMERIC); 


INSERT INTO coffees VALUES (1, 'latte', 3, 'Salmiya', 'mug', 4.50);

INSERT INTO coffees VALUES (2, 'americano', 2, 'hawally', 'Costa Coffee', 3.99);
INSERT INTO coffees VALUES (3, 'cereal latte', 4, 'Kuwait City', 'Caribou', 4.85);
INSERT INTO coffees VALUES (4, 'Oelato latte', 3, 'Avenues Mall', 'Starbucks', 3.75);
INSERT INTO coffees VALUES (5, 'espresso', 4, 'Sabah Salem', 'Cuppa', 2.99);
INSERT INTO coffees VALUES (6, 'white coffee', 2, 'Murouj', 'Menus', 4.45);


SELECT name, location, price
FROM coffees
ORDER BY price DESC, id;

SELECT ROUND(AVG(price), 2) AS average_listed_price,
       SUM(Quantity) AS units,
       ROUND(SUM(Quantity * price), 2) AS extended_total
FROM coffees;

