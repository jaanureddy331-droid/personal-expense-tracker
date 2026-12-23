# Personal Expense Tracker - Testing Documentation

## 1. Add Expense Test
- Action: Added expenses such as Lunch, Groceries, Bus Pass, Movie and Internet.
- Expected Result: Expense should be saved and displayed in Expense History.
- Actual Result: Expense added successfully.
- Status: PASS

## 2. Edit Expense Test
- Action: Changed Lunch amount from Rs. 250 to Rs. 300.
- Expected Result: Updated amount should appear without creating a duplicate.
- Actual Result: Lunch amount updated successfully.
- Status: PASS

## 3. Delete Expense Test
- Action: Deleted the Movie expense.
- Expected Result: Movie should be removed and totals should update.
- Actual Result: Expense deleted successfully.
- Status: PASS

## 4. Search Expense Test
- Action: Searched for "Groceries".
- Expected Result: Only matching expenses should appear.
- Actual Result: Groceries expense displayed correctly.
- Status: PASS

## 5. Category Filter Test
- Action: Selected Food category.
- Expected Result: Only Food expenses should appear.
- Actual Result: Lunch and Groceries displayed correctly.
- Status: PASS

## 6. Date Filter Test
- Action: Selected date range 01-12-2026 to 04-12-2026.
- Expected Result: Only expenses within the selected date range should appear.
- Actual Result: Three matching expenses displayed.
- Status: PASS

## 7. Budget Warning Test
- Action: Set monthly budget to Rs. 2000 when total expenses were Rs. 3000.
- Expected Result: Application should display an overspending warning.
- Actual Result: Warning displayed successfully.
- Status: PASS

## Conclusion
All the above test cases were performed successfully.