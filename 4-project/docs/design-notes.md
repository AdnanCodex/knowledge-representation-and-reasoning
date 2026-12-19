# Design Notes

- White/orange scheme, professional product-website layout, light animation.
- Four screens: Home (summary of all screens + course map with nodes and
  prerequisite arrows), Students (compact panel, course-name/code toggle),
  All Courses (compact table, Semester/Status/Type dropdown filters),
  Check a Course (full-width Query → Prediction with Recommend).
- Course data can be edited only from the All Courses screen.
- Prediction output contains only the verdict, exact reason, applicable
  list, concise proof, and actions — no irrelevant text.
- Student report downloads as a real PDF. All CRUD is stored in IndexedDB
  with Undo and confirmation on destructive actions; backup export/import
  moves data between devices.
- Responsive and portable: phone, tablet, desktop
  with safe-area padding and large touch targets in the web build.
- Built-in self-test on Home ("Check everything works") — 100/100 checks.
