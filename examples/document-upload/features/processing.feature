Feature: Scan and track uploaded documents
  As an applicant (PER-001) and as a case reviewer (PER-002)
  We want every document checked for malware and its status visible
  So that nobody opens an unsafe file (OBJ-002) and applicants know where they stand (OBJ-001)

  Background:
    Given an applicant has completed the upload of "statement.pdf"
    And the document status is "uploaded"

  @REQ-003 @REQ-004
  @SC-009
  Scenario: A clean file becomes available
    When the malware scan returns a clean verdict
    Then the document status changes from "uploaded" to "scanning" to "available"
    And the applicant sees "Received" next to the document

  @REQ-003 @REQ-004
  @SC-010
  Scenario: A file with a detection is quarantined
    When the malware scan detects a threat
    Then the document status becomes "quarantined"
    And the applicant is told "We couldn't accept this file. Please upload a different copy."
    And the name of the detected threat is not shown to the applicant

  @REQ-003 @REQ-004
  @SC-011
  Scenario: A password-protected file is rejected because it cannot be scanned
    Given "statement.pdf" is password-protected
    When the scanner reports that it cannot inspect the file
    Then the document status becomes "rejected" with reason "unscannable"
    And the applicant is told to remove the password and upload the file again

  @REQ-003
  @SC-012
  Scenario: A scanner outage holds documents rather than releasing them
    Given the malware scanner is unavailable
    When the scan of "statement.pdf" is attempted
    Then the document remains in "scanning"
    And the scan is retried with backoff for up to 6 hours
    And the document is not available to any reviewer in the meantime

  @REQ-006
  @SC-013
  Scenario: A reviewer cannot open a document that is not available
    Given the document status is "scanning"
    And I am the reviewer assigned to the case
    When I try to preview or download the document
    Then the request is denied by policy POL-001
    And I see the document listed with the status "Checking for viruses"

  @REQ-006
  @SC-014
  Scenario: A reviewer not assigned to the case cannot open an available document
    Given the document status is "available"
    And I am a reviewer who is not assigned to the case
    When I try to download the document
    Then the request is denied
    And the attempt is recorded in the audit log

  @REQ-004
  @SC-015
  Scenario: Every transition publishes a status-changed event
    When the document moves from "scanning" to "available"
    Then a "document.status_changed" event is published with the previous and new status
    And the event contains no filename or document content

  @REQ-009 @REQ-004
  @SC-016
  Scenario: Status changes are announced to screen-reader users
    Given the applicant is using a screen reader with focus on another field
    When the document status changes to "available"
    Then the change "statement.pdf received" is announced through a polite live region
    And keyboard focus does not move
