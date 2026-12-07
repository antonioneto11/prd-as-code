# One feature file per capability area. Tag each scenario with its own @SC id
# and the @REQ it proves; add @POL or @UC tags where a scenario shows a policy
# or use case in action.
Feature: <Core capability>
  As <PER-001>
  I want <capability>
  So that <OBJ-001>

  Background:
    Given <shared context>

  @SC-001 @REQ-001
  Scenario: <Happy path>
    When <action>
    Then <observable outcome>

  @SC-002 @REQ-001 @POL-001
  Scenario: <Policy POL-001 blocks a disallowed action>
    When <a disallowed action is attempted>
    Then <the action is blocked and the user is told why>
