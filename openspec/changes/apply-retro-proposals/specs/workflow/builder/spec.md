## ADDED Requirements

### Requirement: The brief copies the project's command rows

Each worker brief SHALL copy, as they stand, the rows of the project's values table that
name commands, such as the build, the Python rule and the test runner.

#### Scenario: Brief holds the project's command rows

- **WHEN** the project's values table has rows that name commands
- **THEN** the builder copies each of those rows into each worker brief
