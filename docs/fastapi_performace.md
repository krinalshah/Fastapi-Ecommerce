# FastAPI Performance & Indexing

## Simple Interview Preparation Notes

Short, easy-to-remember answers for FastAPI and backend interviews.
**Theory only --- no code or profiling commands.**

------------------------------------------------------------------------

## 1. How do you improve FastAPI performance?

**Answer:**

"I first identify what is making the API slow. Then I optimize database
queries, add indexes for frequently searched columns, use async for I/O
operations, apply Redis caching, use pagination, avoid unnecessary
database queries, and configure connection pooling. For high traffic, I
consider background workers and horizontal scaling."

Main techniques: - Indexing - Async I/O - Redis caching - Pagination -
Connection pooling - Avoiding unnecessary database queries - Background
processing - Horizontal scaling

## 2. What is database indexing?

**Answer:**

"Indexing helps the database find data faster without scanning the
entire table."

**Example:** If a users table has one million records and we frequently
search by email, an index on the email column can make that search
faster.

## 3. What are the advantages of indexing?

-   Faster data searching.
-   Faster filtering.
-   Can improve JOIN performance.
-   Can help with sorting.
-   Can enforce unique values.

## 4. What are the disadvantages of indexing?

-   Requires extra storage.
-   Can make INSERT operations slower.
-   Can make UPDATE operations slower.
-   Can make DELETE operations slower.
-   Too many indexes can reduce overall performance.

**Remember:** Indexing improves suitable read queries, but adds storage
and write overhead.

## 5. What is a composite index?

**Answer:**

"A composite index is an index created on two or more columns."

**Example:** If we frequently search orders using `user_id` and
`status`, a composite index on those columns may improve that query.

Column order matters, so it should match actual query patterns.

## 6. Should we create indexes on every column?

**Answer:**

"No. Indexes require extra storage and make data changes more expensive.
We should create indexes on columns that are frequently used in
important search, filter, join, or sort operations."

## 7. What is Redis caching?

**Answer:**

"Redis caching stores frequently requested data in memory. Instead of
querying the database every time, the application can retrieve suitable
data from Redis. This can reduce database load and response time."

**Remember:** Cached data can become outdated, so we need an expiration
and invalidation strategy.

## 8. What is async in FastAPI?

**Answer:**

"Async allows FastAPI to work on other requests while waiting for I/O
operations, such as database queries or external API responses. It helps
improve concurrency for I/O-bound applications."

**Remember:** Async does not automatically make CPU-intensive work
faster.

## 9. What is connection pooling?

**Answer:**

"Connection pooling means reusing existing database connections instead
of creating a new connection for every request. It reduces connection
overhead and helps manage database resources."

## 10. What is pagination?

**Answer:**

"Pagination means fetching data in smaller parts instead of retrieving
all records at once."

**Example:** Instead of returning 10,000 users in one response, we
return 50 users per page.

It reduces response size and memory and network usage.

## 11. What is the N+1 query problem?

**Answer:**

"It happens when one query fetches a list of records and then another
query runs for every record to fetch related data. This creates
unnecessary database queries."

**Solution:** Use eager loading, joins, or batch queries where
appropriate.

## 12. How do you handle millions of records?

**Answer:**

"I use appropriate database indexes, optimized queries, pagination,
caching, and connection pooling. I also avoid unnecessary database
queries and use background processing for long-running work."

## 13. What is the difference between async and indexing?

**Answer:**

"Async improves how FastAPI handles multiple requests while waiting for
I/O operations. Indexing helps the database find records faster. They
solve different performance problems and can be used together."

------------------------------------------------------------------------

## 14. Quick revision table

  Interview question               Short answer
  -------------------------------- -------------------------------------------------
  What is indexing?                Helps the database find records faster.
  Main advantage of indexing?      Faster reads for suitable queries.
  Main disadvantage of indexing?   Extra storage and slower writes.
  What is a composite index?       An index on multiple columns.
  What is Redis?                   An in-memory data store often used for caching.
  What is async?                   Handles I/O waits without blocking other work.
  What is connection pooling?      Reuses database connections.
  What is pagination?              Fetches records in smaller parts.
  What is N+1?                     One query plus a separate query for each item.
  What is horizontal scaling?      Adding more application instances.

## 15. Best answer to remember

If the interviewer asks, **"How do you improve API performance?"**, say:

"I first identify the performance bottleneck. Then I optimize database
queries, add indexes for frequently searched columns, use async
operations, implement Redis caching, apply pagination, avoid unnecessary
queries, and use connection pooling. For high traffic, I also consider
background workers and horizontal scaling."

### Five important keywords

1.  **Indexing** --- helps database searches.
2.  **Async** --- improves I/O concurrency.
3.  **Caching** --- avoids repeated work.
4.  **Pagination** --- returns smaller data sets.
5.  **Connection pooling** --- reuses database connections.

### Interview tip

Do not just list techniques. Briefly explain what each one improves.
Also remember that every optimization has trade-offs: indexes use
storage and add write overhead, caching needs invalidation, and more
workers use more resources.
