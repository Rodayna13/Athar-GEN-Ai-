# Databases (SQL)

## Primary key and foreign key
A primary key uniquely identifies each row in a table and cannot be null. A foreign key is a column that refers to the primary key of another table and keeps the relationship between the two tables valid.

## SQL joins
INNER JOIN returns only the rows that match in both tables. LEFT JOIN returns all rows from the left table and the matching rows from the right table, with NULL where there is no match. RIGHT JOIN is the opposite of LEFT JOIN. FULL JOIN returns all rows from both tables.

## Normalization
First normal form (1NF): each cell holds a single value and there are no repeating groups. Second normal form (2NF): 1NF and every non-key column depends on the whole primary key. Third normal form (3NF): 2NF and no non-key column depends on another non-key column.

## Indexes
An index makes reading and searching faster, but it makes inserts and updates slower and uses extra storage. Create indexes on columns that are often used in WHERE, JOIN or ORDER BY.

## Transactions and ACID
A transaction groups several operations so they succeed or fail together. ACID means Atomicity, Consistency, Isolation and Durability.
