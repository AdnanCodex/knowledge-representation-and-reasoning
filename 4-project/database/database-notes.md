# Database Notes

Four tables: `students`, `courses`, `prerequisites`, `student_progress`.
Seed data holds the real sample set: 27 courses, 39 prerequisite
links, 5 students and their completed courses.

Load it (SQLite shown; the same SQL runs on MySQL/PostgreSQL):

```bash
sqlite3 coursecompass.db < schema.sql
sqlite3 coursecompass.db < seed-data.sql
```

In the shipped web/desktop app the same records are stored in the
browser's **IndexedDB** database (object stores `courses`, `students`,
`meta`), so CRUD works offline with no server. The schema here is the
relational form of exactly that data — a server backend (MySQL or
PostgreSQL) can adopt it unchanged for multi-device sync.
