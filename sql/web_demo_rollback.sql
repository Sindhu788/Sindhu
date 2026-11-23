-- Rollback of sql/web_demo.sql (only the two new tables).
DROP TABLE IF EXISTS demo_guest_events;
DROP TABLE IF EXISTS demo_guests;
