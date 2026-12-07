@REQ-005
Feature: Delete documents on request and at the end of retention
  As an applicant (PER-001) and a workspace administrator (PER-003)
  We want documents removed when they are no longer needed
  So that personal data is not kept longer than necessary (OBJ-002)

  @SC-017
  Scenario: An applicant deletes their own document
    Given I uploaded "id-front.jpg" to my open case
    When I choose "Delete" and confirm
    Then the document content is no longer retrievable by anyone
    And the deletion is recorded in the audit log
    And the document is purged from backups within 30 days

  @SC-018
  Scenario: Deletion is refused while the case is under legal hold
    Given I uploaded "id-front.jpg" to my case
    And the workspace administrator has placed the case under legal hold
    When I choose "Delete" and confirm
    Then the deletion is refused by policy POL-003, which takes precedence over POL-002
    And I am told the document must be kept for now and will be deleted when the hold ends

  @SC-019
  Scenario: Documents are deleted automatically when retention ends
    Given a case closed 180 days ago in a workspace with the default retention period
    And the case is not under legal hold
    When the daily retention job runs
    Then every document on the case is deleted
    And each deletion is recorded in the audit log with actor "retention-job"
