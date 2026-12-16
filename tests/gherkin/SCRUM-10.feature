Feature: BMI & Daily Calorie Estimator (SCRUM-10)

  Scenario: Calculate healthy BMI and moderate daily calories
    Given valid height 170 cm, weight 65 kg, age 30, and activity level "moderate"
    When I submit POST /api/health-metrics
    Then the response status is 200
    And bmi is 22.5, bmi_category is "Normal weight", and daily_calories is 2430

  Scenario Outline: BMI category thresholds
    Given a rounded BMI value of <bmi>
    When the BMI category is evaluated
    Then the category is "<category>"

    Examples:
      | bmi  | category      |
      | 18.4 | Underweight   |
      | 18.5 | Normal weight |
      | 24.9 | Normal weight |
      | 25.0 | Overweight    |
      | 29.9 | Overweight    |
      | 30.0 | Obese         |

  Scenario: Reject invalid inputs with HTTP 422
    Given an out-of-range height of 49 cm
    When I submit POST /api/health-metrics
    Then the response status is 422

  Scenario: Reset clears form inputs, results, and errors
    Given the UI displays calculated results or validation errors
    When the user clicks Reset
    Then all inputs, results, and error messages are cleared
